#!/usr/bin/env python3
"""Experiment: how many retrieved examples per sentence, with a lean translate-only prompt.
  exp_shots.py <bench_dir> <k> [--model opus]     writes <bench>/run-shots<k>/answers.json and prints chrF++.
Use a fresh development set from make_pair_bench.py or make_cordi_bench.py."""
from pathlib import Path
import json, os, sqlite3, sys
from concurrent.futures import ThreadPoolExecutor
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B + '/tools')
sys.path.insert(0, B + '/evals')
import engine
import parallel as pm  # noqa: E402
from score_translation import chrf, chrf_stats  # noqa: E402
from norm import norm as _n  # noqa: E402
D = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')
norm = lambda s: _n(s).translate(D)  # noqa: E731

if len(sys.argv) < 3:
    sys.exit(__doc__)
bench, k = sys.argv[1].rstrip('/'), int(sys.argv[2])
model = sys.argv[sys.argv.index('--model') + 1] if '--model' in sys.argv else 'opus'
spoken = sys.argv[sys.argv.index('--spoken') + 1] if '--spoken' in sys.argv else ''   # sem | rand
items = json.load(open(bench + '/items.json'))
key = {x['id']: x for x in json.load(open(bench + '/key.json'))}
task_file = Path(bench, 'TASK.txt')
task = (task_file.read_text(encoding='utf-8').split('Write answers.json')[0].strip()
        if task_file.is_file() else 'Translate each English sentence into Central Kurdish (Soranî). Keep its id.')
excl = set()
for s in json.load(open(bench + '/base/tools/.parallel-exclude.json')):
    excl.update((pm.key(s), pm.norm(s)))
refs = {norm(v) for x in key.values() for kk, v in x.items() if kk not in ('id', 'en') and isinstance(v, str)}
db = sqlite3.connect(f'file:{pm.DB}?mode=ro', uri=True, check_same_thread=False)
idx, vecs = pm.meaning_index([it['en'] for it in items], bool(k))
leaks = 0
shots = {}
for it, v in zip(items, vecs):
    hits = pm.search(db, it['en'], k, None, frozenset(excl), idx, v) if k else []
    keep = [(en, ckb) for en, ckb, src in hits if norm(ckb) not in refs]
    leaks += len(hits) - len(keep)
    shots[it['id']] = keep
speech = {}
if spoken:
    import random
    import sorani_vec as sv
    ix = sv.Index()
    ref_lines = [r for r in refs if r.count(' ') >= 2]

    # --nofilms: also drop every passage of the films (whole series) the CORDI test lines come from
    import re
    base = lambda t: re.sub(r'\s*\d+$', '', t or '')  # noqa: E731
    bad_films = {base(t) for t in json.load(open(sys.argv[sys.argv.index('--nofilms') + 1]))} if '--nofilms' in sys.argv else set()
    bad_text = set()
    if bad_films:
        src = sqlite3.connect(f'file:{sv.SRC}?mode=ro', uri=True)
        for rid, in ix.db.execute("select rid from v where source = 'cordi-films' and id <= ?", (ix.n,)):
            text, ref_ = src.execute('select text, ref from t where rowid = ?', (rid,)).fetchone()
            if base(ref_) in bad_films:
                bad_text.add(text)
        print('passages dropped with their film:', len(bad_text), flush=True)

    def clean(text):  # never show a passage that holds a reference line of this bench
        n = norm(text)
        return text not in bad_text and not any(r in n for r in ref_lines)
    pool = [t for (t,) in ix.db.execute("select text from v where id <= ? and register like 'spoken%'", (ix.n,)) if clean(t)]
    random.seed(7)
    for it in items:
        if spoken == 'rand':
            speech[it['id']] = random.sample(pool, 3)
        else:
            hits = [t for _, _, _, t in ix.search(it['en'], 60, spoken=True) if clean(t)]
            speech[it['id']] = hits[:3]
SCHEMA = {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "object", "properties": {
    "id": {"type": "integer"}, "ckb": {"type": "string"}}, "required": ["id", "ckb"], "additionalProperties": False}}},
    "required": ["items"], "additionalProperties": False}
SYSTEM = task + ' Use similar translations and spoken examples only for language and style. Return one translation per id.'


def batch(chunk):
    parts = []
    for it in chunk:
        ex = '\n'.join(f'  {en} => {ckb}' for en, ckb in shots[it['id']])
        sp = ''.join('\n  [real speech] ' + ' / '.join(t.split('\n'))[:220] for t in speech.get(it['id'], []))
        parts.append(f"## id {it['id']}: {it['en']}\n{ex}{sp}")
    provider = 'codex' if model.startswith('gpt') else 'claude'
    return engine.call(provider, model, None, SYSTEM, '\n\n'.join(parts), SCHEMA)


chunks = [items[i:i + 25] for i in range(0, len(items), 25)]
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(batch, chunks))
ans = {a['id']: a['ckb'] for r in res for a in r}
out = f'{bench}/run-shots{k}' + ('-' + spoken if spoken else '') + ('-nofilms' if '--nofilms' in sys.argv else '') + ('' if model == 'opus' else '-' + model)
os.makedirs(out, exist_ok=True)
json.dump([{'id': i, 'ckb': c} for i, c in ans.items()], open(out + '/answers.json', 'w'), ensure_ascii=False, indent=1)
ref = lambda i: norm(key[i].get('Standard') or key[i]['ref'])  # noqa: E731
if set(ans) != set(key):
    raise ValueError('Answer IDs must match the benchmark exactly')
ids = list(key)
score = chrf([chrf_stats(norm(ans[i]), ref(i)) for i in ids])
exact = sum(norm(ans[i]) == ref(i) for i in ids)
from score_translation import sentence_chrf, VARIANTS  # noqa: E402
best = chrf([chrf_stats(norm(ans[i]), max([norm(key[i][v]) for v in VARIANTS if key[i].get(v)] or [ref(i)],
                                          key=lambda x: sentence_chrf(norm(ans[i]), x))) for i in ids])
print(f"{os.path.basename(bench)} k={k} spoken={spoken or '-'}{' nofilms' if '--nofilms' in sys.argv else ''} best-variant {best:.1f} {model}: chrF++ {score:.1f} exact {exact} n={len(ids)} leaks_removed={leaks}", flush=True)
