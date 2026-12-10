#!/usr/bin/env python3
"""Score a lot built by make_lot.py: per domain, chrF++ of each run against the human reference,
on the items every run answered (so a missing chunk never counts as a zero).

Usage: score_lot.py <lot_dir> [run names, default: opus agent]
Answers are read from <domain>-NN/run-<name>/answers*.json.
"""
import glob, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/tools')
from score_translation import chrf, chrf_stats, sentence_chrf, VARIANTS  # noqa: E402
from norm import norm as _norm

_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')


def norm(s):
    """Scoring only: also map Soranî and Persian digits to Latin, so a digit style never counts as an error."""
    return _norm(s).translate(_DIGITS)  # noqa: E402

lot = sys.argv[1]
runs = sys.argv[2:] or ['opus', 'agent']
for kf in sorted(glob.glob(lot + '/key-*.json')):
    dom = kf.split('key-')[1][:-5]
    key = {k['id']: k for k in json.load(open(kf))}
    ans = {}
    for r in runs:
        ans[r] = {}
        for f in glob.glob(f'{lot}/{dom}-*/run-{r}/answers*.json'):
            for a in json.load(open(f)):
                if a.get('ckb'):
                    ans[r][a['id']] = norm(a['ckb'])
    ids = [i for i in key if all(i in ans[r] for r in runs)]
    line = f'{dom:8} {len(ids):4}/{len(key)} items |'
    if not ids:
        print(line, 'not finished')
        continue
    for r in runs:
        std, best, exact = [], [], 0
        for i in ids:
            k, h = key[i], ans[r][i]
            ref = norm(k.get('Standard') or k['ref'])
            std.append(chrf_stats(h, ref))
            refs = [norm(k[v]) for v in VARIANTS if k.get(v)] or [ref]
            best.append(chrf_stats(h, max(refs, key=lambda x: sentence_chrf(h, x))))
            exact += h == ref
        line += f' {r} {chrf(std):5.1f}' + (f' (best variant {chrf(best):5.1f})' if dom == 'cordi' else '') + f' exact {exact} |'
    print(line)
