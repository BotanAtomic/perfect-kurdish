#!/usr/bin/env python3
"""Freeze a hidden test set and build a copy of the base without it.

Usage: make_heldout.py <out_dir>
(Corpora are independent text, not the reviewer's decisions: they are not scrubbed.)
Writes <out_dir>/base/      the base with every test row removed (what the agent may read)
       <out_dir>/items.json the test texts to review (id, en, text)
       <out_dir>/key.json   the answers (never shown to the agent)

Test = 60 corrections the reviewer made (target = final text) + 40 strings he
kept as they were, none of them in the earlier 50-text test. Fixed seed, so the
same set comes back every time.
"""
import json, os, random, re, shutil, sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.abspath(sys.argv[1])
random.seed(20261210)

corr = [json.loads(l) for l in open(B + '/data/corrections.jsonl')]
app = [json.loads(l) for l in open(B + '/data/app-sorani.jsonl')]
# keys already used by an earlier test (never reuse them in a new hidden lot)
earlier = {k for keys in json.load(open(B + '/evals/used-keys.json')).values() for k in keys}

changed = [c for c in corr if c['decision'] in ('kept', 'adjusted') and c['before'] != c['final'] and c['key'] not in earlier]
kept = [r for r in app if r['status'] == 'reviewed' and r['review']['verdict'] == 'kept as is'
        and r['key'] not in earlier and not r['key'].startswith('taxonomy') and len(r['ckb']) > 3]
test_changed = random.sample(changed, 60)
test_kept = random.sample(kept, 40)
test_keys = {c['key'] for c in test_changed} | {r['key'] for r in test_kept}

rows = [{'set': 'mazdak_changed', 'key': c['key'], 'en': c['en'], 'input': c['before'], 'mazdak': c['final']} for c in test_changed]
rows += [{'set': 'mazdak_kept', 'key': r['key'], 'en': r['en'], 'input': r['ckb'], 'mazdak': r['ckb']} for r in test_kept]
random.shuffle(rows)
for i, r in enumerate(rows, 1):
    r['id'] = i

# Words a test correction removed and added: a rule line holding both teaches the answer.
def words(s):
    return set(re.findall(r'[؀-ۿ]{3,}', s or ''))
pairs = [(words(c['before']) - words(c['final']), words(c['final']) - words(c['before'])) for c in test_changed]
dev_pairs = [(words(c['before']) - words(c['final']), words(c['final']) - words(c['before']))
             for c in corr if c['key'] not in test_keys]

def leaks(line):
    w = words(line)
    return any(rem & w and add & w for rem, add in pairs)

def taught_by_dev(line):
    w = words(line)
    return any(rem & w and add & w for rem, add in dev_pairs)

if os.path.exists(out):
    shutil.rmtree(out)
shutil.copytree(B, out + '/base', ignore=shutil.ignore_patterns('.git', 'evals', 'requests', 'BRIEF.md'))
base = out + '/base'
with open(base + '/data/app-sorani.jsonl', 'w') as f:
    for r in app:
        if r['key'] not in test_keys:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
with open(base + '/data/corrections.jsonl', 'w') as f:
    for c in corr:
        if c['key'] not in test_keys:
            f.write(json.dumps(c, ensure_ascii=False) + '\n')

scrubbed = []
for root, _, files in os.walk(base):
    for name in files:
        if not name.endswith(('.md', '.py', '.txt')) or '/corpora' in root:
            continue
        path = os.path.join(root, name)
        lines = open(path, encoding='utf-8').read().split('\n')
        keep = []
        for line in lines:
            if name == 'lint.py' and line.startswith('BANNED='):
                banned = eval(line[len('BANNED='):])
                owner = {'ئیعلان'}  # owner's own rule (AGENTS.md), not learnt from the reviewer
                kept_b = {b: g for b, g in banned.items()
                          if b in owner or not leaks(f'{b} {g}') or taught_by_dev(f'{b} {g}')}
                for b in banned:
                    if b not in kept_b:
                        scrubbed.append(f'lint BANNED {b}')
                keep.append('BANNED=' + repr(kept_b))
            elif leaks(line) and not taught_by_dev(line):
                scrubbed.append(f'{os.path.relpath(path, base)}: {line[:80]}')
            else:
                keep.append(line)
        open(path, 'w', encoding='utf-8').write('\n'.join(keep))

json.dump([{'id': r['id'], 'en': r['en'], 'text': r['input']} for r in rows], open(out + '/items.json', 'w'), ensure_ascii=False, indent=1)
json.dump(rows, open(out + '/key.json', 'w'), ensure_ascii=False, indent=1)
print(f'test: {len(test_changed)} changed + {len(test_kept)} kept; scrubbed {len(scrubbed)} lines')
for s in scrubbed:
    print('  -', s)
