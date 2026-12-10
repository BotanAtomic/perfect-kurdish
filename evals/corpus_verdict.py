#!/usr/bin/env python3
"""Turn the corpus counts of adjudicate.py into a verdict per pair.

Usage: corpus_verdict.py <pairs.json> > verdicts.json
For each differing stretch, the more specific count (with one word of context)
is used when either side is attested there, else the bare count. Spoken hits
weigh five times written ones. A stretch is evidence only when the winner has
at least 3 weighted hits and twice the loser's. Stretches touching a loanword
the house replaces are marked "loanword": web frequency does not decide those.
Only word swaps count (see stretch_verdict).
Pair verdict: reviewer / model when all evidence points one way, mixed when it
conflicts, none when nothing is attested.
"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
from lint import BANNED  # noqa: E402

LOANWORDS = set(BANNED) | {'مادە', 'ئۆفیس', 'شوقە', 'عیار', 'ئەلیکترۆنیات', 'سیاسەت', 'مۆبیلیات'}


def weight(c):
    return 0 if not c else 5 * c['spoken'] + c['written']


def stretch_verdict(e):
    if any(w in (e['reviewer'] + ' ' + e['model']) for w in LOANWORDS):
        return 'loanword'
    a, b = e['reviewer'], e['model']
    # Only word swaps are evidence. An added or dropped word, a longer phrase, or
    # the same stem with another ending is grammar or style: frequency says
    # nothing there (the shorter, commoner form always wins).
    if not a or not b or len(a.split()) > 3 or len(b.split()) > 3:
        return None
    if a.startswith(b[:3]) or b.startswith(a[:3]):
        return None
    rc, mc = e['reviewer_ctx_n'], e['model_ctx_n']
    if weight(rc) == 0 and weight(mc) == 0:
        rc, mc = e['reviewer_n'], e['model_n']
    r, m = weight(rc), weight(mc)
    if max(r, m) < 3 or (r < 2 * m and m < 2 * r):
        return None
    return 'reviewer' if r > m else 'model'


def main():
    pairs = json.load(open(sys.argv[1]))
    out = []
    for p in pairs:
        votes = [v for v in (stretch_verdict(e) for e in p['evidence']) if v]
        sides = {v for v in votes if v in ('reviewer', 'model')}
        if 'loanword' in votes and not sides:
            verdict = 'loanword'
        elif len(sides) == 1:
            verdict = sides.pop()
        elif sides:
            verdict = 'mixed'
        else:
            verdict = 'none'
        out.append({'id': p['id'], 'model': p['model'], 'reviewer': p['reviewer'], 'corpus': verdict, 'stretches': votes})
    json.dump(out, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
