#!/usr/bin/env python3
"""Search the Soranî Studio's index by meaning (Gemini embeddings). Usage:
  semantic.py "<idea, in any language>" [--spoken] [--max 8] [--no-app]

Finds passages that say the same thing even when no word is shared, e.g. a
French or English idea → Soranî film lines. --spoken keeps films, podcasts and
the CORDI parallel lines. --no-app drops hemû's own strings and notes (use it in
blind tests). Needs the studio folder below; it reads the studio's index and
its Gemini embedding client (the key stays inside that client, never printed).
Each hit shows its collection: cinema/speech/parallel = spoken, wiki = written,
hemu = the app's own strings.
"""
import argparse, os, sys

STUDIO = os.path.expanduser(os.environ.get('HEMU_SORANI_STUDIO') or
    '~/Documents/Codex/2026-12-09/trouve-moi-tous-les-documents-qui/outputs/Hemu-Sorani')
SPOKEN = {'cinema', 'speech', 'parallel'}
APP = {'hemu', 'notes'}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('text')
    p.add_argument('--spoken', action='store_true')
    p.add_argument('--max', type=int, default=8)
    p.add_argument('--no-app', action='store_true')
    a = p.parse_args()
    if not os.path.isdir(STUDIO):
        sys.exit(f'studio folder not found: {STUDIO}')
    sys.path.insert(0, STUDIO)
    import retrieval  # noqa: E402
    from gemini_client import GeminiClient  # noqa: E402
    client = GeminiClient()
    if not client.has_key:
        sys.exit('no Gemini key available to the studio client')
    db = os.path.join(STUDIO, 'data', 'studio.sqlite')
    hits, info = retrieval.search(db, a.text, mode='tiktok' if a.spoken else 'translation',
                                  strategy='vector', embed_query=client.embed_query, limit=50)
    shown = 0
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
