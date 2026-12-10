#!/usr/bin/env python3
"""Translation bench from CORDI's 300 parallel film lines (native reference translations).

Usage: make_cordi_bench.py <out_dir> <seed> [n=100]
Writes <out_dir>/items.json  [{"id", "en"}]          (what the model sees)
       <out_dir>/key.json    [{"id", "en", "Standard", "Silêmanî", "Hewlêr", "Mehabad", "Sine"}]
       <out_dir>/base/       a copy of the base whose meaning search drops any hit
                             that contains a reference line (the studio index holds them)
The corpus index already leaves these lines and the film passages around them out.
"""
import csv, json, os, random, re, shutil, sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B + '/tools')
from norm import norm, corpora_dir  # noqa: E402

out, seed = os.path.abspath(sys.argv[1]), int(sys.argv[2])
n = int(sys.argv[3]) if len(sys.argv) > 3 else 100
rows = list(csv.DictReader(open(corpora_dir() + '/catalogue-2026-12-09/originaux/CORDI-alignements-300.tsv'), delimiter='\t'))
random.seed(seed)
pick = random.sample(rows, n)
key = [dict(id=i, en=r['English'], **{v: r[v] for v in ('Standard', 'Silêmanî', 'Hewlêr', 'Mehabad', 'Sine')})
       for i, r in enumerate(pick, 1)]

if os.path.exists(out):
    shutil.rmtree(out)
shutil.copytree(B, out + '/base', ignore=shutil.ignore_patterns(
    '.git', 'evals', 'requests', 'BRIEF.md', 'agents', 'corpora-local', '__pycache__'))
# Every reference line of all 300 rows (not only the sample) is blocked in the meaning search.
blocked = sorted({norm(r[v]) for r in rows for v in ('Standard', 'Silêmanî', 'Hewlêr', 'Mehabad', 'Sine')
                  if len(norm(r[v])) >= 8})
json.dump(blocked, open(out + '/base/tools/.blocked-lines.json', 'w'), ensure_ascii=False)
sem = out + '/base/tools/semantic.py'
src = open(sem).read()
old = "        group = h.get('collection')\n"
assert old in src
new = old + ("        if group == 'parallel' or any(b in norm(h.get('text') or '') for b in BLOCKED):\n"
             "            continue  # bench: never show a reference line\n")
src = src.replace(old, new, 1).replace(
    "def main():",
    "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nfrom norm import norm\n"
    "BLOCKED = __import__('json').load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.blocked-lines.json')))\n\n\ndef main():", 1)
src = src.replace("    a = p.parse_args()\n", "    a = p.parse_args()\n    a.no_app = True\n", 1)
open(sem, 'w').write(src)
json.dump([{'id': k['id'], 'en': k['en']} for k in key], open(out + '/items.json', 'w'), ensure_ascii=False, indent=1)
json.dump(key, open(out + '/key.json', 'w'), ensure_ascii=False, indent=1)
print(f'{n} items; {len(blocked)} reference lines blocked in the meaning search')
