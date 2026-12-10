#!/usr/bin/env python3
"""Translation bench from an English-Soranî reference set downloaded in corpora-local.

Usage: make_pair_bench.py flores|flores-dev|tatoeba <out_dir> <seed> [n=100] [--avoid <key.json>]
flores : FLORES-200 devtest (professional translations, news and encyclopedia).
tatoeba: Tatoeba ckb-eng pairs (volunteer translations, everyday sentences), keeping
         only sentences that do NOT appear verbatim in the corpus index (Common Voice
         reads many Tatoeba sentences aloud).
Writes items.json [{"id", "en"}], key.json [{"id", "en", "ref"}] and base/ (a copy of
the base with the meaning search locked to non-app collections).
"""
import json, os, random, shutil, sqlite3, sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B + '/tools')
from norm import norm, corpora_dir  # noqa: E402

kind, out, seed = sys.argv[1], os.path.abspath(sys.argv[2]), int(sys.argv[3])
args = [x for x in sys.argv[4:] if not x.startswith('--')]
n = int(args[0]) if args and args[0].isdigit() else 100
avoid = {k['en'] for k in json.load(open(sys.argv[sys.argv.index('--avoid') + 1]))} if '--avoid' in sys.argv else set()
D = corpora_dir() + '/downloads-2026-12-10/'
random.seed(seed)
if kind.startswith('flores'):
    split = 'dev' if kind == 'flores-dev' else 'devtest'
    F = D + f'flores200/flores200_dataset/{split}/'
    pairs = list(zip(open(F + f'eng_Latn.{split}').read().splitlines(), open(F + f'ckb_Arab.{split}').read().splitlines()))
    pick = random.sample([p for p in pairs if p[0] not in avoid], n)
else:
    pairs = [(p['en'], p['ckb']) for p in map(json.loads, open(D + 'tatoeba/ckb-eng-pairs.jsonl'))]
    random.shuffle(pairs)
    db = sqlite3.connect(f'file:{corpora_dir()}/sorani.db?mode=ro', uri=True)
    pick, seen = [], set()
    for en, ckb in pairs:
        w = norm(ckb).replace('"', ' ').split()
        if len(w) < 3 or ckb in seen or en in avoid:
            continue
        if db.execute('select 1 from t where t match ? limit 1', ('"' + ' '.join(w) + '"',)).fetchone():
            continue
        seen.add(ckb)
        pick.append((en, ckb))
        if len(pick) == n:
            break
key = [{'id': i, 'en': en, 'ref': ckb} for i, (en, ckb) in enumerate(pick, 1)]
if os.path.exists(out):
    shutil.rmtree(out)
shutil.copytree(B, out + '/base', ignore=shutil.ignore_patterns(
    '.git', 'evals', 'requests', 'BRIEF.md', 'agents', 'corpora-local', '__pycache__'))
sem = out + '/base/tools/semantic.py'
src = open(sem).read()
open(sem, 'w').write(src.replace("    a = p.parse_args()\n", "    a = p.parse_args()\n    a.no_app = True\n", 1))
# FLORES sentences come in whole articles: hide the entire split so that neighbouring
# sentences of the same article (same names and terms) never reach the memory.
hidden = [x for en, ckb in pairs for x in (en, ckb)] if kind.startswith('flores') else [k[v] for k in key for v in ('en', 'ref')]
json.dump(hidden, open(out + '/base/tools/.parallel-exclude.json', 'w'), ensure_ascii=False)
json.dump([{'id': k['id'], 'en': k['en']} for k in key], open(out + '/items.json', 'w'), ensure_ascii=False, indent=1)
json.dump(key, open(out + '/key.json', 'w'), ensure_ascii=False, indent=1)
print(kind, len(key), 'items')
