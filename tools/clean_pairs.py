#!/usr/bin/env python3
"""Find the pairs of a translation-memory source whose two sides do not mean the same.

  clean_pairs.py score <source>          embed the Soranî side of every pair of the source (Gemini, paid per use)
                                         and write its cosine with the English vector already in the memory
                                         -> corpora-local/pair-scores-<source>.jsonl (resumable)
  clean_pairs.py show <source> [--at 0.72]      a few pairs around a cosine, to choose the floor
  clean_pairs.py drop <source> --floor 0.72     delete the pairs under the floor from the memory

Fan subtitles are aligned by time, so a line often sits next to the wrong translation. Real translation
pairs measure about 0.77-0.90, unrelated ones 0.58-0.69 (2026-12-12).
"""
import array, json, mmap, os, sqlite3, sys, threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import corpora_dir  # noqa: E402
import parallel_vec as pv  # noqa: E402

cmd, source = sys.argv[1], sys.argv[2]
OUT = f'{corpora_dir()}/pair-scores-{source}.jsonl'
opt = lambda n, d: type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d  # noqa: E731

if cmd == 'score':
    db = sqlite3.connect(f'file:{pv.DB}?mode=ro', uri=True)
    done = {(r['en'], r['ckb']) for r in map(json.loads, open(OUT, encoding='utf-8'))} if os.path.exists(OUT) else set()
    rows = [r for r in db.execute('select en, ckb, u from pp where source = ?', (source,)) if (r[0], r[1]) not in done]
    print(len(done), 'done,', len(rows), 'to score,', sum(len(r[1]) for r in rows), 'Soranî characters', flush=True)
    fh = open(pv.VEC, 'rb')
    mm = mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ)
    c, lock, nxt, out = pv.client(), threading.Lock(), [0], open(OUT, 'a', encoding='utf-8')

    def work():
        while True:
            with lock:
                s = nxt[0]
                nxt[0] += 100
            part = rows[s:s + 100]
            if not part:
                return
            vecs = pv.embed(c, [r[1] for r in part])
            with lock:
                for (en, ckb, u), v in zip(part, vecs):
                    e = array.array('f', mm[(u - 1) * 4 * pv.DIMS:u * 4 * pv.DIMS])
                    out.write(json.dumps({'en': en, 'ckb': ckb, 'cos': round(sum(a * b for a, b in zip(e, v)), 3)}, ensure_ascii=False) + '\n')
                if s % 20000 == 0:
                    out.flush()
                    print(s, flush=True)
    threads = [threading.Thread(target=work) for _ in range(8)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    out.close()
    print('scored', flush=True)
else:
    rows = list(map(json.loads, open(OUT, encoding='utf-8')))
    if cmd == 'show':
        at = opt('--at', 0.72)
        cs = sorted(r['cos'] for r in rows)
        print('pairs', len(rows), 'cosine at 5/25/50/75/95 %:', [cs[int(len(cs) * f)] for f in (.05, .25, .5, .75, .95)])
        for f in (0.6, 0.65, 0.7, 0.72, 0.75, 0.8):
            print(f'  under {f}: {sum(c < f for c in cs)} ({100 * sum(c < f for c in cs) / len(cs):.0f} %)')
        import random
        random.seed(5)
        for r in random.sample([r for r in rows if abs(r['cos'] - at) < 0.01], 14):
            print(r['cos'], '|', r['en'][:70], '=>', r['ckb'][:70])
    elif cmd == 'drop':
        floor = opt('--floor', 0.0)
        bad = {(r['en'], r['ckb']) for r in rows if r['cos'] < floor}
        db = sqlite3.connect(pv.DB)
        # neither table has an index on these columns: collect the row ids in one pass, then delete by id
        for table in ('pp', 'p'):
            ids = [(i,) for i, en, ckb in db.execute(f'select rowid, en, ckb from {table} where source = ?', (source,)) if (en, ckb) in bad]
            db.executemany(f'delete from {table} where rowid = ?', ids)
            print(f'{table}: {len(ids)} pairs removed')
        db.commit()
