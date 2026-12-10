#!/usr/bin/env python3
"""chrF++ of Soranî translations against native references.

Usage: score_translation.py <key.json> <answers.json>...
answers: [{"id", "ckb"}]. key: CORDI rows (five variants) or [{"id", "en", "ref"}]. Prints, per run: chrF++ against the Standard line, and the
best chrF++ against any of the five variants (a fairer score for a natural line that
happens to match a regional wording). Text is normalised first (tools/norm.py), so
spelling variants of the same letter do not count as errors.
"""
import json, os, sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
from norm import norm as _norm

_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')


def norm(s):
    """Scoring only: also map Soranî and Persian digits to Latin, so a digit style never counts as an error."""
    return _norm(s).translate(_DIGITS)  # noqa: E402

VARIANTS = ('Standard', 'Silêmanî', 'Hewlêr', 'Mehabad', 'Sine')


def ngrams(seq, n):
    return Counter(tuple(seq[i:i + n]) for i in range(len(seq) - n + 1))


def chrf_stats(hyp, ref, char_n=6, word_n=2):
    """Per-order (matches, hyp total, ref total) for chrF++ (chars without spaces, words)."""
    out = []
    h, r = hyp.replace(' ', ''), ref.replace(' ', '')
    for n in range(1, char_n + 1):
        a, b = ngrams(h, n), ngrams(r, n)
        out.append((sum((a & b).values()), sum(a.values()), sum(b.values())))
    hw, rw = hyp.split(), ref.split()
    for n in range(1, word_n + 1):
        a, b = ngrams(hw, n), ngrams(rw, n)
        out.append((sum((a & b).values()), sum(a.values()), sum(b.values())))
    return out


def chrf(stats_list, beta=2):
    """Corpus-level chrF++ from summed statistics (as sacrebleu does)."""
    orders = len(stats_list[0])
    tot = [[sum(s[o][k] for s in stats_list) for k in range(3)] for o in range(orders)]
    p = sum(m / h if h else 0 for m, h, _ in tot) / orders
    r = sum(m / rr if rr else 0 for m, _, rr in tot) / orders
    return 0 if p + r == 0 else 100 * (1 + beta ** 2) * p * r / (beta ** 2 * p + r)


def sentence_chrf(hyp, ref):
    return chrf([chrf_stats(hyp, ref)])


def main():
    key = {k['id']: k for k in json.load(open(sys.argv[1]))}
    for path in sys.argv[2:]:
        ans = {a['id']: norm(a.get('ckb') or '') for a in json.load(open(path))}
        std, best = [], []
        for i, k in key.items():
            h = ans.get(i, '')
            std.append(chrf_stats(h, norm(k.get('Standard') or k['ref'])))
            refs = [norm(k[v]) for v in VARIANTS if k.get(v)] or [norm(k['ref'])]
            best.append(chrf_stats(h, max(refs, key=lambda r: sentence_chrf(h, r))))
        exact = sum(ans.get(i, '') == norm(k.get('Standard') or k['ref']) for i, k in key.items())
        print(f"{os.path.relpath(path):48} chrF++ vs Standard {chrf(std):5.1f} | best of 5 variants {chrf(best):5.1f} | exact {exact}/{len(key)}")


if __name__ == '__main__':
    main()
