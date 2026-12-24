#!/usr/bin/env python3
"""Soranî pass for studio films: writes or corrects the spoken lines of one film.
A stable wrapper over tools/engine.py (op write, mode dialogue, voice text apart from the subtitle).

  python3 -I tools/film_pass.py [--engine claude|codex] [--model <m>] [--effort <e>] [--no-meaning] [--no-rerank] \\
      < batch.json > result.json

Input (stdin):
  {"film": "<id>", "premise": "<one or two sentences>",
   "screen": [{"shot", "text"}, ...]?   (on-screen texts the viewer sees: prices, stamps, cards),
   "lines": [{"key", "scene", "who", "tag", "fr", "en"?, "draft"?, "prev"?, "next"?, ...}, ...]}
  fr/en = what the line must make the viewer understand; draft = the film agent's Soranî.
  Any other field on a line (phone, duration, subtitle…) is passed to the model as context.

Output (stdout):
  {"status": "ok", "degraded": bool, "lines": [{"key", "say", "caption", "fr", "changed", "why",
   "tag", "lint"}], "engine", "model", "calls", "seconds", "cost_usd"}
  say = the voice text (line.text): brand «هەموو», amounts in words.
  caption = the on-screen text (line.subtitle): «hemû», Soranî digits; null when equal to say.
  tag is null unless the tone must change.

Exit codes: 0 ok; 3 base missing ({"status": "base_missing"}: keep the draft, no model called);
1 any other error ({"status": "error"}).
"""
import argparse, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SLOGAN = 'The final slogan «هەموو! هەموو شتێکی تێدایە!» is fixed: return it unchanged.'


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False, indent=1))
    sys.exit(code)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--engine', choices=('claude', 'codex'),
                    default=os.environ.get('FILM_PASS_ENGINE') or os.environ.get('SORANI_ENGINE') or 'claude')
    ap.add_argument('--model')
    ap.add_argument('--effort', default=os.environ.get('FILM_PASS_EFFORT'))
    ap.add_argument('--no-meaning', action='store_true')
    ap.add_argument('--no-rerank', action='store_true')
    a = ap.parse_args()
    try:
        batch = json.load(sys.stdin)
        lines = batch['lines']
        assert lines and all('key' in ln for ln in lines), 'lines[] with key required'
    except Exception as e:
        out({'status': 'error', 'reason': f'bad input: {e}'}, 1)

    items = []
    for ln in lines:
        it = {k: v for k, v in ln.items() if k != 'draft'}
        if ln.get('draft'):
            it['text'] = ln['draft']
        if not it.get('en') and ln.get('fr'):
            it['en'] = ln['fr']  # the studio's "fr" field may hold English: either serves the search
        items.append(it)
    task = {'op': 'write', 'mode': 'dialogue', 'voice': True, 'rerank': not a.no_rerank,
            'screen': batch.get('screen') or [],
            'context': f"Studio ad film {batch.get('film') or ''}. Premise: {batch.get('premise') or ''}\n"
                       f"Each item is a spoken line; text is the film agent's draft (keep it when it is right: "
                       f"every change costs a re-recording). {SLOGAN}",
            'items': items}
    try:
        import engine
        res = engine.run_task(task, a.engine, a.model, a.effort, not a.no_meaning)
    except Exception as e:
        out({'status': 'error', 'reason': f'{type(e).__name__}: {e}'}, 1)
    if res['status'] != 'ok':
        out(res, 3 if res['status'] == 'base_missing' else 1)
    drafts = {ln['key']: ln.get('draft') for ln in lines}
    rows = []  # changed = the voice text differs from the draft (it needs a new recording)
    for x in res['items']:
        say = x.get('say') or x.get('ckb')
        caption = x.get('ckb') if x.get('ckb') != say else None
        rows.append({'key': x['key'], 'say': say, 'caption': caption, 'fr': x.get('fr'),
                     'changed': say != drafts.get(x['key']), 'why': x.get('why'), 'tag': x.get('tag'),
                     'lint': x.get('lint', [])})
    out({'status': 'ok', 'degraded': res['degraded'], 'lines': rows, 'engine': res['engine'],
         'model': res['model'], 'calls': res['calls'], 'seconds': res['seconds'], 'cost_usd': res['cost_usd']})


if __name__ == '__main__':
    main()
