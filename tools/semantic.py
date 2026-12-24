#!/usr/bin/env python3
"""Search the Soranî Studio's index by meaning (Gemini embeddings). Usage:
  semantic.py "<idea, in any language>" [--spoken] [--max 8] [--no-app]
  semantic.py "<idea>" --spoken [--engine codex|claude] [--no-rerank]

--spoken uses the dialogue engine's bilingual examples and actual spoken cues.
The selector only returns positions. It can leave out unhelpful results.
--no-rerank uses vector matches and Studio passages without a language model.
--no-app only searches the Studio index, excluding app strings and notes.
Needs the studio folder below; it reads the studio's index and
its Gemini embedding client (the key stays inside that client, never printed).
Each hit shows its collection: cinema/speech/parallel = spoken, wiki = written,
hemu = the app's own strings.
"""
import argparse, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import studio_dir  # noqa: E402

STUDIO = studio_dir()
SPOKEN = {'cinema', 'speech', 'parallel'}
APP = {'hemu', 'notes'}


def dialogue_hits(client, text, count):
    """Match the same cue vectors as the writer, keeping the matched line visible."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import speech_vec as sp
    import engine
    if not os.path.isfile(sp.DB) or not os.path.isfile(sp.VEC):
        return []
    vec = client.embed_documents([text[:2000]])[0]
    return [f'- [cue · {title}] {engine.speech_example(city, before, cue, after)}'
            for _, city, title, before, cue, after in sp.Index().near(vec, count, text=text)]


def ranked_dialogue(text, provider):
    """Use the same cross-language retrieval and evidence as the writer."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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
    if not os.path.isdir(STUDIO):
        sys.exit(f'studio folder not found: {STUDIO}')
    sys.path.insert(0, STUDIO)
    import retrieval  # noqa: E402
    from gemini_client import GeminiClient  # noqa: E402
    client = GeminiClient()
    if not client.has_key:
        sys.exit('no Gemini key available to the studio client')
    shown = 0
    if a.spoken and not a.no_app and a.max > 0:
        if not a.no_rerank:
            try:
                lines = ranked_dialogue(a.text, a.engine)
            except Exception as exc:
                print(f'# ranked search unavailable ({type(exc).__name__})', file=sys.stderr)
                lines = None
            if lines is not None:
                print('\n'.join(lines[:a.max]) or '# no useful dialogue match')
                return
        try:
            for line in dialogue_hits(client, a.text, min(4, a.max)):
                print(line)
                shown += 1
        except Exception as exc:
            print(f'# cue search unavailable ({type(exc).__name__}); using Studio passages', file=sys.stderr)
        if shown >= a.max:
            return
    db = os.path.join(STUDIO, 'data', 'studio.sqlite')
    hits, info = retrieval.search(db, a.text, mode='tiktok' if a.spoken else 'translation',
                                  strategy='vector', embed_query=client.embed_query, limit=50)
    for h in hits:
        group = h.get('collection')
        if a.no_app and group in APP:
            continue
        if a.spoken and group not in SPOKEN:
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
