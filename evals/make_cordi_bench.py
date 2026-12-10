#!/usr/bin/env python3
"""Translation bench from CORDI's 300 parallel film lines (native reference translations).

Usage: make_cordi_bench.py <out_dir> <seed> [n=100] [--avoid <key.json of another bench>]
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
args = [x for x in sys.argv[3:] if not x.startswith('--')]
n = int(args[0]) if args and args[0].isdigit() else 100
avoid = {k['en'] for k in json.load(open(sys.argv[sys.argv.index('--avoid') + 1]))} if '--avoid' in sys.argv else set()
rows = list(csv.DictReader(open(corpora_dir() + '/catalogue-2026-12-09/originaux/CORDI-alignements-300.tsv'), delimiter='\t'))
random.seed(seed)
pick = random.sample([r for r in rows if r['English'] not in avoid], n)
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
# A film passage can hold the original line in a slightly different transcription, so
# block by word overlap, not only by exact match: any segment sharing half its words
# with a reference line is hidden, in both search tools.
open(out + '/base/tools/benchblock.py', 'w').write("""import json, os, re
from norm import norm
_REFS = [set(norm(l).split()) for l in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.blocked-lines.json')))]
_REFS = [r for r in _REFS if len(r) >= 3]
def leaks(text):
    for seg in re.split(r' / |\\n|[.!?؟،]', norm(text or '')):
        w = set(seg.split())
        if len(w) < 2:
            continue
        for r in _REFS:
            if len(w & r) >= 0.5 * min(len(w), len(r)) and len(w & r) >= 2:
                return True
    return False
""")
sem = out + '/base/tools/semantic.py'
src = open(sem).read()
old = "        group = h.get('collection')\n"
assert old in src
src = src.replace(old, old + "        if group == 'parallel' or leaks(h.get('text')):\n            continue  # bench: never show a reference line\n", 1)
src = src.replace("def main():", "sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nfrom benchblock import leaks\n\n\ndef main():", 1)
src = src.replace("    a = p.parse_args()\n", "    a = p.parse_args()\n    a.no_app = True\n", 1)
open(sem, 'w').write(src)
cor = out + '/base/tools/corpus.py'
src = open(cor).read()
old = "def search(text, spoken=False, variety=None, source=None, limit=15, exact=False):\n"
assert old in src
src = src.replace(old, "from benchblock import leaks\n\n\n" + old, 1)
old = "    rows = db.execute(sql + ' limit ?', args + [limit]).fetchall()\n"
assert old in src
src = src.replace(old, "    rows = [r for r in db.execute(sql + ' limit ?', args + [limit * 10]).fetchall() if not leaks(r[0])][:limit]\n", 1)
open(cor, 'w').write(src)
json.dump([k[v] for k in key for v in ('en', 'Standard', 'Silêmanî', 'Hewlêr', 'Mehabad', 'Sine')],
          open(out + '/base/tools/.parallel-exclude.json', 'w'), ensure_ascii=False)
json.dump([{'id': k['id'], 'en': k['en']} for k in key], open(out + '/items.json', 'w'), ensure_ascii=False, indent=1)
json.dump(key, open(out + '/key.json', 'w'), ensure_ascii=False, indent=1)
print(f'{n} items; {len(blocked)} reference lines blocked in the meaning search')
