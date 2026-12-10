#!/usr/bin/env python3
"""Translation bench from an English-Soranî reference set downloaded in corpora-local.

Usage: make_pair_bench.py flores|tatoeba <out_dir> <seed> [n=100]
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
n = int(sys.argv[4]) if len(sys.argv) > 4 else 100
D = corpora_dir() + '/downloads-2026-12-10/'
random.seed(seed)
if kind == 'flores':
    F = D + 'flores200/flores200_dataset/devtest/'
    pairs = list(zip(open(F + 'eng_Latn.devtest').read().splitlines(), open(F + 'ckb_Arab.devtest').read().splitlines()))
    pick = random.sample(pairs, n)
else:
    pairs = [(p['en'], p['ckb']) for p in map(json.loads, open(D + 'tatoeba/ckb-eng-pairs.jsonl'))]
    random.shuffle(pairs)
    db = sqlite3.connect(f'file:{corpora_dir()}/sorani.db?mode=ro', uri=True)
    pick, seen = [], set()
    for en, ckb in pairs:
        w = norm(ckb).replace('"', ' ').split()
        if len(w) < 3 or ckb in seen:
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
json.dump([{'id': k['id'], 'en': k['en']} for k in key], open(out + '/items.json', 'w'), ensure_ascii=False, indent=1)
json.dump(key, open(out + '/key.json', 'w'), ensure_ascii=False, indent=1)
print(kind, len(key), 'items')
