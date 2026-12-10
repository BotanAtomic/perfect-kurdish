#!/usr/bin/env python3
"""Everything the base knows about a batch of texts, in one call. Usage:
  dossier.py <items.json>            items: [{"id", "en", "text"?}, ...]
  dossier.py --en "<English>" [--text "<current Soranî>"]

For each item it prints:
  = reviewed app strings with the same English (the decided wording; reuse it),
  ~ reviewed app strings with a close English meaning,
  ! the reviewer's past corrections closest to this text, with the reason,
  lint findings on the current text.
Run it once on the whole batch before judging; then use find.py / corpus.py
only for the doubts it leaves open.
"""
import json, math, os, re, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lint import lint  # noqa: E402

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = [r for r in map(json.loads, open(B + '/data/app-sorani.jsonl')) if r.get('ckb')]
COR = list(map(json.loads, open(B + '/data/corrections.jsonl')))
EN_STOP = set('a an the to of in on for and or your you is are be it this that with at by from as can will not no'.split())


def en_words(s):
    return {w for w in re.findall(r"[a-z']+", (s or '').lower()) if w not in EN_STOP and len(w) > 2}


def ckb_words(s):
    s = re.sub(r'\{\{.*?\}\}', ' ', s or '')
    return {w for w in re.findall(r'[؀-ۿ]+', s) if len(w) > 2}


def idf(docs):
    df = Counter(w for d in docs for w in d)
    return lambda w: math.log((len(docs) + 1) / (df.get(w, 0) + 1))


APP_EN = [en_words(r['en']) for r in APP]
APP_IDF = idf(APP_EN)
COR_W = [ckb_words(c['before']) | ckb_words(c['final']) for c in COR]
COR_EN = [en_words(c['en']) for c in COR]
COR_IDF, COR_EN_IDF = idf(COR_W), idf(COR_EN)


def norm_en(s):
    return ' '.join(re.findall(r"[a-z0-9{}']+", (s or '').lower()))


def report(item):
    en, text = item.get('en', ''), item.get('text', '')
    out = [f"## {item.get('id', '')} | {en}" + (f" | {text}" if text else '')]
    same = [r for r in APP if norm_en(r['en']) == norm_en(en) and r['status'] == 'reviewed']
    for r in same[:3]:
        out.append(f"  = {r['key']}: {r['ckb']}")
    q = en_words(en)
    near = sorted(((sum(APP_IDF(w) for w in q & d), i) for i, d in enumerate(APP_EN)
                   if q & d and APP[i]['status'] == 'reviewed' and APP[i] not in same), reverse=True)
    for _, i in near[:3]:
        r = APP[i]
        out.append(f"  ~ {r['key']}: {r['ckb']}  <- {r['en'][:70]}")
    tw = ckb_words(text)
    scored = []
    for i, c in enumerate(COR):
        s = sum(COR_IDF(w) for w in tw & COR_W[i]) + 0.5 * sum(COR_EN_IDF(w) for w in q & COR_EN[i])
        if s > 0:
            scored.append((s, i))
    for _, i in sorted(scored, reverse=True)[:3]:
        c = COR[i]
        out.append(f"  ! {c['key']} ({c['decision']}): {c['before']} -> {c['final']} | {c['reviewer_reason'][:150]}")
    if text:
        problems = lint(text)
        out.append('  lint: ' + ('; '.join(problems) if problems else 'ok'))
    return '\n'.join(out)


def main():
    a = sys.argv[1:]
    if a and a[0] == '--en':
        item = {'en': a[1]}
        if '--text' in a:
            item['text'] = a[a.index('--text') + 1]
        print(report(item))
        return
    if not a:
        sys.exit(__doc__)
    for item in json.load(open(a[0])):
        print(report(item))


if __name__ == '__main__':
    main()
