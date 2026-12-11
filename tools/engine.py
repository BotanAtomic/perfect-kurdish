#!/usr/bin/env python3
"""The Soranî engine: one entry point for writing and reviewing Soranî with the whole base.

  python3 -I tools/engine.py [--engine claude|codex] [--method agent|fast] [--model m] [--effort e] \
      < task.json > result.json

Methods: agent (default, best measured quality): the LLM works as the `sorani` agent, running the
base's search tools itself (read-only), per batch of up to 50 items. fast: retrieval runs first
without a model, then one call with no tools per 25 items (cheaper, measured worse:
evals/translation-benches-2026-12-10-results.md).

Task (stdin, JSON):
  {"op": "write" | "review",
   "mode": "written" | "dialogue",        written: app, notifications, site, store, captions;
                                          dialogue: film lines, voice-overs, characters speaking
   "context": "<where the text appears, who speaks, the film premise, any instruction>",
   "voice": false,                         dialogue only: also return the voice text (say) apart
                                           from the on-screen text (brand «هەموو», amounts in words)
   "screen": [{"shot", "text"}],           optional: on-screen texts the viewer sees (films)
   "items": [{"key", "en"?, "fr"?, "text"?, "where"?, "who"?, "tag"?, "prev"?, "next"?}]}
  en/fr = the meaning (give at least one; English improves the search); text = current Soranî
  (required for review; for write, an optional draft).

Result (stdout): {"status": "ok", "degraded": bool, "items": [{"key", "ckb", "say", "latin",
  "fr", "changed", "why", "tag", "lint"}], "engine", "model", "calls", "seconds", "cost_usd"}
  ckb = the final text as written or shown on screen; say = the voice text (only with voice=true,
  null when equal to ckb); latin = a Latin reading; changed = false when text was kept word for word.

Exit codes: 0 ok; 3 {"status": "base_missing"} (data not installed: keep your text); 1 error.

Fast method steps: retrieval without a model (translation memory, plus reviewed app strings and the reviewer's
corrections in written mode, plus real spoken lines by meaning in dialogue mode); one call to the
engine with no tools, per batch of up to 25 items (batches run in parallel); lint; one repair call
for a batch only when lint flags something. Library use: run_task(task, engine=..., ...).
"""
import argparse, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)

BATCH = 25
DEFAULT_MODEL = {'claude': 'opus', 'codex': 'gpt-6.1-sol'}

ITEM = {
    "type": "object",
    "properties": {
        "key": {"type": "string"},
        "ckb": {"type": "string"},
        "say": {"type": ["string", "null"]},
        "latin": {"type": "string"},
        "fr": {"type": "string"},
        "changed": {"type": "boolean"},
        "why": {"type": "string"},
        "tag": {"type": ["string", "null"]},
    },
    "required": ["key", "ckb", "say", "latin", "fr", "changed", "why", "tag"],
    "additionalProperties": False}
SCHEMA = {"type": "object", "properties": {"items": {"type": "array", "items": ITEM}},
          "required": ["items"], "additionalProperties": False}

COMMON = """You are running as the Soranî engine inside one model call with no tools: the base's
retrieval was already run for each item and is given in the input. Ignore the agent instructions
about running tools. Mode for this call: {mode}. Operation: {op}.

For each item return:
- ckb: the final Soranî as it is written or shown on screen.
- say: {say_rule}
- latin: a Latin reading of ckb (Kurdish Latin letters, as the owner reads it).
- fr: the meaning of your final text in French.
- changed: false when the given text is kept word for word, true otherwise (always true when no
  text was given).
- why: one short English sentence: the reason for a change, or "ok".
- tag: null unless a voice direction (dialogue) must change; then the new English tag.
"""
WRITE = """Write each item from its meaning. When a draft (text) is given, check it against its
meaning and against the items before and after it, then keep it exactly when it is correct, natural
and the best short wording. Change it for a real reason only: a wrong or unclear meaning, a slip of
context (a word that points to something not said or shown before), a mistake, unnatural or
ungrammatical wording, a calque, a loanword the house replaces (written mode), or too long."""
REVIEW = """Review each item's current text. Keep it exactly when it is correct, natural and the
best short wording. Change it only for a real reason (a mistake, a loanword the house replaces in
written mode, a calque, a needlessly long or stiff phrasing, a house term used differently, a
break of a reviewer rule, a slip of context), and change as little as needed."""
SAY_ON = """the voice text a speech engine (ElevenLabs) will read, when it differs from ckb, else
  null. The voice says the brand «هەموو» (or «ئەپی هەموو») and amounts in words («پێنج سەد
  دۆلار»); ckb shows «hemû» in Latin letters with no punctuation right after it and Soranî
  digits («٥٠٠ دۆلار»). Otherwise the same words in the same order (subtitles follow the voice's
  word timings by position). «هەموو» meaning "all/every" stays «هەموو» in both. Here `changed`
  compares the voice text (say, or ckb when say is null) with the given text: a draft whose words
  are kept is changed:false even when only its subtitle form differs."""
SAY_OFF = "always null."
DIALOGUE = """Dialogue: lines stay short (about 8 words, one beat) unless the context says
otherwise. Check numbers and continuity across the items, counting the on-screen texts ("screen")
as well as what is said; do not change a line for a mismatch the on-screen texts already resolve.
A fixed slogan given in the context stays unchanged."""


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False, indent=1))
    sys.exit(code)


def system_prompt(task):
    read = lambda *p: open(os.path.join(BASE, *p), encoding='utf-8').read()  # noqa: E731
    text = read('agents', 'sorani.md')
    body = text.split('---', 2)[2] if text.startswith('---') else text
    notes = read('sources', 'TRANSLATION-NOTES.snapshot.md')
    gloss = notes.split('## Kurdish glossary', 1)[1].split('\n## ', 1)[0] if '## Kurdish glossary' in notes else ''
    mode, op = task.get('mode', 'written'), task.get('op', 'write')
    this = COMMON.format(mode=mode, op=op, say_rule=SAY_ON if task.get('voice') else SAY_OFF)
    this += '\n' + (REVIEW if op == 'review' else WRITE)
    if mode == 'dialogue':
        this += '\n' + DIALOGUE
    return (body + '\n\n# Owner rules\n' + read('sources', 'owner-rules-2026-11.md')
            + '\n\n# Reviewer patterns (written for written mode)\n' + read('grammar', 'reviewer-patterns.md')
            + '\n\n# Glossary (validated terms)\n## Kurdish glossary' + gloss + '\n\n# This call\n' + this)


def spoken_search(queries):
    """Real spoken lines (films, podcasts) by meaning, per query. Raises when unavailable."""
    import semantic as sm
    sys.path.insert(0, sm.STUDIO)
    import retrieval
    from gemini_client import GeminiClient
    client = GeminiClient()
    if not client.has_key:
        raise RuntimeError('no Gemini key')
    sdb = os.path.join(sm.STUDIO, 'data', 'studio.sqlite')
    try:  # a bench base blocks every reference line (tools/benchblock.py); absent in production
        from benchblock import leaks

        def blocked(h):
            return h.get('collection') == 'parallel' or leaks(h.get('text'))
    except ImportError:
        def blocked(h):
            return False

    def one(q):
        if not q:
            return []
        hits, _ = retrieval.search(sdb, q, mode='tiktok', strategy='vector',
                                   embed_query=client.embed_query, limit=30)
        return [' / '.join((h.get('text') or '').split('\n'))[:200] for h in hits
                if h.get('collection') in sm.SPOKEN and not blocked(h)][:4]
    with ThreadPoolExecutor(6) as ex:
        return list(ex.map(one, queries))


def retrieve(task, use_meaning=True):
    """The dossier text for all items, and whether any search was unavailable."""
    import sqlite3
    import parallel as pm
    items, mode = task['items'], task.get('mode', 'written')
    degraded = not use_meaning
    db = sqlite3.connect(f'file:{pm.DB}?mode=ro', uri=True, check_same_thread=False)
    queries = [it.get('en') or it.get('fr') or '' for it in items]
    idx, vecs = pm.meaning_index(queries, use_meaning)
    degraded |= use_meaning and idx is None
    excl = set()  # a bench base hides its reference sentences (tools/.parallel-exclude.json)
    if os.path.exists(pm.EXCL_FILE):
        for s in json.load(open(pm.EXCL_FILE)):
            excl.update((pm.key(s), pm.norm(s)))
    tm = [pm.search(db, q, 4, None, frozenset(excl), idx, v) if q else [] for q, v in zip(queries, vecs)]
    written = [''] * len(items)
    if mode == 'written':
        import dossier
        written = [dossier.report({'id': it['key'], 'en': it.get('en') or it.get('fr') or '',
                                   'text': it.get('text', '')}).split('\n', 1)[1:] for it in items]
        written = [w[0] if w else '' for w in written]
    spoken = [[] for _ in items]
    if mode == 'dialogue' and use_meaning:
        try:
            spoken = spoken_search([it.get('fr') or it.get('en') or '' for it in items])
        except Exception as e:
            print(f'# spoken search unavailable ({type(e).__name__})', file=sys.stderr)
            degraded = True
    parts = []
    for it, t, w, s in zip(items, tm, written, spoken):
        block = [f"## {it['key']}"]
        if w:
            block.append(w)
        block += [f'  memory [{src}] {en} => {ckb}' for en, ckb, src in t]
        block += [f'  spoken: {x}' for x in s]
        parts.append('\n'.join(block))
    return parts, degraded


AGENT_NOTE = """You are running headless as the Soranî engine, in agent mode. Work as the agent above:
read the rule files once, run the base's search tools yourself from this folder (python3 -I
tools/...; only these commands are allowed), for the whole batch at once where the tool takes a
batch file. The items are also saved as {items} ([{{"id", "en"}}], for parallel.py --batch and
dossier.py). Then answer in the required JSON only."""


def agent_system(task, items_path):
    text = open(os.path.join(BASE, 'agents', 'sorani.md'), encoding='utf-8').read()
    body = text.split('---', 2)[2] if text.startswith('---') else text
    mode, op = task.get('mode', 'written'), task.get('op', 'write')
    this = COMMON.format(mode=mode, op=op, say_rule=SAY_ON if task.get('voice') else SAY_OFF)
    this = this.replace('inside one model call with no tools: the base\'s\nretrieval was already run for each item and is given in the input. Ignore the agent instructions\nabout running tools.', 'in agent mode.')
    this += '\n' + (REVIEW if op == 'review' else WRITE)
    if mode == 'dialogue':
        this += '\n' + DIALOGUE
    return body + '\n\n# This call\n' + AGENT_NOTE.format(items=items_path) + '\n\n' + this


def call_claude_agent(system, user, model, effort, workdir):
    cmd = ['claude', '-p', '--model', model, '--output-format', 'json', '--json-schema', json.dumps(SCHEMA),
           '--tools', 'Read,Bash', '--allowedTools', 'Bash(python3 -I tools/*)', 'Read',
           '--restricted', '--strict-mcp-config', '--add-dir', workdir, '--system-prompt', system]
    if effort:
        cmd += ['--effort', effort]
    r = subprocess.run(cmd, input=user, capture_output=True, text=True, cwd=BASE, timeout=3600)
    if r.returncode != 0:
        raise RuntimeError(f'claude exited {r.returncode}: {r.stderr.strip()[-300:]}')
    env = json.loads(r.stdout)
    data = env.get('structured_output')
    if data is None:
        data = json.loads(env.get('result') or '{}')
    return data, env.get('total_cost_usd')


def call_codex_agent(system, user, model, effort, workdir):
    schema, last = os.path.join(workdir, 'schema.json'), os.path.join(workdir, 'last.json')
    json.dump(SCHEMA, open(schema, 'w'))
    cmd = ['codex', 'exec', '-m', model, '-c', f'model_reasoning_effort="{effort or "ultra"}"',
           '--output-schema', schema, '-o', last, '--sandbox', 'read-only',
           '--skip-git-repo-check', '--ephemeral', '-']
    r = subprocess.run(cmd, input='# Instructions\n' + system + '\n\n# Task input\n' + user,
                       capture_output=True, text=True, cwd=BASE, timeout=3600)
    if r.returncode != 0 or not os.path.exists(last):
        raise RuntimeError(f'codex exited {r.returncode}: {r.stderr.strip()[-300:]}')
    return json.load(open(last, encoding='utf-8')), None


def run_agent_batch(task, header, items, engine, model, effort):
    with tempfile.TemporaryDirectory(prefix='sorani-') as tmp:
        path = os.path.join(tmp, 'items.json')
        json.dump([{'id': it['key'], 'en': it.get('en') or it.get('fr') or '', 'text': it.get('text', '')}
                   for it in items], open(path, 'w'), ensure_ascii=False)
        system = agent_system(task, path)
        user = header + '\n\n# Items\n' + json.dumps(items, ensure_ascii=False, indent=1)
        call = call_codex_agent if engine == 'codex' else call_claude_agent
        result, cost = call(system, user, model, effort, tmp)
    by = {x['key']: x for x in result.get('items', [])}
    flags = lint_flags(task, by)
    missing = [it['key'] for it in items if it['key'] not in by]
    calls = 1
    if missing or flags:  # one repair, in the fast way: the agent's own search was already done
        fix_system = system_prompt(task)
        fix = (header + '\n\n# Items\n' + json.dumps(items, ensure_ascii=False, indent=1)
               + '\n\n# Your previous answer\n' + json.dumps(result, ensure_ascii=False)
               + '\n\n# Problems\n' + json.dumps({'missing_keys': missing, 'lint_flags': flags}, ensure_ascii=False)
               + '\n\nReturn the full corrected answer for all items. Fix each lint flag, or keep the text '
                 'when the flag does not apply here and say so in why.')
        result2, cost2 = (call_codex if engine == 'codex' else call_claude)(fix_system, fix, model, effort)
        by.update({x['key']: x for x in result2.get('items', [])})
        flags, calls, cost = lint_flags(task, by), 2, (cost or 0) + (cost2 or 0) if cost is not None else None
    return by, flags, calls, cost


def call_claude(system, user, model, effort):
    cmd = ['claude', '-p', '--model', model, '--output-format', 'json', '--json-schema', json.dumps(SCHEMA),
           '--tools', '', '--restricted', '--strict-mcp-config', '--system-prompt', system]
    if effort:
        cmd += ['--effort', effort]
    r = subprocess.run(cmd, input=user, capture_output=True, text=True, cwd=BASE, timeout=1200)
    if r.returncode != 0:
        raise RuntimeError(f'claude exited {r.returncode}: {r.stderr.strip()[-300:]}')
    env = json.loads(r.stdout)
    data = env.get('structured_output')
    if data is None:
        data = json.loads(env.get('result') or '{}')
    return data, env.get('total_cost_usd')


def call_codex(system, user, model, effort):
    with tempfile.TemporaryDirectory() as tmp:
        schema, last = os.path.join(tmp, 'schema.json'), os.path.join(tmp, 'last.json')
        json.dump(SCHEMA, open(schema, 'w'))
        cmd = ['codex', 'exec', '-m', model, '-c', f'model_reasoning_effort="{effort or "ultra"}"',
               '--output-schema', schema, '-o', last, '--sandbox', 'read-only',
               '--skip-git-repo-check', '--ephemeral', '-']
        r = subprocess.run(cmd, input='# Instructions\n' + system + '\n\n# Task input\n' + user,
                           capture_output=True, text=True, cwd=BASE, timeout=2400)
        if r.returncode != 0 or not os.path.exists(last):
            raise RuntimeError(f'codex exited {r.returncode}: {r.stderr.strip()[-300:]}')
        return json.load(open(last, encoding='utf-8')), None


def lint_flags(task, by):
    import lint as lm
    flags = {}
    for k, x in by.items():
        msgs = list(lm.lint(x.get('ckb') or ''))
        if x.get('say'):  # the voice text may say the brand «هەموو»; the other checks still apply
            msgs += [m for m in lm.lint(x['say']) if 'brand' not in m and m not in msgs]
        if task.get('mode') == 'dialogue':  # spoken lines may use loanwords people really say
            msgs = [m for m in msgs if not m.startswith('decided word')]
        if msgs:
            flags[k] = msgs
    return flags


def run_batch(task, system, header, items, dossier, engine, model, effort):
    call = call_codex if engine == 'codex' else call_claude
    user = (header + '\n\n# Items\n' + json.dumps(items, ensure_ascii=False, indent=1)
            + '\n\n# Retrieval per item (reviewed strings, corrections, native translations, real speech)\n'
            + '\n'.join(dossier))
    result, cost = call(system, user, model, effort)
    by = {x['key']: x for x in result.get('items', [])}
    missing = [it['key'] for it in items if it['key'] not in by]
    flags = lint_flags(task, by)
    calls = 1
    if missing or flags:
        fix = ('\n\n# Your previous answer\n' + json.dumps(result, ensure_ascii=False)
               + '\n\n# Problems\n' + json.dumps({'missing_keys': missing, 'lint_flags': flags}, ensure_ascii=False)
               + '\n\nReturn the full corrected answer for all items. Fix each lint flag, or keep the text '
                 'when the flag does not apply here and say so in why.')
        result2, cost2 = call(system, user + fix, model, effort)
        calls, cost = 2, (cost or 0) + (cost2 or 0)
        by2 = {x['key']: x for x in result2.get('items', [])}
        by.update(by2)
        flags = lint_flags(task, by)
    return by, flags, calls, cost


def run_task(task, engine='claude', model=None, effort=None, use_meaning=True, method='agent'):
    """Run a task dict; returns the result dict (status ok, base_missing or error)."""
    t0 = time.time()
    items = task.get('items') or []
    if not items or not all('key' in it for it in items):
        return {'status': 'error', 'reason': 'items[] with key required'}
    if task.get('op') == 'review' and not all(it.get('text') for it in items):
        return {'status': 'error', 'reason': 'review needs text on every item'}
    from norm import corpora_dir
    need = [os.path.join(corpora_dir(), 'parallel.db'), os.path.join(BASE, 'agents', 'sorani.md')]
    gone = [p for p in need if not os.path.exists(p)]
    if gone:
        return {'status': 'base_missing', 'reason': 'not found: ' + ', '.join(gone)}
    model = model or DEFAULT_MODEL[engine]
    header = '# Task\n' + json.dumps({k: task.get(k) for k in ('op', 'mode', 'context', 'voice', 'screen')},
                                     ensure_ascii=False)
    size = 50 if method == 'agent' else BATCH
    chunks = [range(i, min(i + size, len(items))) for i in range(0, len(items), size)]
    # for dialogue the whole scene matters: give every batch the full list of lines as context
    if task.get('mode') == 'dialogue' and len(chunks) > 1:
        header += '\n\n# All lines (context only)\n' + json.dumps(
            [{k: it.get(k) for k in ('key', 'who', 'en', 'fr', 'text')} for it in items], ensure_ascii=False)
    if method == 'agent':
        degraded = False
        with ThreadPoolExecutor(4) as ex:
            res = list(ex.map(lambda c: run_agent_batch(task, header, [items[i] for i in c], engine, model, effort),
                              chunks))
    else:
        dossier, degraded = retrieve(task, use_meaning)
        system = system_prompt(task)
        with ThreadPoolExecutor(4) as ex:
            res = list(ex.map(lambda c: run_batch(task, system, header, [items[i] for i in c],
                                                  [dossier[i] for i in c], engine, model, effort), chunks))
    by, flags, calls, cost = {}, {}, 0, 0.0
    for b, f, n, c in res:
        by.update(b), flags.update(f)
        calls += n
        cost = None if c is None or cost is None else cost + c
    rows = []
    for it in items:
        x = by.get(it['key'])
        if not x:
            rows.append({'key': it['key'], 'ckb': it.get('text'), 'say': None, 'latin': '', 'fr': it.get('fr', ''),
                         'changed': False, 'why': 'missing from the model answer: text kept', 'tag': None,
                         'lint': ['missing']})
            continue
        if x.get('say') == x.get('ckb'):
            x['say'] = None
        x['lint'] = flags.get(it['key'], [])
        rows.append(x)
    return {'status': 'ok', 'degraded': degraded, 'items': rows, 'engine': engine, 'method': method, 'model': model,
            'calls': calls, 'seconds': round(time.time() - t0, 1), 'cost_usd': cost}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--engine', choices=('claude', 'codex'), default=os.environ.get('SORANI_ENGINE') or 'claude')
    ap.add_argument('--method', choices=('agent', 'fast'), default=os.environ.get('SORANI_METHOD') or 'agent')
    ap.add_argument('--model')
    ap.add_argument('--effort', default=os.environ.get('SORANI_EFFORT'))
    ap.add_argument('--no-meaning', action='store_true')
    a = ap.parse_args()
    try:
        task = json.load(sys.stdin)
    except Exception as e:
        out({'status': 'error', 'reason': f'bad input: {e}'}, 1)
    try:
        res = run_task(task, a.engine, a.model, a.effort, not a.no_meaning, a.method)
    except Exception as e:
        out({'status': 'error', 'reason': f'{type(e).__name__}: {e}'}, 1)
    out(res, {'ok': 0, 'base_missing': 3}.get(res['status'], 1))


if __name__ == '__main__':
    main()
