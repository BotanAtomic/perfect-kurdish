#!/usr/bin/env python3
"""Meaning search over Soranî text itself: an idea in any language -> real Soranî passages that say it.

  sorani_vec.py --select [--n 1000000]   pick the passages to embed from sorani.db (all spoken ones,
                                         then a balanced sample of books, press, Wikipedia and web)
  sorani_vec.py --build [--workers 8] [--limit N]   embed them (Gemini, 768 dims), up to row N; resumes where it stopped
  sorani_vec.py "<idea, any language>" [--spoken] [--source books] [--max 8]

Files in corpora-local/: sorani-vec.db (the selected passages, id = vector row + 1) and
sorani-vec.f32 (float32 vectors, normalised). Queries use Gemini's query format, passages its
document format. Measured 2026-12-12: an English sentence finds its Soranî translation first 95 %
of the time among 5,000 similar sentences (99 % in the top 5).
"""
import array, ctypes, heapq, mmap, os, random, sqlite3, sys, threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import corpora_dir  # noqa: E402
import parallel_vec as pv  # noqa: E402

HOME = corpora_dir()
SRC, DB, VEC, DIMS = HOME + '/sorani.db', HOME + '/sorani-vec.db', HOME + '/sorani-vec.f32', pv.DIMS
# share of the sample per source family, after every spoken passage is taken
SHARES = {'books-ukh': 0.28, 'asosoft': 0.26, 'web-wikipedia': 0.16, 'news-pewan': 0.10, 'web-fineweb-2': 0.20}
ALL = ('cordi-films', 'zainab-podcasts', 'storybooks', 'common-voice')


def select(n):
    if os.path.exists(DB):
        sys.exit('sorani-vec.db exists: delete it and sorani-vec.f32 to select again')
    random.seed(20261212)
    src = sqlite3.connect(f'file:{SRC}?mode=ro', uri=True)
    keep, pools = [], {s: [] for s in SHARES}
    quota = {}
    for i, (rid, text, source, register) in enumerate(src.execute('select rowid, text, source, register from t')):
        if source in ALL:
            if len(text) >= 12:
                keep.append((rid, text, source, register))
        elif source in pools and 60 <= len(text) <= 320 and text.count(' ') >= 7:
            pool = pools[source]  # reservoir sampling, sized after the first pass over the spoken sources
            cap = quota.setdefault(source, int(n * SHARES[source]))
            seen = quota[source + '#'] = quota.get(source + '#', 0) + 1
            if len(pool) < cap:
                pool.append((rid, text, source, register))
            else:
                j = random.randrange(seen)
                if j < cap:
                    pool[j] = (rid, text, source, register)
        if i % 2000000 == 0:
            print('scanned', i, flush=True)
    room = n - len(keep)
    for s, pool in pools.items():
        keep += pool[:int(room * SHARES[s])]
    random.shuffle(keep)
    db = sqlite3.connect(DB)
    db.execute('create table v(id integer primary key, rid int, text text, source text, register text)')
    db.executemany('insert into v(rid, text, source, register) values (?,?,?,?)', keep)
    db.commit()
    for row in db.execute('select source, count(*), sum(length(text)) from v group by 1 order by 2 desc'):
        print(*row)
    print('selected', len(keep))


def build(workers, limit=None):
    total = sqlite3.connect(DB).execute('select max(id) from v').fetchone()[0]
    total = min(total, limit or total)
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
            rows = local.db.execute('select text from v where id > ? and id <= ? order by id', (start, start + step)).fetchall()
            vecs = pv.embed(c, [r[0] for r in rows])
            with lock:
                results[start] = vecs
                while written[0] in results:
                    for v in results.pop(written[0]):
                        out.write(array.array('f', v).tobytes())
                    written[0] += step
                    if written[0] % 5000 == 0:
                        out.flush()
                    if written[0] % 50000 == 0:
                        print(f'{min(written[0], total)}/{total}', flush=True)

    threads = [threading.Thread(target=work) for _ in range(workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    out.close()
    print('done', os.path.getsize(VEC) // (4 * DIMS), 'vectors', flush=True)


class Index:
    """Exact cosine search over the vector file (Accelerate sgemv); loads the vectors into memory."""

    def __init__(self):
        fh = open(VEC, 'rb')
        mm = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
        self.n = len(mm) // (4 * DIMS)
        self.gemv = pv._sgemv()
        self.mat = (ctypes.c_float * (self.n * DIMS))()
        ctypes.memmove(self.mat, mm[:self.n * DIMS * 4], self.n * DIMS * 4)
        self.scores = (ctypes.c_float * self.n)()
        self.db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True, check_same_thread=False)
        self.client = pv.client()

    def search(self, text, k=8, spoken=False, source=None):
        if spoken:
            from spoken_index import SOURCES, REGISTERS
        q = (ctypes.c_float * DIMS)(*self.client.embed_query(text))
        self.gemv(101, 111, self.n, DIMS, 1.0, self.mat, DIMS, q, 1, 0.0, self.scores, 1)
        s, out = self.scores, []
        for score, j in heapq.nlargest(k * (40 if spoken or source else 1), ((s[j], j) for j in range(self.n))):
            text_, src, reg = self.db.execute('select text, source, register from v where id = ?', (j + 1,)).fetchone()
            if (spoken and (src not in SOURCES or reg not in REGISTERS)) or (source and not src.startswith(source)):
                continue
            out.append((score, src, reg, text_))
            if len(out) >= k:
                break
        return out


def main():
    a = sys.argv[1:]
    if a[:1] == ['--select']:
        return select(int(a[a.index('--n') + 1]) if '--n' in a else 1000000)
    if a[:1] == ['--build']:
        return build(int(a[a.index('--workers') + 1]) if '--workers' in a else 8,
                     int(a[a.index('--limit') + 1]) if '--limit' in a else None)
    k = int(a[a.index('--max') + 1]) if '--max' in a else 8
    source = a[a.index('--source') + 1] if '--source' in a else None
    for score, src, reg, text in Index().search(a[0], k, '--spoken' in a, source):
        print(f"- [{src} · {reg}] {score:.2f} " + ' / '.join(text.split('\n'))[:300])


if __name__ == '__main__':
    main()
