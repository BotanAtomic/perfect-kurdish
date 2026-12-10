#!/usr/bin/env python3
"""Corpus evidence for pairs where the reviewer and a model disagree.

Usage: adjudicate.py <key.json> <answers.json>... > pairs.json
For every test item where an answer file's final text differs from the
reviewer's, it diffs the two wordings and counts each differing stretch (with
one word of context on each side, then without) in the corpus index, split
into spoken (films, podcasts) and written (web, Wikipedia, other).
"""
import difflib, json, os, re, sqlite3, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
from norm import norm  # noqa: E402

DB = sqlite3.connect('file:' + os.path.expanduser('~/.hemu-ultra/kurdish-corpora/sorani.db') + '?mode=ro', uri=True)
CACHE = {}


def words(s):
    return re.findall(r'\{\{\w+\}\}|[\w‌]+', norm(s or ''))


def count(phrase):
    toks = [w for w in phrase if not w.startswith('{{')]
    if not toks:
        return None
    key = ' '.join(toks)
    if key not in CACHE:
        q = ' + '.join(f'"{w}"' for w in toks)
        rows = DB.execute("select register like 'spoken%', count(*) from t where t match ? group by 1", (q,)).fetchall()
        d = {bool(k): v for k, v in rows}
        CACHE[key] = {'spoken': d.get(True, 0), 'written': d.get(False, 0)}
    return CACHE[key]


def evidence(a, b):
    wa, wb = words(a), words(b)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=wa, b=wb, autojunk=False).get_opcodes():
        if op == 'equal':
            continue
        sa, sb = wa[i1:i2], wb[j1:j2]
        ca = wa[max(0, i1 - 1):i2 + 1]
        cb = wb[max(0, j1 - 1):j2 + 1]
        out.append({
            'reviewer': ' '.join(sa), 'model': ' '.join(sb),
            'reviewer_ctx': ' '.join(ca), 'model_ctx': ' '.join(cb),
            'reviewer_n': count(sa) if sa else None, 'model_n': count(sb) if sb else None,
            'reviewer_ctx_n': count(ca), 'model_ctx_n': count(cb),
        })
    return out


def main():
    key = {k['id']: k for k in json.load(open(sys.argv[1]))}
    pairs = {}
    for f in sys.argv[2:]:
        run = os.path.basename(os.path.dirname(os.path.abspath(f)))
        for x in json.load(open(f)):
            k = key[x['id']]
            m, r = ' '.join(x['final'].split()), ' '.join(k['mazdak'].split())
            if norm(m).rstrip('.') == norm(r).rstrip('.'):
                continue
            p = pairs.setdefault((x['id'], m), {'id': x['id'], 'en': k['en'], 'input': k['input'],
                                                 'reviewer': r, 'model': m, 'set': k['set'],
                                                 'runs': [], 'model_why': x.get('why', '')})
            p['runs'].append(run)
    out = []
    for p in pairs.values():
        p['evidence'] = evidence(p['reviewer'], p['model'])
        out.append(p)
    out.sort(key=lambda p: p['id'])
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
