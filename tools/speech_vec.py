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
       speech_vec.py "<idea, any language>" [--max 4] [--city <city>]

The passage index (sorani_vec.py) matches a line against five cues at once, which blurs the match.
Here the match is on one cue; the cue before and the cue after come back with it, so the writer
sees how the line sits in a real exchange. Results are capped per title so one series cannot fill
the examples. Bench lines (CORDI alignment file) are left out.
"""
import array, ctypes, heapq, json, mmap, os, re, sqlite3, sys, threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm, corpora_dir  # noqa: E402
import parallel_vec as pv  # noqa: E402

HOME = corpora_dir()
SRC = HOME + '/catalogue-2026-12-09/index/dialogues-films.jsonl'
DB = HOME + '/speech.db'
PAIRS = HOME + '/speech-pairs.db'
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


def add_pairs(path):
    """Add checked turns only. Keep both vectors and their metadata in one transaction."""
    from build_index import cordi_test_lines
    with open(path, encoding='utf-8') as f:
        rows = json.load(f)
    if not rows or len(set(r['id'] for r in rows)) != len(rows):
        raise ValueError('Expected distinct ids for checked dialogue')
    test = cordi_test_lines()
    for r in rows:
        if not all(r.get(field) for field in ('id', 'en', 'ckb', 'source', 'title', 'city')):
            raise ValueError('Incomplete dialogue record')
        if norm(r['ckb']) in test or '(؟)' in r['ckb'] or any('\n' in r[x] for x in ('en', 'ckb')):
            raise ValueError('Unclear, multiline or held-out dialogue')
    with sqlite3.connect(PAIRS) as db:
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


def load_pairs():
    if not os.path.isfile(PAIRS):
        return []
    with sqlite3.connect(f'file:{PAIRS}?mode=ro', uri=True) as db:
        return [(json.loads(m), array.array('f', c), array.array('f', e))
                for m, c, e in db.execute('select metadata, ckb, en from pairs')]


class Index:
    """Rank cues by similarity. Each hit is (score, city, title, before, cue, after)."""

    def __init__(self):
        fh = open(VEC, 'rb')
        mm = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
        self.n = len(mm) // (4 * DIMS)
        self.gemv = pv._sgemv()
        self.mat = (ctypes.c_float * (self.n * DIMS))()
        ctypes.memmove(self.mat, mm[:self.n * DIMS * 4], self.n * DIMS * 4)
        self.scores = (ctypes.c_float * self.n)()
        self.db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True, check_same_thread=False)
        self.pairs = load_pairs()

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
        self._pairs = rows
        self.glosses = {r['ckb']: r['en'] for r, _, _ in rows}
        self.glossed = {key(norm(cue)) for cue in self.glosses}
        self.pair_matrix = (ctypes.c_float * len(vectors)).from_buffer(vectors)
        self.pair_scores = (ctypes.c_float * (2 * len(rows)))()

    def near(self, vec, k=4, per_title=1, *, text='', city='', excl=frozenset()):
        """Prefer matching questions and requested region. Return similarity before ranking bonuses."""
        from dialogue_rank import features, preference
        from parallel import key
        query = features(text) if text else {}
        if k <= 0:
            return []

        def hidden(line):
            return excl and (norm(line) in excl or key(norm(line)) in excl)

        def rank(score, place, cue, gloss=''):
            signals = {'question': True} if '?' in cue or '؟' in cue else {}
            if gloss:
                signals = features(gloss)
            bonus = .018 if city and city == place else 0
            return score + bonus + .05 * (preference(query, signals) - 1)

        q = (ctypes.c_float * DIMS)(*vec)
        self.gemv(101, 111, self.n, DIMS, 1.0, self.mat, DIMS, q, 1, 0.0, self.scores, 1)
        s, pool = self.scores, []
        if self.pairs:
            self.gemv(101, 111, len(self.pair_scores), DIMS, 1.0, self.pair_matrix, DIMS,
                      q, 1, 0.0, self.pair_scores, 1)
        direct_hits = heapq.nlargest(max(50, k * 12), ((s[j], j) for j in range(self.n)))
        for i, (row, _, _) in enumerate(self.pairs):
            cue, place = row['ckb'], row['city']
            # A matching raw transcript must not bypass a conflicting or excluded gloss.
            if hidden(cue) or hidden(row['en']):
                continue
            direct, english = self.pair_scores[2 * i:2 * i + 2]
            score = max(direct, .65 * english + .35 * direct)
            pool.append((rank(score, place, cue, row['en']), score, place, row['title'], cue, None, row))
        for score, j in direct_hits:
            work, pos, cue, title, place = self.db.execute(
                'select work, pos, text, title, city from c where v = ?', (j + 1,)).fetchone()
            if cue and not hidden(cue) and key(norm(cue)) not in self.glossed:
                pool.append((rank(score, place, cue), score, place, title, cue, (work, pos), None))
        out, seen, titles = [], set(), {}
        for _, score, place, title, cue, location, row in sorted(pool, key=lambda x: -x[0]):
            canonical = key(norm(cue))
            if canonical in seen or titles.get(title, 0) >= per_title:
                continue
            if location:
                work, pos = location
                side = dict(self.db.execute('select pos, text from c where work = ? and pos in (?, ?)',
                                            (work, pos - 1, pos + 1)))
                before, after = side.get(pos - 1, ''), side.get(pos + 1, '')
            else:
                before, after = row.get('before') or '', row.get('after') or ''
            out.append((score, place, title, '' if hidden(before) else before, cue, '' if hidden(after) else after))
            seen.add(canonical)
            titles[title] = titles.get(title, 0) + 1
            if len(out) >= k:
                break
        return out


def main():
    a = sys.argv[1:]
    if a[:1] == ['--pairs']:
        return add_pairs(a[1])
    if a[:1] == ['--select']:
        return select()
    if a[:1] == ['--add']:
        return add(a[1], a[a.index('--title') + 1], a[a.index('--city') + 1])
    if a[:1] == ['--build']:
        return build(int(a[a.index('--workers') + 1]) if '--workers' in a else 8)
    k = int(a[a.index('--max') + 1]) if '--max' in a else 4
    vec = pv.embed(pv.client(), [a[0]])[0]
    place = a[a.index('--city') + 1] if '--city' in a else ''
    for score, city, title, before, cue, after in Index().near(vec, k, text=a[0], city=place):
        print(f'{score:.3f} [{city}] {title}')
        for mark, t in (('  ', before), ('> ', cue), ('  ', after)):
            if t:
                print('   ' + mark + t)


if __name__ == '__main__':
    main()
