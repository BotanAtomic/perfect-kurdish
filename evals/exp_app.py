#!/usr/bin/env python3
"""App-strings bench: write reviewed hemû app strings from their English, with those strings hidden from the base.

  exp_app.py make --out DIR                         draw dev (100) and test (100) reviewed strings -> DIR/app-bench.json
  exp_app.py run <name> --out DIR [--set dev|test] [--house none|idf|vec] [--nhouse 3] [--tm 5] [--tmsrc all|ui]
  exp_app.py score <name>... --out DIR [--set dev]

Score: chrF++ against the reviewed wording (one reference; a different good wording scores low, so read it as
"closeness to the house wording"). Both sets are always hidden from every run, so runs stay comparable.
house=idf is the current dossier (word overlap); house=vec finds the nearest reviewed strings by meaning.
"""
from pathlib import Path
import json, os, random, re, sqlite3, sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B + '/tools')
sys.path.insert(0, B + '/evals')
args = sys.argv[1:]
opt = lambda n, d=None: args[args.index(n) + 1] if n in args else d  # noqa: E731
if not args or args[0] not in ('make', 'run', 'score') or '--out' not in args or args[-1] == '--out':
    sys.exit(__doc__)
EVAL = os.path.abspath(os.path.expanduser(args.pop(args.index('--out') + 1)))
args.remove('--out')
BENCH = EVAL + '/app-bench.json'
if args[0] != 'make' and len(args) < 2:
    sys.exit(__doc__)
norm_en = lambda s: ' '.join(re.findall(r"[a-z0-9{}']+", (s or '').lower()))  # noqa: E731
rows = [r for r in map(json.loads, open(B + '/data/app-sorani.jsonl')) if r.get('ckb')]

if args[0] == 'make':
    os.makedirs(EVAL, mode=0o700, exist_ok=True)
    if os.path.exists(BENCH):
        sys.exit('Existing benchmark preserved. Choose a new --out directory.')
    random.seed(20261212)
    seen, pool = set(), []
    for r in rows:
        if r['status'] == 'reviewed' and len(r['en'].split()) >= 3 and norm_en(r['en']) not in seen:
            seen.add(norm_en(r['en']))
            pool.append(r)
    if len(pool) < 200:
        sys.exit('Need at least 200 distinct reviewed English strings.')
    random.shuffle(pool)
    pick = lambda rs: [{'key': r['key'], 'en': r['en'], 'ref': r['ckb']} for r in rs]  # noqa: E731
    json.dump({'dev': pick(pool[:100]), 'test': pick(pool[100:200])}, open(BENCH, 'x'), ensure_ascii=False, indent=1)
    print('pool', len(pool), '-> dev 100, test 100')
    sys.exit()

bench = json.load(open(BENCH))
which = opt('--set', 'dev')
items = bench[which]
hidden_en = {norm_en(x['en']) for s in bench.values() for x in s}
hidden_ckb = {x['ref'] for s in bench.values() for x in s}
from score_translation import chrf, chrf_stats, norm  # noqa: E402
out_dir = f'{EVAL}/app-{which}'
os.makedirs(out_dir, exist_ok=True)


def score(name):
    ans = {a['key']: a['ckb'] for a in json.load(open(f'{out_dir}/{name}.json'))}
    s = chrf([chrf_stats(norm(ans.get(x['key'], '')), norm(x['ref'])) for x in items])
    exact = sum(norm(ans.get(x['key'], '')) == norm(x['ref']) for x in items)
    print(f'app-{which:5} {name:26} chrF++ {s:5.1f}  exact {exact:3d}  n={len(ans)}', flush=True)


if args[0] == 'score':
    for n in args[1:]:
        if not n.startswith('--') and n not in ('dev', 'test'):
            score(n)
    sys.exit()

import engine  # noqa: E402
import parallel as pm  # noqa: E402
import dossier  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402

name, house, nhouse, ntm, tmsrc = args[1], opt('--house', 'idf'), int(opt('--nhouse', 3)), int(opt('--tm', 5)), opt('--tmsrc', 'all')
known = [r for r in rows if r['status'] == 'reviewed' and norm_en(r['en']) not in hidden_en and r['ckb'] not in hidden_ckb]
qs = [x['en'] for x in items]
lines = {x['key']: [] for x in items}
if house == 'idf':
    words = [dossier.en_words(r['en']) for r in known]
    idf = dossier.idf(words)
    for x in items:
        q = dossier.en_words(x['en'])
        near = sorted(((sum(idf(w) for w in q & d), i) for i, d in enumerate(words) if q & d), reverse=True)[:nhouse]
        lines[x['key']] = [f"  ~ {known[i]['key']}: {known[i]['ckb']}  <- {known[i]['en'][:70]}" for _, i in near]
elif house in ('vec', 'hyb'):
    import parallel_vec as pv
    c = pv.client()
    cache = EVAL + '/app-known-vec.json'
    if os.path.exists(cache):
        kv = json.load(open(cache))
    else:
        kv = {}
    todo = [r['en'] for r in known if r['en'] not in kv]
    for i in range(0, len(todo), 100):
        for t, v in zip(todo[i:i + 100], pv.embed(c, todo[i:i + 100])):
            kv[t] = v
    json.dump(kv, open(cache, 'w'))
    qv = pv.embed(c, qs)
    dot = lambda a, b: sum(p * q for p, q in zip(a, b))  # noqa: E731
    for x, v in zip(items, qv):
        near = [i for _, i in sorted(((dot(v, kv[r['en']]), i) for i, r in enumerate(known)), reverse=True)[:nhouse]]
        if house == 'hyb':  # plus the best word-overlap strings the meaning search missed
            q = dossier.en_words(x['en'])
            words = [dossier.en_words(r['en']) for r in known] if 'words' not in globals() else words
            idf = dossier.idf(words)
            for _, i in sorted(((sum(idf(w) for w in q & d), i) for i, d in enumerate(words) if q & d), reverse=True)[:3]:
                if i not in near:
                    near.append(i)
        lines[x['key']] = [f"  ~ {known[i]['key']}: {known[i]['ckb']}  <- {known[i]['en'][:110]}" for i in near]
if ntm:
    excl = frozenset(k for x in bench['dev'] + bench['test'] for k in (pm.key(x['en']), pm.norm(x['ref'])))
    db = sqlite3.connect(f'file:{pm.DB}?mode=ro', uri=True)
    idx, vecs = pm.meaning_index(qs, True)
    for x, v in zip(items, vecs):
        lines[x['key']] += [f'  {en} => {ckb}' for en, ckb, src in pm.search(db, x['en'], ntm, 'ui' if tmsrc == 'ui' else None, excl, idx, v)]

task = {'op': 'write', 'mode': 'written'}
system = engine.system_prompt(task)
header = 'Translate the English app strings. Use the key for UI context. Preserve placeholders.'


def batch(chunk):
    user = header + '\n\n# Items\n' + '\n\n'.join(
        '## ' + json.dumps({'key': x['key'], 'en': x['en']}, ensure_ascii=False) + ('\n' + '\n'.join(lines[x['key']]) if lines[x['key']] else '')
        for x in chunk)
    return engine.call('claude', 'opus', None, system, user, engine.WRITE_SCHEMA)


with ThreadPoolExecutor(4) as ex:
    res = [a for r in ex.map(batch, [items[i:i + 25] for i in range(0, len(items), 25)]) for a in r]
json.dump(res, open(f'{out_dir}/{name}.json', 'w'), ensure_ascii=False, indent=1)
score(name)
