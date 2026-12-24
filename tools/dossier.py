#!/usr/bin/env python3
"""Everything the base knows about a batch of texts, in one call. Usage:
  dossier.py <items.json>            items: [{"id", "en", "text"?}, ...]
  dossier.py --en "<English>" [--text "<current Soranî>"]

For each item it prints:
  = reviewed app strings with the same English (the decided wording; reuse it),
  ~ reviewed app strings with a close English meaning,
  ! the reviewer's past corrections closest to this text, with the reason,
  [usage] at most one optional local written example when no exact precedent exists,
  lint findings on the current text.
Run it once on the whole batch before judging; then use find.py / corpus.py
only for the doubts it leaves open.
"""
import json, math, os, re, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lint import lint  # noqa: E402
import written_examples  # noqa: E402

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = [r for r in map(json.loads, open(B + '/data/app-sorani.jsonl')) if r.get('ckb')]
COR = list(map(json.loads, open(B + '/data/corrections.jsonl')))
if os.environ.get('SORANI_APP_EXCLUDE'):  # a bench hides its strings: JSON list of English texts and Soranî texts
    _hide = set(json.load(open(os.environ['SORANI_APP_EXCLUDE'])))
    APP = [r for r in APP if r['en'] not in _hide and r['ckb'] not in _hide]
    COR = [c for c in COR if c['en'] not in _hide and c['final'] not in _hide]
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


def app_vectors():
    """English text -> meaning vector for every reviewed app string (cached in corpora-local/app-vec.json;
    new strings are embedded on first use). None when the embedding service is unavailable."""
    from norm import corpora_dir
    import parallel_vec as pv
    cache = os.path.join(corpora_dir(), 'app-vec.json')
    vec = json.load(open(cache)) if os.path.exists(cache) else {}
    todo = list(dict.fromkeys(r['en'] for r in APP if r['status'] == 'reviewed' and r['en'] not in vec))
    if todo:
        c = pv.client()
        for i in range(0, len(todo), 100):
            vec.update(zip(todo[i:i + 100], pv.embed(c, todo[i:i + 100])))
        json.dump(vec, open(cache, 'w'))
    return vec


_VEC = []


def near_by_meaning(qvec, k=8, skip=()):
    """The k reviewed app strings closest in meaning to a query vector (works for a French query too)."""
    if not _VEC:
        _VEC.append(app_vectors())
    vec = _VEC[0]
    scored = sorted(((sum(a * b for a, b in zip(qvec, vec[r['en']])), i) for i, r in enumerate(APP)
                     if r['status'] == 'reviewed' and r['en'] in vec and r not in skip), reverse=True)
    return [APP[i] for _, i in scored[:k]]


def report(item, qvec=None, corrections=True):
    """qvec: the meaning vector of the English (or French) text; with it the close strings (~) are found by
    meaning (8 of them) instead of by shared words (3). Measured on held-out app strings, 2026-12-12."""
    en, text = item.get('en', ''), item.get('text', '')
    out = [f"## {item.get('id', '')} | {en}" + (f" | {text}" if text else '')]
    same = [r for r in APP if norm_en(r['en']) == norm_en(en) and r['status'] == 'reviewed']
    for r in same[:3]:
        out.append(f"  = {r['key']}: {r['ckb']}")
    q = en_words(en)
    close = None
    if qvec is not None:
        try:
            close = [(r, 110) for r in near_by_meaning(qvec, 8, same)]
        except Exception as e:
            print(f'# app strings by meaning unavailable ({type(e).__name__}); shared words used', file=sys.stderr)
    if close is None:
        near = sorted(((sum(APP_IDF(w) for w in q & d), i) for i, d in enumerate(APP_EN)
                       if q & d and APP[i]['status'] == 'reviewed' and APP[i] not in same), reverse=True)
        close = [(APP[i], 70) for _, i in near[:3]]
    for r, width in close:
        out.append(f"  ~ {r['key']}: {r['ckb']}  <- {r['en'][:width]}")
    if not same and en and not any(r['ckb'] == text and r['status'] == 'reviewed' for r in APP):
        example = written_examples.near(en)
        if example and not lint(example['ckb']):
            out.append(f"  [usage] {example['usage']} (secondary example only) "
                       f"{example['en']} => {example['ckb']}")
    if not corrections:
        return '\n'.join(out)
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
