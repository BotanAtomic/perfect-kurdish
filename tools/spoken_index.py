"""Build the optional local dialogue index from a reviewed spoken.db.

The original indexes stay immutable. Reuse existing document vectors when possible.
A completed build is one atomic SQLite replacement. Interrupted batches are reusable.
Use --embed-missing only when the new lines may be sent to the embedding service.
"""
import argparse
import array
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import math
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm, corpora_dir
from parallel import key
import parallel_vec as pv

HOME = corpora_dir()
PATH = os.path.join(HOME, 'speech-dialogue.db')
SPOKEN = os.path.join(HOME, 'spoken.db')
BASE = os.path.join(HOME, 'speech.db')
EXCLUDE = re.compile(r'https?://|www\.|@|[0-9٠-٩۰-۹]{7,}|[\[\]<>]|\(؟\)|\.{3}|…|\uFFFD')
SOURCES = ('youtube-ear', 'private-speech', 'cordi-films', 'zainab-podcasts')
REGISTERS = ('spoken-ear', 'spoken', 'spoken-noisy-spelling')
MODEL = 'gemini-embedding-2'


def fingerprint():
    return tuple((os.stat(f).st_size, os.stat(f).st_mtime_ns) for f in (SPOKEN, BASE, HOME+'/speech-vec.f32'))


def selected(db):
    """Return only primary speech. A podcast file is not a continuous exchange."""
    # The earlier episode importer kept a separate, more detailed listening verdict.
    db.execute("attach database ? as original", ('file:' + BASE + '?mode=ro',))
    db.execute('create temp table reject(uid text primary key)')
    if db.execute("""select count(*) from original.sqlite_master
                     where name in ('private_dialogue','private_dialogue_excluded')""").fetchone()[0] == 2:
        db.execute("""insert into reject
            select q.uid from reference_cues q join sources using(work) join import_inventory i using(number)
            left join original.private_dialogue d on d.video_id=i.video_id and d.start_ms=q.start_ms
            left join original.private_dialogue_excluded x on x.video_id=i.video_id and x.start_ms=q.start_ms
            where q.source='youtube-ear' and (x.reason is not null or d.masked or d.uncertain
                or d.status not in ('search','short'))""")
    return db.execute(f"""select q.uid,q.work,q.pos,q.ckb,s.title,q.variety,q.source,q.ref,q.start_ms,q.end_ms,
                            b.v,b.text
        from reference_cues q join sources s using(work) left join original.c b on b.id=q.speech_id
        where q.source in ({','.join('?' for _ in SOURCES)})
          and q.register in ({','.join('?' for _ in REGISTERS)})
          and q.method in ('source','ear') and q.uncertain=0
          and q.uid not in (select uid from reject)
          and (q.source!='youtube-ear' or s.genre not in ('dub','monologue'))
        order by q.work,q.pos""", SOURCES + REGISTERS)


def clean(text):
    if not text or len(text) > 240 or EXCLUDE.search(text):
        return ''
    k = key(norm(text))
    if len(re.findall('[ء-غف-يپچژگکڕڵێۆەیڤ]', k)) < 2:
        return ''
    if len(k.split()) >= 4 and len(set(k.split())) == 1:
        return ''
    return k


def reusable_podcasts():
    path = HOME + '/sorani-vec.db'
    if os.path.exists(path) and os.path.exists(HOME + '/sorani-vec.f32'):
        with closing(sqlite3.connect('file:' + path + '?mode=ro', uri=True)) as db:
            return dict(db.execute("select text,id from v where source='zainab-podcasts'"))
    return {}


def prepare(db, old_count):
    from build_index import cordi_test_lines
    hidden = {key(t) for t in cordi_test_lines()}
    priorities = {s: i for i, s in enumerate(SOURCES)}
    preferred, old, rows = {}, {}, []
    with closing(sqlite3.connect('file:' + SPOKEN + '?mode=ro', uri=True)) as src:
        for uid, work, pos, text, title, city, source, ref, start, end, v, original in selected(src):
            text = text.strip()
            canonical = clean(text)
            if not canonical or canonical in hidden:
                continue
            if source == 'zainab-podcasts' and (len(text) > 110 or len(text.split()) < 3):
                continue
            if v and text == original:
                old[text] = v
            # Keep real turns at their own positions for context, even when a duplicate wins.
            priority = (priorities[source], city not in ('Hewlêr', 'Silêmanî', 'Kalar'),
                        not text.endswith(('؟', '?', '!')), not v)
            if canonical not in preferred or priority < preferred[canonical][0]:
                preferred[canonical] = (priority, uid)
            rows.append((uid, work, pos, text, title, city, source, ref, start, end, canonical))
    db.executescript("""
        drop table if exists main.context_ref;
        drop table if exists main.c;
        create table context_ref(uid text primary key) without rowid;
        create table c(uid text primary key,work text,pos int,text text,title text,city text,
                       source text,ref text,start_ms int,end_ms int,canonical text not null unique,v integer not null unique,
                       unique(work,pos));
    """)
    extra = {}
    def records():
        for row in rows:
            text, canonical = row[3], row[-1]
            if preferred[canonical][1] != row[0]:
                continue
            v = old.get(text)
            if v is None:
                v = old_count + 1 + len(extra)
                extra[text] = v
            yield row + (v,)
    db.executemany('insert into c values (?,?,?,?,?,?,?,?,?,?,?,?)', records())
    # Only an allowed position in spoken.db remains for a non-winning turn.
    # A winner elsewhere may have different punctuation, timing or neighbours.
    db.executemany('insert into context_ref values (?)',
                   ((r[0],) for r in rows if preferred[r[-1]][1] != r[0]))
    db.commit()
    return extra


def check_vector(v):
    if len(v) != pv.DIMS or not math.isclose(sum(x*x for x in v), 1.0, abs_tol=.001):
        raise ValueError('Malformed dialogue vector')


def build(workers=3, *, embed_missing=False):
    os.umask(0o077)
    if not os.path.isfile(SPOKEN):
        raise SystemExit('No local spoken.db. The public dialogue index is already usable without this step.')
    before = fingerprint()
    n, tail = divmod(before[2][0], 4*pv.DIMS)
    with closing(sqlite3.connect('file:' + BASE + '?mode=ro', uri=True)) as db:
        if tail or n != db.execute('select max(v) from c').fetchone()[0]:
            raise ValueError('Incomplete original speech index')
    tmp = PATH + '.building'
    with closing(sqlite3.connect(tmp)) as db:
        db.execute('create table if not exists vectors(text text primary key, value blob not null)')
        db.execute('create table if not exists meta(signature text, model text)')
        if os.path.exists(PATH):
            db.execute('attach database ? as prev', ('file:' + PATH + '?mode=ro',))
            if db.execute('select model from prev.meta').fetchone() != (MODEL,):
                raise ValueError('Incompatible cached dialogue model')
            db.execute('insert or ignore into vectors select * from prev.vectors')
            db.commit()
            db.execute('detach database prev')
        extra = prepare(db,n)
        podcast = reusable_podcasts()
        cached = {t for t, in db.execute('select text from vectors')}
        if podcast:
            with open(HOME+'/sorani-vec.f32','rb') as f:
                for text in extra:
                    if text in cached or text not in podcast:
                        continue
                    f.seek((podcast[text]-1)*4*pv.DIMS)
                    blob = f.read(4*pv.DIMS)
                    check_vector(array.array('f',blob))
                    db.execute('insert into vectors values (?,?)',(text,blob))
                    cached.add(text)
            db.commit()
        pending = [text for text in extra if text not in cached]
        print('Original slots', n, 'supplement', len(extra), 'missing vectors', len(pending), flush=True)
        if pending and not embed_missing:
            raise SystemExit('Missing vectors. Use --embed-missing to send only those lines to Gemini.')

        def embed(batch):
            client = pv.client()
            if (client.embedding_model, client.dimensions) != (MODEL, pv.DIMS):
                raise ValueError('The speech vectors require Gemini Embedding 2 at 768 dimensions')
            result = pv.embed(client, batch)
            if len(result) != len(batch):
                raise ValueError('Missing dialogue embedding')
            for v in result:
                check_vector(v)
            return [(text,array.array('f',v).tobytes()) for text,v in zip(batch,result)]

        # Limit the in-flight requests. Keep the last published index usable on failure.
        with ThreadPoolExecutor(workers) as pool:
            step = 64*workers
            for i in range(0,len(pending),step):
                batches = [pending[j:j+64] for j in range(i,min(i+step,len(pending)),64)]
                for result in pool.map(embed,batches):
                    db.executemany('insert into vectors values (?,?)',result)
                    db.commit()
                if (i//step)%5 == 0:
                    print(min(i+step,len(pending)),'/',len(pending),flush=True)
        db.execute('delete from vectors where text not in (select text from c where v>?)',(n,))
        count, end = db.execute('select count(*),max(v) from c join vectors using(text) where v>? and length(value)=?',
                                (n,pv.DIMS*4)).fetchone()
        if count != len(extra) or (count and end != n+count) or before != fingerprint():
            raise ValueError('Incomplete overlay or base changed while building')
        db.execute('delete from meta')
        db.execute('insert into meta values (?,?)',(repr(before),MODEL))
        db.commit()
        if db.execute('pragma quick_check').fetchone() != ('ok',):
            raise ValueError('Invalid overlay')
        for r in db.execute('select source,count(*),sum(v>?) from c group by source', (n,)):
            print(*r)
    os.replace(tmp,PATH)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--embed-missing', action='store_true', help='Send uncached lines to Gemini for embedding')
    build(embed_missing=parser.parse_args().embed_missing)
