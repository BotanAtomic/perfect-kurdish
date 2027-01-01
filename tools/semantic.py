#!/usr/bin/env python3
"""Search the Soranî Studio's index by meaning (Gemini embeddings). Usage:
  semantic.py "<idea, in any language>" [--spoken] [--max 8] [--no-app]
  semantic.py "<idea>" --spoken [--engine codex|claude] [--no-rerank]

--spoken uses the dialogue engine's bilingual examples and actual spoken cues.
The selector only returns positions. It can leave out unhelpful results.
--no-rerank uses only the speech index in dialogue mode.
--no-app excludes app strings in the general Studio search. Speech never uses them.
Exact checked glosses remain searchable without a key.
"""
import argparse, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import studio_dir  # noqa: E402

STUDIO = studio_dir()
APP = {'hemu', 'notes'}


def dialogue_hits(text, count):
    """Match one turn at a time. Never pad a speech query with written passages."""
    import speech_vec as sp
    import parallel_vec as pv
    import engine
    import parallel as pm
    glosses = {}
    try:
        client = pv.client()
        index = sp.Index()
        vec = client.embed_documents([text[:2000]])[0]
        hits = index.near(vec, count, text=text, excl=pm.exclusions())
    except Exception as exc:
        print(f'# Dialogue search limited to exact checked matches ({type(exc).__name__}).', file=sys.stderr)
        hits = sp.literal_hits(text, count, pm.exclusions())
    else:
        glosses = index.glosses
    return [f'- [cue · {title}] {engine.speech_example(city, before, cue, after)}'
            + (f' ({glosses[cue]})' if cue in glosses else '')
            for _, city, title, before, cue, after in hits]


def ranked_dialogue(text, provider):
    """Use the same cross-language retrieval and evidence as the writer."""
    import engine
    # The query may be in any language. Avoid spurious English keyword matches.
    task = {'mode': 'dialogue', 'items': [{'key': 'query', 'fr': text}]}
    trace = []
    selector = engine.DialogueSelector(provider, effort=os.environ.get('SORANI_EFFORT'))
    _, degraded = engine.retrieve(task, trace=trace, selector=selector)
    step = trace[0]
    if 'ranking' not in step:
        return None
    if degraded:
        print('# partial dialogue search, selection or speech unavailable', file=sys.stderr)
    item = step['items'][0]
    pairs = [f"- [{m['source']}] {m['en']} => {m['ckb']}" for m in item['memory']]
    cues = [f"- [cue · {s['title']}] {t}" for s, t in zip(item.get('speech_sources', []), item['speech'])]
    # Alternate the two lists so short displays include both kinds of evidence.
    from itertools import zip_longest
    lists = (cues, pairs) if item.get('use') == 'speech' else (pairs, cues)
    return [line for row in zip_longest(*lists) for line in row if line]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('text')
    p.add_argument('--spoken', action='store_true')
    p.add_argument('--max', type=int, default=8)
    p.add_argument('--no-app', action='store_true')
    p.add_argument('--no-rerank', action='store_true')
    p.add_argument('--engine', choices=('codex', 'claude'), default=os.environ.get('SORANI_ENGINE') or 'codex')
    a = p.parse_args()
    if a.max <= 0:
        return
    if a.spoken:
        lines = None
        if not a.no_rerank and not a.no_app:
            try:
                lines = ranked_dialogue(a.text, a.engine)
            except Exception as exc:
                print(f'# ranked search unavailable ({type(exc).__name__})', file=sys.stderr)
        if lines is None:
            lines = dialogue_hits(a.text, a.max)
        print('\n'.join(lines[:a.max]) or '# no useful dialogue match')
        return
    if not os.path.isdir(STUDIO):
        sys.exit(f'studio folder not found: {STUDIO}')
    sys.path.insert(0, STUDIO)
    import retrieval  # noqa: E402
    from gemini_client import GeminiClient  # noqa: E402
    client = GeminiClient()
    if not client.has_key:
        sys.exit('no Gemini key available to the studio client')
    shown = 0
    db = os.path.join(STUDIO, 'data', 'studio.sqlite')
    hits, info = retrieval.search(db, a.text, mode='translation',
                                  strategy='vector', embed_query=client.embed_query, limit=50)
    for h in hits:
        group = h.get('collection')
        if a.no_app and group in APP:
            continue
        body = ' / '.join((h.get('text') or '').split('\n'))
        print(f"- [{group}{' · ' + h['region'] if h.get('region') else ''}] {body[:300]}")
        shown += 1
        if shown >= a.max:
            break
    if not shown:
        print('# no hit (' + info.get('note', '') + ')')


if __name__ == '__main__':
    main()
