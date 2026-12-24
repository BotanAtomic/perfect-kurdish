#!/usr/bin/env python3
"""Filter the NLLB mined Soranî–English bitext down to pairs that really are translations.

  add_nllb.py --from 0 --to 165000 [--floor 0.82]
      reads lines [from, to) of corpora-local/downloads-2026-12-12/nllb/ckb_Arab-eng_Latn.gz (sorted by
      mining score, best first), drops what is plainly unusable, embeds both sides (Gemini, paid per use)
      and appends the pairs whose two sides are close in meaning to nllb-filtered.jsonl (resumable).
Then: parallel.py --add nllb ; parallel_vec.py --build

The file is mined from web crawls (Bible, Quran, Wikipedia, news, forums): the two sides are often only
similar, not translations. Measured on a sample (2026-12-12): real translation pairs score 0.84-0.90
(cosine between the two sides), unrelated pairs 0.58-0.69; the floor keeps the first kind.
Source: NLLB (Meta AI), mined bitext released by AllenAI, https://huggingface.co/datasets/allenai/nllb
"""
import gzip, json, os, re, sys, threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import corpora_dir  # noqa: E402
import parallel as pm  # noqa: E402
import parallel_vec as pv  # noqa: E402

D = corpora_dir() + '/downloads-2026-12-12/nllb/'
OUT = D + 'nllb-filtered.jsonl'
a = sys.argv[1:]
opt = lambda n, d: type(d)(a[a.index(n) + 1]) if n in a else d  # noqa: E731
lo, hi, floor = opt('--from', 0), opt('--to', 165000), opt('--floor', 0.82)
SORANI = re.compile('[ڕڵێۆەڤگچپژ]')
BROKEN = re.compile('[؀-ۿ]ه [؀-ۿ]')  # old encodings write «ە» as «ه » inside words


def usable(en, ckb):
    if not pm.good(en, ckb) or len(en.split()) < 4 or len(en) > 300:
        return False
    if not SORANI.search(ckb) or len(BROKEN.findall(ckb)) >= 2 or re.search('[A-Za-z]{3}', ckb):
        return False
    return not re.match(r'\s*[\[(]?\d', en)  # verse and list numbers


done_to = 0
if os.path.exists(OUT + '.state'):
    done_to = json.load(open(OUT + '.state'))['to']
start = max(lo, done_to)
rows, seen = [], set()
with gzip.open(D + 'ckb_Arab-eng_Latn.gz', 'rt', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if i >= hi:
            break
        if i < start:
            continue
        p = line.rstrip('\n').split('\t')
        ckb, en = pm.modern(p[0]), p[1].strip()
        k = pm.key(en)
        if k in seen or not usable(en, ckb):
            continue
        seen.add(k)
        rows.append((en, ckb, float(p[2])))
chars = sum(len(e) + len(c) for e, c, _ in rows)
print(f'lines {start}-{hi}: {len(rows)} usable pairs, {chars} characters to embed', flush=True)
if '--dry' in a:
    sys.exit()
c = pv.client()
lock, kept, nxt = threading.Lock(), [0], [0]
out = open(OUT, 'a', encoding='utf-8')


def work():
    while True:
        with lock:
            s = nxt[0]
            nxt[0] += 100
        part = rows[s:s + 100]
        if not part:
            return
        ev, kv = pv.embed(c, [r[0] for r in part]), pv.embed(c, [r[1] for r in part])
        with lock:
            for (en, ckb, score), x, y in zip(part, ev, kv):
                cos = sum(p_ * q for p_, q in zip(x, y))
                if cos >= floor:
                    out.write(json.dumps({'en': en, 'ckb': ckb, 'mined': round(score, 3), 'cos': round(cos, 3)}, ensure_ascii=False) + '\n')
                    kept[0] += 1
            if s % 10000 == 0:
                out.flush()
                print(f'{s}/{len(rows)} kept {kept[0]}', flush=True)


threads = [threading.Thread(target=work) for _ in range(8)]
[t.start() for t in threads]
[t.join() for t in threads]
out.close()
json.dump({'to': hi}, open(OUT + '.state', 'w'))
print('kept', kept[0], 'of', len(rows), flush=True)
