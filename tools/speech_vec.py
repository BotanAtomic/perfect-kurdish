#!/usr/bin/env python3
"""Film and series dialogue, one cue at a time, searchable by meaning and returned with its neighbours.

Usage: speech_vec.py --select              rebuild corpora-local/speech.db from the CORDI passages
       speech_vec.py --build [--workers 8]  embed the cues worth matching (resumable)
       speech_vec.py --add <transcript.txt> --title "<series, episode>" --city <city>
                                            append our own transcript of an episode (one turn per line,
                                            "# mm:ss" between scenes) and embed it; private, never released.
                                            --select starts again from CORDI only: re-add the transcripts after it.
       speech_vec.py --pairs <checked.json>    index private dialogue turns and English glosses together
                                            (list of id, ckb, en, city, title, source and optional context)
       speech_vec.py --local-pairs <checked.json>  separately index checked local or scripted references
       speech_vec.py "<idea, any language>" [--max 4] [--city <city>]

The passage index (sorani_vec.py) matches a line against five cues at once, which blurs the match.
Here the match is on one cue; the cue before and the cue after come back with it, so the writer
sees how the line sits in a real exchange. Results are capped per title so one series cannot fill
the examples. Bench lines (CORDI alignment file) are left out.
"""
import array, ctypes, heapq, json, mmap, os, re, sqlite3, sys, threading
from contextlib import closing

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm, corpora_dir  # noqa: E402
import parallel_vec as pv  # noqa: E402

HOME = corpora_dir()
SRC = HOME + '/catalogue-2026-12-09/index/dialogues-films.jsonl'
DB = HOME + '/speech.db'
PAIRS = HOME + '/speech-pairs.db'
LOCAL_PAIRS = HOME + '/speech-local-pairs.db'
VEC = HOME + '/speech-vec.f32'
DIMS = pv.DIMS
NOTE = re.compile(r'\([^)]*\)')  # transcribers' notes such as (unclear)


def select():
    from build_index import cordi_test_lines
    test = cordi_test_lines()
    if os.path.exists(DB):
        os.remove(DB)
    if os.path.exists(VEC):
        os.remove(VEC)
    db = sqlite3.connect(DB)
    db.execute('create table c(id integer primary key, work text, pos int, text text, title text, city text, v int)')
    db.execute('create index c_wp on c(work, pos)')
    db.execute('create index c_v on c(v)')
    seen_text, rows, v, left, skip, whole, first = set(), [], 0, 0, set(), {}, {}
    for line in open(SRC, encoding='utf-8'):
        d = json.loads(line)
        whole[d['work_id']] = whole.get(d['work_id'], '') + '\n' + d['text']
    for w, text in whole.items():  # the same episode filed twice: keep the first copy
        if first.setdefault(text, w) != w:
            skip.add(w)
    for line in open(SRC, encoding='utf-8'):
        d = json.loads(line)
        w = d['work_id']
        if w in skip:
            continue
        for cue in d['text'].split('\n'):
            cue = NOTE.sub(' ', cue).strip()
            n, vid = norm(cue), None
            if n in test:
                left += 1
                cue = ''  # keeps the position, hides the bench line
            elif len(cue.split()) >= 3 and len(cue) >= 12 and n not in seen_text:
                seen_text.add(n)
                v += 1
                vid = v
            rows.append((w, cue, d.get('title', ''), d.get('production_city', ''), vid))
    pos = {}
    out = []
    for work, cue, title, city, vid in rows:
        pos[work] = pos.get(work, 0) + 1
        out.append((work, pos[work], cue, title, city, vid))
    db.executemany('insert into c(work, pos, text, title, city, v) values (?,?,?,?,?,?)', out)
    db.commit()
    print(len(out), 'cues,', v, 'to embed,', left, 'bench lines hidden,', len(skip), 'duplicate episodes skipped')
    for row in db.execute('select city, count(*) from c where v is not null group by 1 order by 2 desc'):
        print(' ', *row)


def build(workers):
    total = sqlite3.connect(DB).execute('select max(v) from c').fetchone()[0]
    done = os.path.getsize(VEC) // (4 * DIMS) if os.path.exists(VEC) else 0
    print(f'{done}/{total} already embedded', flush=True)
    c = pv.client()
    step, lock, results, nxt, written = 100, threading.Lock(), {}, [done], [done]
    out = open(VEC, 'ab')
    local = threading.local()

    def work():
        if not hasattr(local, 'db'):
            local.db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
        while True:
            with lock:
                start = nxt[0]
                if start >= total:
                    return
                nxt[0] += step
            rows = local.db.execute('select text from c where v > ? and v <= ? order by v', (start, start + step)).fetchall()
            vecs = pv.embed(c, [r[0] for r in rows])
            with lock:
                results[start] = vecs
                while written[0] in results:
                    for vec in results.pop(written[0]):
                        out.write(array.array('f', vec).tobytes())
                    written[0] += step
                    if written[0] % 5000 == 0:
                        out.flush()
                    if written[0] % 20000 == 0:
                        print(f'{min(written[0], total)}/{total}', flush=True)

    threads = [threading.Thread(target=work) for _ in range(workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    out.close()
    print('done', os.path.getsize(VEC) // (4 * DIMS), 'vectors', flush=True)


def add(path, title, city):
    db = sqlite3.connect(DB)
    if db.execute('select 1 from c where work = ?', ('own:' + title,)).fetchone():
        sys.exit('already added: ' + title)
    v = db.execute('select max(v) from c').fetchone()[0]
    assert os.path.getsize(VEC) // (4 * DIMS) == v, 'finish --build first'
    seen = {norm(t) for (t,) in db.execute('select text from c where v is not null')}
    rows, new, pos = [], [], 0
    for line in open(path, encoding='utf-8'):
        cue = line.strip()
        pos += 1
        if not cue or cue.startswith('#') or cue == '[song]':
            rows.append(('own:' + title, pos, '', title, city, None))  # a scene break: neighbours do not cross it
            continue
        vid = None
        if '(؟)' not in cue and len(cue.split()) >= 3 and len(cue) >= 12 and norm(cue) not in seen:
            seen.add(norm(cue))
            v += 1
            vid = v
            new.append(cue)
        rows.append(('own:' + title, pos, cue, title, city, vid))
    c = pv.client()
    with open(VEC, 'ab') as out:
        for i in range(0, len(new), 100):
            for vec in pv.embed(c, new[i:i + 100]):
                out.write(array.array('f', vec).tobytes())
    db.executemany('insert into c(work, pos, text, title, city, v) values (?,?,?,?,?,?)', rows)
    db.commit()
    print(len([r for r in rows if r[2]]), 'cues added,', len(new), 'embedded')


def eligible_pair(row):
    """Source names in older hand-checked pair files can be free-form credits."""
    excluded = {'youtube-auto', 'ui', 'wiki', 'wikimedia', 'web-wikipedia', 'web', 'news', 'news-pewan'}
    return (row.get('method') != 'asr' and not row.get('uncertain')
            and row.get('source', '').lower() not in excluded)


def add_pairs(path, database=PAIRS):
    """Add checked turns only. Keep both vectors and their metadata in one transaction."""
    from build_index import cordi_test_lines
    from spoken_index import SOURCES
    with open(path, encoding='utf-8') as f:
        rows = json.load(f)
    if not rows or len(set(r['id'] for r in rows)) != len(rows):
        raise ValueError('Expected distinct ids for checked dialogue')
    test = cordi_test_lines()
    for r in rows:
        if 'city' not in r or not all(r.get(field) for field in ('id', 'en', 'ckb', 'source', 'title')):
            raise ValueError('Incomplete dialogue record')
        if not eligible_pair(r):
            raise ValueError('Only checked dialogue can be added')
        if database == LOCAL_PAIRS and r['source'] != 'studio-script':
            if r['source'] not in SOURCES or not r.get('work') or not isinstance(r.get('pos'), int):
                raise ValueError('Local recordings need a source, work and position in the spoken index')
        if norm(r['ckb']) in test or '(؟)' in r['ckb'] or any('\n' in r[x] for x in ('en', 'ckb')):
            raise ValueError('Unclear, multiline or held-out dialogue')
    with sqlite3.connect(database) as db:
        db.execute('create table if not exists pairs (id text primary key, metadata text, ckb blob, en blob)')
        known = dict(db.execute('select id, metadata from pairs'))
        changed = [r for r in rows if r['id'] not in known or json.loads(known[r['id']]) != r]
        if changed:
            client = pv.client()
            for start in range(0, len(changed), 50):
                chunk = changed[start:start + 50]
                vectors = pv.embed(client, [r[lang] for r in chunk for lang in ('ckb', 'en')])
                if len(vectors) != 2 * len(chunk) or any(len(v) != DIMS for v in vectors):
                    raise ValueError('Incomplete dialogue embeddings')
                for i, row in enumerate(chunk):
                    blobs = [array.array('f', v).tobytes() for v in vectors[2 * i:2 * i + 2]]
                    db.execute('insert or replace into pairs values (?,?,?,?)',
                               (row['id'], json.dumps(row, ensure_ascii=False), *blobs))
    print(len(changed), 'dialogue pairs indexed')


def load_pairs(database=None):
    database = database or PAIRS
    if not os.path.isfile(database):
        return []
    with closing(sqlite3.connect(f'file:{database}?mode=ro', uri=True)) as db:
        return [(row, array.array('f', c), array.array('f', e))
                for m, c, e in db.execute('select metadata, ckb, en from pairs')
                if eligible_pair(row := json.loads(m))]


def usable(cue, source):
    """Keep obvious copy noise and non-Kurdish fragments out of suggested wording."""
    if not cue or re.search(r'([^\W\d_])\1{2,}', cue):
        return False
    # Mixed-language films include short stretches in other languages. Require
    # positive evidence for an unglossed fragment, but keep common interjections.
    if source == 'cordi-films' and len(cue.split()) <= 2:
        from parallel import key
        if not re.search(r'[ەڕڵێۆپچژگکڤی]', cue) and key(cue) not in {'نا', 'ها', 'ئاخ', 'وای', 'دوو', 'بابا'}:
            return False
    return True


def current_overlay(db):
    import spoken_index as overlay
    stamp = db.execute('select signature,model from meta').fetchone()
    return stamp == (repr(overlay.fingerprint()), overlay.MODEL)


def pair_title(row):
    title = row['title']
    if row.get('source') == 'studio-script' and not title.startswith('studio-script ·'):
        return 'studio-script · ' + title
    return title


def checked_local(row, db):
    if row.get('source') == 'studio-script':
        return True
    return db is not None and db.execute(
        'select 1 from c where work=? and pos=? and text=? and source=? and v is not null',
        (row['work'], row['pos'], row['ckb'], row['source'])).fetchone() is not None


def literal_hits(text, count=4, excl=frozenset()):
    """Offline lookup of exact reviewed glosses. Never use a mixed index as a fallback."""
    import spoken_index as overlay
    from parallel import exact_turn, key, visibility
    visible = visibility(excl)
    if not text or count < 1:
        return []
    matches, blocked = {}, set()
    db = None
    try:
        try:
            if os.path.isfile(overlay.PATH):
                db = sqlite3.connect(f'file:{overlay.PATH}?mode=ro', uri=True)
                if not current_overlay(db):
                    db.close()
                    db = None
        except (sqlite3.Error, OSError):
            if db is not None:
                db.close()
                db = None
        for path in (LOCAL_PAIRS, PAIRS):
            if not os.path.isfile(path):
                continue
            try:
                with closing(sqlite3.connect(f'file:{path}?mode=ro', uri=True)) as pairs:
                    for m, in pairs.execute('select metadata from pairs'):
                        row = json.loads(m)
                        if not eligible_pair(row):
                            continue
                        canonical = key(norm(row['ckb']))
                        if not visible(row['en']) or not visible(row['ckb']):
                            blocked.add(canonical)
                            continue
                        if not any(exact_turn(text, row[x]) for x in ('en', 'ckb')):
                            continue
                        if path == LOCAL_PAIRS and not checked_local(row, db):
                            continue
                        matches.setdefault(canonical, (1., row['city'], pair_title(row), '', row['ckb'], ''))
            except (sqlite3.Error, ValueError, KeyError, TypeError):
                print('# Some checked speech references are unavailable', file=sys.stderr)
        # A withheld gloss may occur later, including in the other database.
        return [hit for k, hit in matches.items() if k not in blocked][:count]
    finally:
        if db is not None:
            db.close()


class Index:
    """Rank cues by similarity. Each hit is (score, city, title, before, cue, after)."""

    def __init__(self):
        import spoken_index as overlay
        self.gemv = pv._sgemv()
        self.n = os.path.getsize(VEC) // (4 * DIMS)
        # A private copy-on-write mapping supports ctypes without a full duplicate in RAM.
        with open(VEC, 'rb') as f:
            self.mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_COPY)
        self.mat = (ctypes.c_float * (self.n * DIMS)).from_buffer(self.mm)
        self.scores = (ctypes.c_float * self.n)()
        self.overlay = os.path.isfile(overlay.PATH)
        self.db = sqlite3.connect('file:' + (overlay.PATH if self.overlay else DB) + '?mode=ro',
                                  uri=True, check_same_thread=False)
        self.extra = array.array('f')
        if self.overlay:
            if not current_overlay(self.db):
                raise ValueError('Dialogue index stale. Rebuild with tools/spoken_index.py')
            if self.db.execute("select 1 from sqlite_master where name='context_ref'").fetchone():
                self.db.execute('attach database ? as raw', ('file:' + overlay.SPOKEN + '?mode=ro',))
                self.db.execute("""
                    create temp view context_turn as
                    select uid,work,pos,trim(ckb) as text,start_ms,end_ms,source
                    from raw.reference_cues r
                    where exists (select 1 from main.c where uid=r.uid)
                       or exists (select 1 from main.context_ref where uid=r.uid)
                """)
            else:
                self.db.execute('create temp view context_turn as select * from main.c')
            for v, blob in self.db.execute('select v,value from c join vectors using(text) where v>? order by v',
                                           (self.n,)):
                if len(blob) != 4*DIMS or v != self.n + 1 + len(self.extra)//DIMS:
                    raise ValueError('Incomplete spoken index')
                self.extra.frombytes(blob)
        self.extra_mat = (ctypes.c_float * len(self.extra)).from_buffer(self.extra)
        self.extra_scores = (ctypes.c_float * (len(self.extra)//DIMS))()
        local = [r for r in load_pairs(LOCAL_PAIRS) if checked_local(r[0], self.db if self.overlay else None)]
        original = load_pairs()
        if self.overlay:
            for row, _, _ in original:
                # Read context only from the same screened, time-aligned source.
                row.pop('before', None)
                row.pop('after', None)
                if row.get('cue_id'):
                    where = self.db.execute('select work,pos from context_turn where uid=? and text=?',
                                            ('c' + str(row['cue_id']), row['ckb'])).fetchone()
                    if where:
                        row['work'], row['pos'] = where
        self.pairs = original + local

    def neighbours(self, work, pos):
        if not self.overlay:
            side = dict(self.db.execute('select pos, text from c where work=? and pos in (?,?)',
                                        (work, pos-1, pos+1)))
            return side.get(pos-1, ''), side.get(pos+1, '')
        # A jump in position, a different recording or a long pause breaks the exchange.
        rows = {p: (t,start,end,source) for p,t,start,end,source in self.db.execute(
            'select pos,text,start_ms,end_ms,source from context_turn where work=? and pos between ? and ?',
            (work,pos-1,pos+1))}
        if pos not in rows or rows[pos][3] == 'zainab-podcasts':
            return '', ''
        _, start, end, source = rows[pos]
        def side(n):
            if n not in rows or source != rows[n][3]:
                return ''
            t,a,b,_ = rows[n]
            left,right = (b,start) if n < pos else (end,a)
            if None in (left,right) or not usable(t, source):
                return ''
            return t if -500 <= right-left <= 3000 else ''
        return side(pos-1),side(pos+1)

    @property
    def pairs(self):
        return self._pairs

    @pairs.setter
    def pairs(self, rows):
        """Keep both languages in one matrix, including when a benchmark replaces the pairs."""
        from parallel import key
        vectors = array.array('f')
        for _, vector, gloss in rows:
            if len(vector) != DIMS or len(gloss) != DIMS:
                raise ValueError('Unexpected dialogue vector dimensions')
            vectors.extend(vector)
            vectors.extend(gloss)
        from dialogue_rank import features, quantities
        self._pairs = rows
        self.signals = [(features(r['en']), quantities(r['en']), quantities(r['ckb'])) for r, _, _ in rows]
        self.glosses = {r['ckb']: r['en'] for r, _, _ in rows}
        self.glossed = {key(norm(cue)) for cue in self.glosses}
        self.pair_matrix = (ctypes.c_float * len(vectors)).from_buffer(vectors)
        self.pair_scores = (ctypes.c_float * (2 * len(rows)))()

    def near(self, vec, k=4, per_title=1, *, text='', city='', excl=frozenset()):
        """Prefer matching questions and requested region. Return similarity before ranking bonuses."""
        from dialogue_rank import features, preference, quantities
        from parallel import key, visibility
        visible = visibility(excl)
        query = features(text) if text else {}
        counts = quantities(text)
        if k <= 0:
            return []

        def hidden(line):
            return not visible(line)

        blocked_cues = {key(norm(r['ckb'])) for r, _, _ in self.pairs if hidden(r['en'])} if excl else set()
        prompt = key(norm(text))
        short = 0 < len(prompt.split()) <= 3

        def rank(score, place, cue, gloss='', source='', signals=None):
            if signals is None:
                signals = {'question': True} if '?' in cue or '؟' in cue else {}
            bonus = .018 if city and city == place else 0
            if place in ('Hewlêr', 'Silêmanî', 'Kalar'):
                bonus += .006
            elif place in ('Sine', 'Mehabad', 'Serdeşt') and place != city:
                bonus -= .025
            if source == 'youtube-ear':
                bonus += .014
            elif source == 'studio-script':
                # Scripted precedents must not crowd out actual recordings by topic alone.
                bonus -= .025
            elif source == 'zainab-podcasts':
                bonus -= .045
            if short and len(cue.split()) <= 3:
                bonus += .016
            if gloss and prompt and prompt == key(norm(gloss)):
                bonus += .15
            if prompt and prompt == key(norm(cue)):
                bonus += .18
            return score + bonus + .05 * (preference(query, signals) - 1)

        if len(vec) != DIMS:
            raise ValueError('Unexpected query dimension')
        q = (ctypes.c_float * DIMS)(*vec)
        def score_matrix(mat, scores):
            if len(scores):
                self.gemv(101, 111, len(scores), DIMS, 1.0, mat, DIMS, q, 1, 0.0, scores, 1)
        score_matrix(self.mat, self.scores)
        score_matrix(self.extra_mat, self.extra_scores)
        score_matrix(self.pair_matrix, self.pair_scores)
        pool = []
        # Search the original and additional recordings separately so the smaller pool
        # can compete after locality and source quality are applied.
        limit = max(50, k * 12)
        direct_hits = heapq.nlargest(limit, ((self.scores[j], j+1) for j in range(self.n)))
        direct_hits += heapq.nlargest(limit, ((v,self.n+j+1) for j,v in enumerate(self.extra_scores)))
        for i, (row, _, _) in enumerate(self.pairs):
            cue, place = row['ckb'], row['city']
            # A matching raw transcript must not bypass a conflicting or excluded gloss.
            if hidden(cue) or key(norm(cue)) in blocked_cues:
                continue
            signals, en_counts, ckb_counts = self.signals[i]
            if counts and ((en_counts or ckb_counts) != counts or (ckb_counts and ckb_counts != counts)):
                continue
            if query.get('address') == 'singular' and signals.get('address') == 'plural':
                continue
            direct, english = self.pair_scores[2 * i:2 * i + 2]
            score = max(direct, .80 * english + .20 * direct)
            source = row.get('source', '')
            if source == 'studio-script' and english < .84 and direct < .92:
                continue
            where = (row['work'], row['pos']) if self.overlay and 'work' in row and 'pos' in row else None
            pool.append((rank(score, place, cue, row['en'], source, signals), score, place, pair_title(row), cue, where, row))
        cols = 'work,pos,text,title,city,' + ('source' if self.overlay else "''")
        for score, v in direct_hits:
            hit = self.db.execute(f'select {cols} from c where v=?', (v,)).fetchone()
            if hit is None:  # excluded, ambiguous or duplicate in the private overlay
                continue
            work, pos, cue, title, place, source = hit
            if counts and quantities(cue) != counts:
                continue
            if usable(cue, source) and not hidden(cue) and key(norm(cue)) not in self.glossed:
                label = f'{source} · {title}' if source else title
                pool.append((rank(score, place, cue, source=source), score, place, label, cue, (work, pos), None))
        def context(t):
            return '' if hidden(t) or key(norm(t)) in blocked_cues else t

        out, seen, titles = [], set(), {}
        for _, score, place, title, cue, location, row in sorted(pool, key=lambda x: -x[0]):
            canonical = key(norm(cue))
            if canonical in seen or titles.get(title, 0) >= per_title:
                continue
            if location:
                work, pos = location
                before, after = self.neighbours(work, pos)
            else:
                before, after = row.get('before') or '', row.get('after') or ''
            out.append((score, place, title, context(before), cue, context(after)))
            seen.add(canonical)
            titles[title] = titles.get(title, 0) + 1
            if len(out) >= k:
                break
        return out


def main():
    a = sys.argv[1:]
    if a[:1] == ['--local-pairs']:
        os.umask(0o077)
        return add_pairs(a[1], LOCAL_PAIRS)
    if a[:1] == ['--pairs']:
        return add_pairs(a[1])
    if a[:1] == ['--select']:
        return select()
    if a[:1] == ['--add']:
        return add(a[1], a[a.index('--title') + 1], a[a.index('--city') + 1])
    if a[:1] == ['--build']:
        return build(int(a[a.index('--workers') + 1]) if '--workers' in a else 8)
    k = int(a[a.index('--max') + 1]) if '--max' in a else 4
    from parallel import exclusions
    vec = pv.embed(pv.client(), [a[0]])[0]
    place = a[a.index('--city') + 1] if '--city' in a else ''
    for score, city, title, before, cue, after in Index().near(vec, k, text=a[0], city=place, excl=exclusions()):
        print(f'{score:.3f} [{city}] {title}')
        for mark, t in (('  ', before), ('> ', cue), ('  ', after)):
            if t:
                print('   ' + mark + t)


if __name__ == '__main__':
    main()
