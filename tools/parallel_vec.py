#!/usr/bin/env python3
"""Meaning vectors for the English side of the translation memory (corpora-local/parallel.db).

Usage: parallel_vec.py --build [--workers 8]   (embed every distinct English sentence; resumable)
       parallel_vec.py "<English>" [--max 5]   (closest pairs by meaning, for a quick look)

Vectors: Gemini embeddings (the studio's client and key), 768 dims, normalised, both sides
embedded as documents so that sentence-to-sentence similarity is symmetric. Stored as raw
little-endian float32 in corpora-local/parallel-vec.f32, row i = table u row id i+1.
"""
import array, ctypes, ctypes.util, heapq, json, mmap, os, sqlite3, sys, threading, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import corpora_dir, studio_dir  # noqa: E402

STUDIO = studio_dir()
DB = corpora_dir() + '/parallel.db'
VEC = corpora_dir() + '/parallel-vec.f32'
DIMS = 768


def client():
    sys.path.insert(0, STUDIO)
    from gemini_client import GeminiClient
    provider = GeminiClient()
    if not provider.has_key:
        raise RuntimeError('Set GEMINI_API_KEY to use meaning search')
    return provider


def embed(c, texts):
    """Documents-style embeddings for a list of texts, with patient retries on rate limits."""
    for attempt in range(8):
        try:
            return c.embed_documents([t[:2000] for t in texts])
        except Exception as e:  # GeminiError: status and retry hint only, never the body
            status = getattr(e, 'status', None)
            if status not in (429, 500, 502, 503, 504, None) or attempt == 7:
                raise
            time.sleep(min(60, (getattr(e, 'retry_after', None) or 2 ** attempt)))


def build(workers):
    db = sqlite3.connect(DB)
    if not db.execute("select 1 from sqlite_master where name='u'").fetchone():
        db.execute('create table u(id integer primary key, en text unique)')
        db.execute('insert or ignore into u(en) select en from p order by tier, rowid')
        db.execute('create table pp(en text, ckb text, source text, tier int, u int)')
        db.execute('insert into pp select p.en, p.ckb, p.source, p.tier, u.id from p join u on u.en = p.en')
        db.execute('create index pp_u on pp(u)')
        db.commit()
    total = db.execute('select max(id) from u').fetchone()[0]
    done = os.path.getsize(VEC) // (4 * DIMS) if os.path.exists(VEC) else 0
    print(f'{done}/{total} already embedded', flush=True)
    c = client()
    step, lock, results, nxt = 100, threading.Lock(), {}, [done]
    out = open(VEC, 'ab')
    written = [done]

    def work():
        while True:
            with lock:
                start = nxt[0]
                if start >= total:
                    return
                nxt[0] += step
            rows = db_local().execute('select en from u where id > ? and id <= ? order by id', (start, start + step)).fetchall()
            vecs = embed(c, [r[0] for r in rows])
            with lock:
                results[start] = vecs
                while written[0] in results:
                    for v in results.pop(written[0]):
                        out.write(array.array('f', v).tobytes())
                    written[0] += step
                    if written[0] % 20000 == 0:
                        out.flush()
                        print(f'{min(written[0], total)}/{total}', flush=True)

    local = threading.local()

    def db_local():
        if not hasattr(local, 'db'):
            local.db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
        return local.db

    threads = [threading.Thread(target=work) for _ in range(workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    out.close()
    print('done', os.path.getsize(VEC) // (4 * DIMS), 'vectors', flush=True)


def _sgemv():
    p, i = ctypes.POINTER(ctypes.c_float), ctypes.c_int
    for name in ('Accelerate', 'openblas', 'blas'):
        path = ctypes.util.find_library(name)
        if path:
            try:
                f = ctypes.CDLL(path).cblas_sgemv
                break
            except (OSError, AttributeError):
                continue
    else:
        raise RuntimeError('Install a BLAS library providing cblas_sgemv')
    f.restype = None
    f.argtypes = [i, i, i, i, ctypes.c_float, p, i, p, i, ctypes.c_float, p, i]
    return f


class Index:
    """Exact cosine search over the memory-mapped vector file (BLAS sgemv)."""

    def __init__(self):
        self.fh = open(VEC, 'rb')
        self.mm = mmap.mmap(self.fh.fileno(), 0, access=mmap.ACCESS_READ)
        self.n = len(self.mm) // (4 * DIMS)
        self.gemv = _sgemv()
        # ctypes cannot point into a read-only mmap; read once into a C array (about 1.4 GB).
        self.mat = (ctypes.c_float * (self.n * DIMS))()
        ctypes.memmove(self.mat, self.mm[:self.n * DIMS * 4], self.n * DIMS * 4)
        self.scores = (ctypes.c_float * self.n)()

    def top(self, vec, k):
        q = (ctypes.c_float * DIMS)(*vec)
        # CblasRowMajor=101, CblasNoTrans=111: scores = M · q
        self.gemv(101, 111, self.n, DIMS, 1.0, self.mat, DIMS, q, 1, 0.0, self.scores, 1)
        s = self.scores
        return heapq.nlargest(k, ((s[j], j + 1) for j in range(self.n)))


def main():
    a = sys.argv[1:]
    if a[:1] == ['--build']:
        return build(int(a[a.index('--workers') + 1]) if '--workers' in a else 8)
    n = int(a[a.index('--max') + 1]) if '--max' in a else 5
    idx = Index()
    db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    for score, uid in idx.top(embed(client(), [a[0]])[0], n):
        for en, ckb, src in db.execute('select en, ckb, source from pp where u = ? limit 1', (uid,)):
            print(f'- {score:.2f} [{src}] {en} => {ckb}')


if __name__ == '__main__':
    main()
