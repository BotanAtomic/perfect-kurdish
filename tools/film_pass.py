#!/usr/bin/env python3
"""Soranî pass for studio films: writes or corrects the spoken lines of one film.

  python3 -I tools/film_pass.py [--engine claude|codex] [--model <m>] [--effort <e>] [--no-meaning] \
      < batch.json > result.json

Engines (or FILM_PASS_ENGINE): claude (default; Claude Code CLI, model opus) or codex (Codex CLI,
model gpt-6.1-sol, reasoning effort ultra unless --effort is given). Measured on Soranî: Opus.

Input (stdin):
  {"film": "<id>", "premise": "<one or two sentences>",
   "screen": [{"shot", "text"}, ...]?   (on-screen texts the viewer sees: prices, stamps, cards),
   "lines": [{"key", "scene", "who", "tag", "fr", "en"?, "draft"?, "prev"?, "next"?}, ...]}
  fr = what the line must make the viewer understand (the joke too); en = the same in English
  (optional; improves the translation-memory search); draft = the film agent's Soranî, if any.

Output (stdout):
  {"status": "ok", "degraded": bool, "lines": [{"key", "say", "caption", "fr", "changed", "why",
   "tag", "lint"}], "model": ..., "seconds": ..., "usage": ...}
  say = the voice text (line.text): brand «هەموو», amounts in words.
  caption = the on-screen text (line.subtitle): «hemû», Soranî digits; null when equal to say.
  tag is null unless the tone must change.

Exit codes: 0 ok; 3 base missing ({"status": "base_missing"}: keep the draft as is, call no model);
1 any other error ({"status": "error"}).

Retrieval runs here without a model (translation memory + spoken lines by meaning); then one
model call with no tools writes the lines; lint runs on the result, and one repair call
follows only when lint flags a line.
"""
import argparse, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)

SCHEMA = {
    "type": "object",
    "properties": {"lines": {"type": "array", "items": {
        "type": "object",
        "properties": {
            "key": {"type": "string"},
            "say": {"type": "string"},
            "caption": {"type": ["string", "null"]},
            "fr": {"type": "string"},
            "changed": {"type": "boolean"},
            "why": {"type": "string"},
            "tag": {"type": ["string", "null"]},
        },
        "required": ["key", "say", "caption", "fr", "changed", "why", "tag"],
        "additionalProperties": False}}},
    "required": ["lines"], "additionalProperties": False}

TASK = """You are running as the studio's Soranî pass, in DIALOGUE mode, inside one model call with
no tools: the base's retrieval (translation memory and spoken film/podcast lines by meaning) was
already run for each line and is given below. Ignore the agent instructions about running tools.

For each line return:
- say: the voice text ElevenLabs will read. Natural spoken Soranî, short (about 8 words), one beat.
  The brand is said «هەموو» (or «ئەپی هەموو»). Amounts and numbers in words («پێنج سەد دۆلار»).
- caption: the on-screen subtitle when it differs from say, else null. Brand «hemû» in Latin
  letters with no punctuation right after it; amounts in Soranî digits («٥٠٠ دۆلار»). Same words
  in the same order as say otherwise (the subtitle follows the voice's word timings by position).
  «هەموو» meaning "all/every" (not the brand) stays «هەموو» in both.
- fr: the meaning in French of your final line.
- changed: false when you kept the draft word for word (say), true otherwise.
- why: one short English sentence (for a kept line: "ok").
- tag: null unless the new wording needs another voice direction; then the new English tag.

When a draft is given, keep it exactly when it is correct, natural and keeps the meaning and the
beat: every change costs a re-recording. Change it for a real reason only (wrong meaning, a slip
of context with the previous/next line, unnatural or ungrammatical speech, a calque, too long).
When no draft is given, write the line. The final slogan «هەموو! هەموو شتێکی تێدایە!» is fixed:
return it unchanged. Check numbers and continuity across the film, counting what the viewer sees on screen (the
"screen" list: prices, stamps) as well as what is said. Do not change a line for a mismatch that
the on-screen texts already resolve."""


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False, indent=1))
    sys.exit(code)


def agent_prompt():
    text = open(os.path.join(BASE, 'agents', 'sorani.md'), encoding='utf-8').read()
    body = text.split('---', 2)[2] if text.startswith('---') else text
    rules = open(os.path.join(BASE, 'sources', 'owner-rules-2026-11.md'), encoding='utf-8').read()
    notes = open(os.path.join(BASE, 'sources', 'TRANSLATION-NOTES.snapshot.md'), encoding='utf-8').read()
    gloss = notes.split('## Kurdish glossary', 1)[1].split('\n## ', 1)[0] if '## Kurdish glossary' in notes else ''
    patterns = open(os.path.join(BASE, 'grammar', 'reviewer-patterns.md'), encoding='utf-8').read()
    return (body + '\n\n# Owner rules\n' + rules + '\n\n# Reviewer patterns (written for written mode)\n' + patterns + '\n\n# Glossary (validated terms)\n## Kurdish glossary'
            + gloss + '\n\n# This call\n' + TASK)


def retrieve(lines, use_meaning):
    """Per line: translation-memory hits and spoken lines by meaning. Returns (dossier, degraded)."""
    import parallel as pm
    import sqlite3
    degraded = False
    db = sqlite3.connect(f'file:{pm.DB}?mode=ro', uri=True, check_same_thread=False)
    queries = [ln.get('en') or ln.get('fr') or '' for ln in lines]
    idx, vecs = pm.meaning_index(queries, use_meaning)
    if use_meaning and idx is None:
        degraded = True
    tm = [pm.search(db, q, 4, None, frozenset(), idx, v) if q else [] for q, v in zip(queries, vecs)]

    spoken = [[] for _ in lines]
    if use_meaning:
        try:
            import semantic as sm
            sys.path.insert(0, sm.STUDIO)
            import retrieval
            from gemini_client import GeminiClient
            client = GeminiClient()
            if not client.has_key:
                raise RuntimeError('no Gemini key')
            sdb = os.path.join(sm.STUDIO, 'data', 'studio.sqlite')

            def one(q):
                hits, _ = retrieval.search(sdb, q, mode='tiktok', strategy='vector',
                                           embed_query=client.embed_query, limit=30)
                return [' / '.join((h.get('text') or '').split('\n'))[:200]
                        for h in hits if h.get('collection') in sm.SPOKEN][:4]
            with ThreadPoolExecutor(6) as ex:
                spoken = list(ex.map(lambda q: one(q) if q else [], [ln.get('fr') or ln.get('en') or '' for ln in lines]))
        except Exception as e:
            print(f'# spoken search unavailable ({type(e).__name__})', file=sys.stderr)
            degraded = True
    else:
        degraded = True

    parts = []
    for ln, t, s in zip(lines, tm, spoken):
        block = [f"## {ln['key']}"]
        block += [f'  memory [{src}] {en} => {ckb}' for en, ckb, src in t]
        block += [f'  spoken: {x}' for x in s]
        parts.append('\n'.join(block))
    return '\n'.join(parts), degraded


def call_model(system, user, engine, model, effort):
    if engine == 'codex':
        return call_codex(system, user, model, effort)
    cmd = ['claude', '-p', '--model', model, '--output-format', 'json',
           '--json-schema', json.dumps(SCHEMA), '--tools', '', '--restricted',
           '--strict-mcp-config', '--system-prompt', system]
    if effort:
        cmd += ['--effort', effort]
    r = subprocess.run(cmd, input=user, capture_output=True, text=True, cwd=BASE, timeout=900)
    if r.returncode != 0:
        raise RuntimeError(f'claude exited {r.returncode}: {r.stderr.strip()[:300]}')
    env = json.loads(r.stdout)
    data = env.get('structured_output')
    if data is None:
        data = json.loads(env.get('result') or '{}')
    return data, env.get('usage') or {}, env.get('total_cost_usd')


def call_codex(system, user, model, effort):
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        schema, last = os.path.join(tmp, 'schema.json'), os.path.join(tmp, 'last.json')
        json.dump(SCHEMA, open(schema, 'w'))
        cmd = ['codex', 'exec', '-m', model or 'gpt-6.1-sol',
               '-c', f'model_reasoning_effort="{effort or "ultra"}"',
               '--output-schema', schema, '-o', last, '--sandbox', 'read-only',
               '--skip-git-repo-check', '--ephemeral', '-']
        prompt = '# Instructions\n' + system + '\n\n# Task input\n' + user
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=BASE, timeout=1800)
        if r.returncode != 0 or not os.path.exists(last):
            raise RuntimeError(f'codex exited {r.returncode}: {r.stderr.strip()[-300:]}')
        return json.load(open(last, encoding='utf-8')), {}, None


def check(lines, result):
    import lint as lm
    by = {x['key']: x for x in result.get('lines', [])}
    missing = [ln['key'] for ln in lines if ln['key'] not in by]
    flags = {}
    for k, x in by.items():
        msgs = list(lm.lint(x.get('caption') or x.get('say') or ''))
        if x.get('caption'):  # the voice text may say the brand «هەموو»; other checks still apply
            msgs += [m for m in lm.lint(x.get('say') or '') if 'brand' not in m and m not in msgs]
        if msgs:
            flags[k] = msgs
    return by, missing, flags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--engine', choices=('claude', 'codex'), default=os.environ.get('FILM_PASS_ENGINE') or 'claude')
    ap.add_argument('--model')
    ap.add_argument('--effort', default=os.environ.get('FILM_PASS_EFFORT'))
    ap.add_argument('--no-meaning', action='store_true')
    a = ap.parse_args()
    t0 = time.time()
    try:
        batch = json.load(sys.stdin)
        lines = batch['lines']
        assert lines and all('key' in ln for ln in lines), 'lines[] with key required'
    except Exception as e:
        out({'status': 'error', 'reason': f'bad input: {e}'}, 1)

    from norm import corpora_dir
    need = [os.path.join(corpora_dir(), 'parallel.db'), os.path.join(BASE, 'agents', 'sorani.md')]
    gone = [p for p in need if not os.path.exists(p)]
    if gone:
        out({'status': 'base_missing', 'reason': 'not found: ' + ', '.join(gone)}, 3)

    try:
        dossier, degraded = retrieve(lines, not a.no_meaning)
        system = agent_prompt()
        user = ('# Film\n' + json.dumps({'film': batch.get('film'), 'premise': batch.get('premise'),
                                          'screen': batch.get('screen') or []}, ensure_ascii=False)
                + '\n\n# Lines\n' + json.dumps(lines, ensure_ascii=False, indent=1)
                + '\n\n# Retrieval per line (native translations and real spoken lines)\n' + dossier)
        model = a.model or ('opus' if a.engine == 'claude' else 'gpt-6.1-sol')
        result, usage, cost = call_model(system, user, a.engine, model, a.effort)
        by, missing, flags = check(lines, result)
        calls = 1
        if missing or flags:
            fix = ('\n\n# Your previous answer\n' + json.dumps(result, ensure_ascii=False)
                   + '\n\n# Problems\n' + json.dumps({'missing_keys': missing, 'lint_flags': flags}, ensure_ascii=False)
                   + '\n\nReturn the full corrected answer for all lines. Fix each lint flag, or keep the line '
                     'when the flag is a loanword people really say (dialogue mode) and say so in why.')
            result, usage2, cost2 = call_model(system, user + fix, a.engine, model, a.effort)
            calls = 2
            cost = (cost or 0) + (cost2 or 0)
            by, missing, flags = check(lines, result)
        rows = []
        for ln in lines:
            x = by.get(ln['key'])
            if not x:
                rows.append({'key': ln['key'], 'say': ln.get('draft'), 'caption': None, 'fr': ln.get('fr'),
                             'changed': False, 'why': 'missing from the model answer: draft kept',
                             'tag': None, 'lint': []})
                continue
            if x.get('caption') == x.get('say'):
                x['caption'] = None
            x['lint'] = flags.get(ln['key'], [])
            rows.append(x)
        out({'status': 'ok', 'degraded': degraded, 'lines': rows, 'engine': a.engine, 'model': model, 'calls': calls,
             'seconds': round(time.time() - t0, 1), 'cost_usd': cost})
    except Exception as e:
        out({'status': 'error', 'reason': f'{type(e).__name__}: {e}'}, 1)


if __name__ == '__main__':
    main()
