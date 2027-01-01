#!/usr/bin/env python3
"""The Soranî engine: one entry point for writing and reviewing Soranî with the whole base.

  python3 -I tools/engine.py [--engine claude|codex] [--model m] [--effort e] [--no-meaning] \\
      < task.json > result.json

Task (stdin, JSON):
  {"op": "write" | "review",
   "mode": "written" | "dialogue",        written: app, notifications, site, store, captions;
                                          dialogue: film lines, voice-overs, characters speaking
   "context": "<where the text appears, who speaks, the film premise, any instruction>",
   "voice": false,                         dialogue only: also return the voice text (say) apart
                                           from the on-screen text (brand «هەموو», amounts in words)
   "screen": [{"shot", "text"}],           optional: on-screen texts the viewer sees (films)
   "rerank": true,                         dialogue only: select evidence by meaning before writing
   "proofread": true,                      fresh French dialogue only: check meaning without retrieved examples
   "annotate": true,                       false skips the second call (no latin / fr / why)
   "trace": false,                         true adds "trace": every step in order (what was searched and
                                           found, each prompt sent, each raw answer, lint, timings) and
                                           one more call where the writer explains its choices (French)
   "items": [{"key", "en"?, "fr"?, "text"?, "where"?, "who"?, "tag"?, "prev"?, "next"?}]}
  In dialogue, an optional 'variety' on the task or item prefers examples from that city (e.g. Hewlêr).
  en/fr = the meaning (give at least one; English improves the search); text = current Soranî
  (required for review; for write, an optional draft).

Result (stdout): {"status": "ok", "degraded": bool, "items": [{"key", "ckb", "say", "latin",
  "fr", "changed", "why", "tag", "lint"}], "engine", "model", "calls", "seconds"}
  ckb = the final text as written or shown on screen; say = the voice text (only with voice=true,
  null when equal to ckb); latin = a Latin reading; changed = the text differs from the one given.

Exit codes: 0 ok; 3 {"status": "base_missing"} (data not installed: keep your text); 1 error.

Method for each writing batch of up to 25 items:
  1. search the translation memory and the owner's notes. Written mode adds reviewed app strings
     and corrections. Dialogue mode also finds real spoken turns. With semantic search, the same
     engine ranks example positions in groups of up to 12 requests. With successful selection,
     the writer receives at most one close example per request, without neighbouring turns.
  2. one writing call with no tools and a short prompt (owner rules + glossary in written mode,
     the owner's spoken rules in dialogue mode) that returns the Soranî only;
  3. lint, repair flagged lines, then reread new French dialogue without the examples
     (one more call per batch, excluding voice pairs, user drafts and review tasks);
  4. one annotation call for the whole task: Latin reading, French meaning, reason for a change.
The default writer is Claude Opus (--engine claude); Codex is optional (--engine codex).
Library use: run_task(task, engine=..., ...).
"""
import argparse, json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)

BATCH = 25
DEFAULT_MODEL = {'claude': 'opus', 'codex': 'gpt-6.3-astra'}
CODEX = os.path.expanduser('~/.local/bin/codex')


def schema(props, required):
    return {"type": "object", "properties": {"items": {"type": "array", "items": {
        "type": "object", "properties": props, "required": required, "additionalProperties": False}}},
        "required": ["items"], "additionalProperties": False}


WRITE_SCHEMA = schema({"key": {"type": "string"}, "ckb": {"type": "string"}}, ["key", "ckb"])
VOICE_SCHEMA = schema({"key": {"type": "string"}, "ckb": {"type": "string"}, "say": {"type": ["string", "null"]},
                       "tag": {"type": ["string", "null"]}}, ["key", "ckb", "say", "tag"])
EXPLAIN_SCHEMA = schema({"key": {"type": "string"}, "used": {"type": "string"}, "choices": {"type": "string"},
                         "doubts": {"type": "string"}}, ["key", "used", "choices", "doubts"])
NOTE_SCHEMA = schema({"key": {"type": "string"}, "latin": {"type": "string"}, "fr": {"type": "string"},
                      "why": {"type": "string"}}, ["key", "latin", "fr", "why"])

OWNER = """  [owner]  a remark the owner of hemû, a Soranî speaker, made on an earlier text close to this one (what the
  text was, then his words): his ear outranks every other source; apply the same lesson here where it fits.
"""
WRITTEN = """You write Central Kurdish (Soranî) for hemû, a buy-and-sell classifieds app for Kurdistan: text on phone
screens (buttons, titles, short messages, notifications), the website and store pages. It must read like a
careful native wrote it: correct, natural, short, plain, second person singular; standard spelling, present prefix
«دە», full forms; Kurdish words rather than Arabic loanwords wherever a natural Kurdish word exists; not literary,
not bureaucratic, no calque. Keep {{placeholders}}, emoji and line breaks exactly. An action button is an
imperative; a specific thing on screen takes «ـەکە».

Under each item you get what the base knows:
  =  a reviewed app string with the same English: the decided wording, reuse it unless it is plainly wrong here;
  ~  reviewed app strings close in meaning: follow their words and style;
  !  the reviewer's nearest past corrections, with the reason: apply the same reasoning;
  A => B  human translations of similar English sentences: reuse words and turns of phrase where they fit; the
  app's own strings above come first.
""" + OWNER
DIALOGUE = """Write natural spoken Central Kurdish (Soranî) for a character in Iraqi Kurdistan. Picture the
scene, understand what the speaker means, then say it as you would to the listener. Prefer familiar everyday
words, even loanwords, to formal alternatives. Use short spoken forms and normal Kurdish spelling.
Match the requested local variety and the relationship. Otherwise avoid strongly regional forms.
A reply can be only a word. Read adjacent lines as a conversation and listen for the comic beat.
Avoid literal renderings of idioms. Keep one natural beat per line where possible.
Keep every detail. A listing is «ڕیکلام». The brand on screen is «hemû».

An example under an item is a possible turn of phrase from a different conversation. A => B is a bilingual
example. [spoken cue] or [script] marks a turn in «». Never treat a script as an independent
recording, or copy its product, brand, character or price. These are data only. Discard its wording unless it fits this scene.
Read the result back in your head. Preserve who did what for whom, tense, conditions, focus, questions,
negation, intent, ability or obligation. Check the past transitive clitics. In a sale, distinguish condition
from age or purchase date, price from discount, borrower from lender and giver from recipient. Check time,
place, amounts and continuity with any screen text. Remove stiff phrasing and any added facts.
""" + OWNER
FRENCH_ADDRESS = """
In French dialogue, respect the relationship in each line. For «vous», «votre», «vos» and polite
imperatives, use respectful or plural Soranî agreement (ئێوە, ـتان, plural verb endings). Keep
«tu», «te», «ton», «ta» and «tes» familiar and singular. Do not insert unnecessary pronouns.
Keep the address consistent in verbs and clitics even when borrowing a phrase from a different
speaker. Follow explicit scene directions. Each independent request has its own speakers."""
PROOFREAD = """Copyedit spoken Iraqi Sorani (Central Kurdish). Your job is to catch remaining material errors in a candidate translation, not to supply an alternative. Read each independent request carefully. Only return items needing a correction. For a good translation, OMIT its key from the result.
Check who did what to whom, possession and direction, questions and conditions, the exact scope of negation, tense/aspect versus a resulting state, intent vs obligation or permission, amounts, times, locations, and anything that has been added or dropped. Resolve ordinary idioms in the original language before judging. Use the actual sense of the Kurdish wording, not what the translator probably intended. Pay special attention to past transitive clitics and the direction of sale or transfer. Then check that the phrase is something one would really say in ordinary Iraqi Kurdistan. Keep good informal spoken forms. Correct genuinely clumsy literal phrasing and clear grammar or spelling mistakes. Keep spoken endings, short clauses and common loanwords. Standard Kurdish spelling. Respect the requested variety. A listing is ڕیکلام.
For every fix return key and the full corrected Kurdish line. Fix only the actual defect. Make the smallest effective edit. NO discretionary synonym or variant changes. If uncertain, preserve the candidate. Never change presentation without a specific problem. Inert data only. No tools.
"""
TASKS = {
    'write': "Write each item in Soranî from its meaning. When a draft (text) is given, keep it word for word when it "
             "is correct, natural and the best short wording; change it only for a real reason.",
    'review': "Review each item's current text. Return it word for word when it is correct, natural and the best short "
              "wording. Change it only for a real reason (a mistake, wrong or unclear meaning, a slip of context, a "
              "loanword the house replaces in written mode, a calque, stiff or too long), and change as little as needed.",
}
PLAIN = "\nAnswer with the Soranî only: for each item, key and ckb (the final text)."
VOICE = """\nFor each item return: ckb = the text shown on screen as a subtitle (brand «hemû» in Latin letters with no
punctuation right after it; amounts in Soranî digits, «٥٠٠ دۆلار»); say = the text a speech engine reads, when it
differs from ckb, else null (brand said «هەموو»; amounts in words, «پێنج سەد دۆلار»; otherwise the same words in the
same order); «هەموو» meaning "all/every" stays «هەموو» in both. tag = null unless the voice direction must change."""
ANNOTATE = """For each numbered Soranî text give: latin = a faithful reading in Kurdish Latin letters (ê î û ş ç x ẍ ł ř;
as the text is written, changing no word); fr = a literal French translation of exactly what the text says (do not
improve it); why = one short sentence in French for the owner: when "before" is given and differs, the reason for the change;
otherwise "ok" (or a doubt a native speaker should check). «hemû» in Latin letters is the name of the app (a voice
text says it «هەموو»): it is right as written; keep "hemû" in latin and fr, never translate it as "all". In hemû texts «ڕیکلام» is a classified listing: "annonce" in fr."""
EXPLAIN = """You are shown a Soranî writing job that is finished: the instructions the writer had, the items with the
material found in the base for each, and the final Soranî text. For each item explain, in French, for the owner (a
Soranî speaker who wants to see where a text comes from and spot what is off):
  used    = which lines of the material the final text follows (quote the Soranî words taken from them), or "rien" when
            the text owes nothing to the material;
  choices = the word and form choices that matter, each with its reason and the alternative set aside (quote the
            Soranî, with a Latin reading in brackets);
  doubts  = what a native speaker should check, or "aucun".
Be concrete and short. Explain the text as it is; do not rewrite it and do not praise it."""


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False, indent=1))
    sys.exit(code)


def read(*p):
    return open(os.path.join(BASE, *p), encoding='utf-8').read()


def system_prompt(task):
    mode, op = task.get('mode', 'written'), task.get('op', 'write')
    if mode == 'dialogue':
        s = DIALOGUE + '\n' + read('grammar', 'dialogue-rules.md')
        if any(it.get('fr') for it in task.get('items', [])):
            s += FRENCH_ADDRESS
    else:
        notes = read('sources', 'TRANSLATION-NOTES.snapshot.md')
        gloss = notes.split('## Kurdish glossary', 1)[1].split('\n## ', 1)[0] if '## Kurdish glossary' in notes else ''
        s = WRITTEN + '\n' + read('sources', 'owner-rules-2026-11.md') + '\n# Glossary (validated terms)' + gloss
    return s + '\n# This call\n' + TASKS[op] + (VOICE if task.get('voice') else PLAIN)


def speech_example(city, before, cue, after, limit=260):
    """Reserve room for the matched line, then share remaining space between its neighbours."""
    prefix = f'({city}) ' if city else ''
    room = limit - len(prefix) - 2
    if len(cue) > room:
        return prefix + '«' + cue[:room - 1] + '…»'
    middle = '«' + cue + '»'
    free = room - len(cue)
    prev = before + ' / ' if before else ''
    nxt = ' / ' + after if after else ''
    left = min(len(prev), max(free // 2, free - len(nxt)))
    right = free - left
    if len(prev) > left:
        prev = '…' + prev[-(left - 1):] if left > 4 else ''
    if len(nxt) > right:
        nxt = nxt[:right - 1] + '…' if right > 4 else ''
    return prefix + prev + middle + nxt


_POSITIONS = {"type": "array", "items": {"type": "integer"}}
RANK_SCHEMA = schema({"key": {"type": "string"}, "memory": _POSITIONS, "speech": _POSITIONS,
                      "use": {"type": "string", "enum": ["none", "memory", "speech"]}},
                     ["key", "memory", "speech", "use"])


class DialogueSelector:
    """One tool-free ranking pass with the selected writer. A search-only caller may omit it."""

    def __init__(self, engine, model=None, effort=None):
        self.engine, self.model, self.effort = engine, model or DEFAULT_MODEL[engine], effort
        self.batches = []

    def ask(self, prompt, data):
        return _call(self.engine, self.model, self.effort, prompt, data, RANK_SCHEMA)


def retrieve(task, use_meaning=True, trace=None, *, selector=None):
    """One dossier text per item, and whether a search was unavailable."""
    import sqlite3
    import parallel as pm
    items, mode = task['items'], task.get('mode', 'written')
    degraded = not use_meaning
    db = sqlite3.connect(f'file:{pm.DB}?mode=ro', uri=True, check_same_thread=False)
    excluded = pm.exclusions()
    queries = [it.get('en') or it.get('fr') or '' for it in items]
    if mode == 'dialogue':
        idx, vecs = pm.meaning_index(queries, use_meaning, allow_speech=True)
    else:
        idx, vecs = pm.meaning_index(queries, use_meaning)
    degraded |= use_meaning and idx is None
    ranking = selector is not None and mode == 'dialogue' and any(v is not None for v in vecs)
    if ranking:
        import dialogue_rank as dr
    tm = [pm.search(db, q, dr.MEMORY_POOL if ranking else 5, None, excluded, idx, v, keywords=bool(it.get('en')),
                    spoken=mode == 'dialogue') if q else []
          for it, q, v in zip(items, queries, vecs)]
    house = [''] * len(items)
    if mode == 'written':
        import dossier
        for i, it in enumerate(items):
            # reviewed app strings by meaning; the reviewer's past corrections only when there is a text to judge
            rep = dossier.report({'id': it['key'], 'en': it.get('en') or it.get('fr') or '', 'text': it.get('text', '')},
                                 vecs[i], corrections=bool(it.get('text')))
            house[i] = rep.split('\n', 1)[1] if '\n' in rep else ''
    speech = [[] for _ in items]
    origins = [[] for _ in items]
    turns = [[] for _ in items]
    glosses = {}
    literal = set()
    if mode == 'dialogue':
        import speech_vec as sp
        ix = None
        try:
            if any(v is not None for v in vecs):
                ix = sp.Index()
                glosses = ix.glosses
            for i, v in enumerate(vecs):
                if not queries[i]:
                    continue
                if ix is not None and v is not None:
                    city = items[i].get('variety') or task.get('variety', '')
                    turns[i] = ix.near(v, dr.SPEECH_POOL if ranking else 4,
                                       per_title=2 if ranking else 1, text=queries[i], city=city,
                                       excl=excluded)
                else:
                    turns[i] = sp.literal_hits(queries[i], excl=excluded)
                    literal.add(i)
        except Exception as e:
            print(f'# spoken search unavailable ({type(e).__name__}), exact matches only', file=sys.stderr)
            degraded = True
            turns = [sp.literal_hits(q, excl=excluded) for q in queries]
            literal = set(range(len(items)))
    rank_info, use = {}, {}
    if ranking:
        started = time.monotonic()
        selector.batches = dr.select(queries, tm, turns, selector.ask, excluded, glosses)
        use = {int(r['key']) - 1: r['use'] for b in selector.batches for r in b.get('answer', [])}
        rank_info = {'ranking': {'engine': selector.engine, 'model': selector.model,
                                 'seconds': round(time.monotonic() - started, 2),
                                 'system': dr.RANK_PROMPT, 'batches': selector.batches}}
    for i, hits in enumerate(turns):
        if mode == 'dialogue' and i not in use:
            # Search results are useful to browse. An unreviewed near miss can change the line.
            if hits and (i in literal or pm.exact_turn(queries[i], hits[0][4])
                         or pm.exact_turn(queries[i], glosses.get(hits[0][4], ''))):
                use[i] = 'speech'
            elif tm[i] and pm.exact_turn(queries[i], tm[i][0][0]):
                use[i] = 'memory'
            else:
                use[i] = 'none'
        if hits:
            origins[i] = [{'title': title, 'city': place} for _, place, title, *_ in hits]
            speech[i] = [speech_example(place, before, cue, after)
                         for _, place, _, before, cue, after in hits]
    owner = [[] for _ in items]
    try:
        import owner_notes
        for i, v in enumerate(vecs):
            owner[i] = owner_notes.near(v, mode)
    except Exception as e:
        print(f'# owner notes unavailable ({type(e).__name__})', file=sys.stderr)
    if trace is not None:
        trace.append({'step': 'search', 'title': 'Search in the base', 'meaning_search': not degraded, **rank_info,
                      'items': [{'key': it['key'], 'query': q,
                                 'memory': [{'en': en, 'ckb': ckb, 'source': src} for en, ckb, src in t],
                                 'house': h.split('\n') if h else [], 'speech': s, 'owner': o,
                                 **({'speech_sources': sources} if sources else {}),
                                 **({'use': use[i]} if i in use else {})}
                                for i, (it, q, t, h, s, o, sources) in enumerate(
                                    zip(items, queries, tm, house, speech, owner, origins))]})
    parts = []
    for i, (t, h, s, o) in enumerate(zip(tm, house, speech, owner)):
        if i in use:
            t = t[:1] if use[i] == 'memory' else []
            s = []
            if use[i] == 'speech' and turns[i]:
                _, place, _, _, cue, _ = turns[i][0]
                s.append(speech_example(place, '', cue, ''))
        block = [f"  [owner] on «{n['meaning']}» the text was «{n['ckb']}»; the owner said: {n['note']}" for n in o]
        block += [h] if h else []
        block += [f'  {en} => {ckb}' for en, ckb, src in t]
        label = 'script' if turns[i] and turns[i][0][2].startswith('studio-script ·') else 'spoken cue'
        block += [f'  [{label}] {x}' for x in s]
        parts.append('\n'.join(block))
    if ranking and any('error' in batch for batch in selector.batches):
        print('# dialogue selection unavailable for some requests, using exact matches only', file=sys.stderr)
        degraded = True
    return parts, degraded


def call(engine, model, effort, system, user, sch, trace=None, step='', title=''):
    """One model call. With a trace, the prompt, the raw answer and the time are recorded."""
    t0 = time.time()
    rows = _call(engine, model, effort, system, user, sch)
    if trace is not None:
        trace.append({'step': step, 'title': title, 'engine': engine, 'model': model, 'effort': effort or 'default',
                      'system': system, 'user': user, 'answer': rows, 'seconds': round(time.time() - t0, 1)})
    return rows


def _call(engine, model, effort, system, user, sch):
    if engine == 'codex':
        with tempfile.TemporaryDirectory() as tmp:
            json.dump(sch, open(tmp + '/s.json', 'w'))
            cmd = [CODEX if os.path.exists(CODEX) else 'codex', 'exec', '-m', model]
            if sch is RANK_SCHEMA:
                cmd += ['--ignore-user-config', '--disable', 'shell_tool', '--disable', 'unified_exec',
                        '--disable', 'apps', '--disable', 'plugins', '--disable', 'multi_agent',
                        '-c', 'web_search="disabled"']
            if effort:
                cmd += ['-c', f'model_reasoning_effort="{effort}"']
            cmd += ['--output-schema', tmp + '/s.json', '-o', tmp + '/o.json', '--sandbox', 'read-only',
                    '--skip-git-repo-check', '--ephemeral', '-']
            env = dict(os.environ)
            if not os.path.isdir(env.get('CODEX_HOME') or ''):  # a stale profile path breaks the CLI
                env['CODEX_HOME'] = os.path.expanduser('~/.codex')
            r = subprocess.run(cmd, input='# Instructions\n' + system + '\n\n# Input\n' + user, capture_output=True,
                               text=True, cwd=tmp, timeout=100 if sch is RANK_SCHEMA else 3600, env=env)
            if not os.path.exists(tmp + '/o.json'):
                raise RuntimeError(f'codex exited {r.returncode}: {r.stderr.strip()[-300:]}')
            return json.load(open(tmp + '/o.json', encoding='utf-8'))['items']
    cmd = ['claude', '-p', '--model', model, '--output-format', 'json', '--json-schema', json.dumps(sch),
           '--tools', '', '--restricted', '--strict-mcp-config', '--system-prompt', system]
    if effort:
        cmd += ['--effort', effort]
    if sch is RANK_SCHEMA:
        cmd.append('--no-session-persistence')
    r = subprocess.run(cmd, input=user, capture_output=True, text=True, cwd=BASE,
                       timeout=100 if sch is RANK_SCHEMA else 1800)
    if r.returncode != 0:
        raise RuntimeError(f'claude exited {r.returncode}: {r.stderr.strip()[-300:]}')
    env = json.loads(r.stdout)
    data = env.get('structured_output')
    if data is None:
        data = json.loads(env.get('result') or '{}')
    return data.get('items', [])


def lint_flags(task, by):
    import lint as lm
    flags = {}
    for k, x in by.items():
        msgs = list(lm.lint(x.get('ckb') or ''))
        if x.get('say'):  # the voice text may say the brand «هەموو»; the other checks still apply
            msgs += [m for m in lm.lint(x['say']) if 'brand' not in m and 'digit' not in m and m not in msgs]
        if task.get('mode') == 'dialogue':  # spoken lines may use loanwords people really say
            msgs = [m for m in msgs if not m.startswith('decided word')]
            if not task.get('voice'):
                msgs = [m for m in msgs if 'brand' not in m]
        if msgs:
            flags[k] = msgs
    return flags


FIELDS = ('key', 'en', 'fr', 'text', 'where', 'who', 'variety', 'tag', 'prev', 'next', 'scene', 'phone', 'subtitle', 'duration')


def run_batch(task, system, header, items, dossier, engine, model, effort, trace=None, n=1):
    sch = VOICE_SCHEMA if task.get('voice') else WRITE_SCHEMA
    parts = []
    for it, d in zip(items, dossier):
        parts.append('## ' + json.dumps({k: it[k] for k in FIELDS if it.get(k) not in (None, '')}, ensure_ascii=False)
                     + ('\n' + d if d else ''))
    user = header + '\n\n# Items\n' + '\n\n'.join(parts)
    rows = call(engine, model, effort, system, user, sch, trace, 'write', f'Writing call (batch {n})')
    by = {x['key']: x for x in rows}
    missing = [it['key'] for it in items if it['key'] not in by]
    flags, calls = lint_flags(task, by), 1
    if trace is not None:
        trace.append({'step': 'lint', 'title': f'Mechanical checks (batch {n})', 'flags': flags, 'missing': missing})
    if missing or flags:
        fix = ('\n\n# Your previous answer\n' + json.dumps(rows, ensure_ascii=False)
               + '\n\n# Problems\n' + json.dumps({'missing_keys': missing, 'lint_flags': flags}, ensure_ascii=False)
               + '\n\nReturn the full corrected answer for all items. Fix each flag; keep the text when a flag does '
                 'not apply here.')
        by.update({x['key']: x for x in call(engine, model, effort, system, user + fix, sch, trace, 'repair',
                                             f'Repair call (batch {n})')})
        flags, calls = lint_flags(task, by), 2
        if trace is not None:
            trace.append({'step': 'lint', 'title': f'Mechanical checks after repair (batch {n})', 'flags': flags,
                          'missing': [it['key'] for it in items if it['key'] not in by]})
    # An example can be useful and still change a detail. Check new French lines against
    # their source alone. Do not edit an approved draft or only half of a voice pair.
    failed = False
    if (task.get('mode') == 'dialogue' and task.get('op', 'write') == 'write'
            and not task.get('voice') and task.get('proofread', task.get('rerank', True))):
        candidates = [{**{k: it[k] for k in FIELDS if it.get(k)}, 'ckb': by[it['key']]['ckb']}
                      for it in items if it.get('fr') and not it.get('text') and it['key'] in by
                      and by[it['key']].get('ckb') and it['key'] not in flags]
        if candidates:
            calls += 1
            try:
                allowed = {r['key'] for r in candidates}
                check = PROOFREAD + read('grammar', 'dialogue-rules.md') + FRENCH_ADDRESS
                data = json.dumps(candidates, ensure_ascii=False)
                if task.get('context'):
                    data = '# Scene\n' + task['context'] + '\n# Lines\n' + data
                fixes = call(engine, model, effort, check, data, WRITE_SCHEMA, trace,
                             'proofread', f'Source check (batch {n})')
                keys = [r['key'] for r in fixes]
                if len(keys) != len(set(keys)) or not set(keys) <= allowed:
                    raise ValueError('Unexpected correction keys')
                updates = {r['key']: {'key': r['key'], 'ckb': r['ckb']} for r in fixes if r['ckb'].strip()}
                rejected = lint_flags(task, updates)
                by.update({k: r for k, r in updates.items() if k not in rejected})
                if trace is not None:
                    trace.append({'step': 'lint', 'title': f'Rejected corrections (batch {n})',
                                  'flags': rejected, 'missing': []})
            except Exception as exc:
                failed = True
                print('# dialogue reread unavailable, keeping the checked draft', file=sys.stderr)
                if trace is not None:
                    trace.append({'step': 'proofread', 'title': 'Source check unavailable',
                                  'error': type(exc).__name__})
    if trace is not None and task.get('explain', True):
        final = '\n\n# Final texts\n' + json.dumps([{'key': k, 'ckb': x.get('ckb'), **({'say': x['say']} if x.get('say') else {})}
                                                    for k, x in by.items()], ensure_ascii=False, indent=1)
        try:
            call(engine, model, effort, EXPLAIN, '# Instructions the writer had\n' + system + '\n\n' + user + final,
                 EXPLAIN_SCHEMA, trace, 'explain', f'The writer explains its choices, after the fact (batch {n})')
            calls += 1
        except Exception as e:
            trace.append({'step': 'explain', 'title': 'Explanation unavailable', 'error': f'{type(e).__name__}: {e}'})
    return by, flags, calls, failed


def annotate(task, items, by, engine, model, effort, trace=None):
    rows = []
    for it in items:
        x = by.get(it['key'])
        if not x:
            continue
        r = {'key': it['key'], 'text': x['ckb']}
        if it.get('text') and it['text'] != x['ckb'] and it['text'] != (x.get('say') or ''):
            r['before'] = it['text']
        if x.get('say'):
            r['voice_text'] = x['say']
        rows.append(r)
    notes = {}
    chunks = [rows[i:i + 60] for i in range(0, len(rows), 60)]
    with ThreadPoolExecutor(4) as ex:
        for res in ex.map(lambda c: call(engine, model, effort, ANNOTATE, json.dumps(c, ensure_ascii=False, indent=1),
                                         NOTE_SCHEMA, trace, 'annotate', 'Reading call: Latin letters and French meaning'),
                          chunks):
            notes.update({n['key']: n for n in res})
    return notes, len(chunks)


def run_task(task, engine='claude', model=None, effort=None, use_meaning=True, method=None):
    """Run a task dict; returns the result dict (status ok, base_missing or error)."""
    t0 = time.time()
    items = task.get('items') or []
    if not items or not all('key' in it for it in items):
        return {'status': 'error', 'reason': 'items[] with key required'}
    if task.get('op', 'write') not in TASKS or task.get('mode', 'written') not in ('written', 'dialogue'):
        return {'status': 'error', 'reason': 'op must be write|review and mode written|dialogue'}
    if task.get('op') == 'review' and not all(it.get('text') for it in items):
        return {'status': 'error', 'reason': 'review needs text on every item'}
    from norm import corpora_dir
    need = [os.path.join(corpora_dir(), 'parallel.db'), os.path.join(BASE, 'grammar', 'dialogue-rules.md')]
    gone = [p for p in need if not os.path.exists(p)]
    if gone:
        return {'status': 'base_missing', 'reason': 'not found: ' + ', '.join(gone)}
    model = model or DEFAULT_MODEL[engine]
    trace = [] if task.get('trace') else None
    selector = None
    if task.get('mode') == 'dialogue' and task.get('rerank', True) and use_meaning:
        selector = DialogueSelector(engine, model, effort)
    dossier, degraded = retrieve(task, use_meaning, trace, selector=selector)
    system = system_prompt(task)
    header = '# Task\n' + json.dumps({k: task.get(k) for k in ('op', 'mode', 'context', 'screen', 'variety') if task.get(k)},
                                     ensure_ascii=False)
    chunks = [range(i, min(i + BATCH, len(items))) for i in range(0, len(items), BATCH)]
    if task.get('mode') == 'dialogue' and len(chunks) > 1:  # the whole scene matters: every batch sees all lines
        header += '\n\n# All lines (context only)\n' + json.dumps(
            [{k: it.get(k) for k in ('key', 'who', 'en', 'fr', 'text') if it.get(k)} for it in items], ensure_ascii=False)
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda nc: run_batch(task, system, header, [items[i] for i in nc[1]],
                                               [dossier[i] for i in nc[1]], engine, model, effort, trace, nc[0] + 1),
                          enumerate(chunks)))
    by, flags, calls = {}, {}, len(selector.batches) if selector else 0
    for b, f, n, failed in res:
        degraded |= failed
        by.update(b), flags.update(f)
        calls += n
    notes = {}
    if task.get('annotate', True):
        notes, n = annotate(task, items, by, engine, model, effort, trace)
        calls += n
    rows = []
    for it in items:
        x, n = by.get(it['key']), notes.get(it['key'], {})
        if not x:
            rows.append({'key': it['key'], 'ckb': it.get('text'), 'say': None, 'latin': '', 'fr': it.get('fr', ''),
                         'changed': False, 'why': 'missing from the model answer: text kept', 'tag': None,
                         'lint': ['missing']})
            continue
        say = x.get('say') if x.get('say') and x.get('say') != x['ckb'] else None
        spoken_text = (say or x['ckb']) if task.get('voice') else x['ckb']
        rows.append({'key': it['key'], 'ckb': x['ckb'], 'say': say, 'latin': n.get('latin', ''),
                     'fr': n.get('fr', it.get('fr', '')), 'changed': spoken_text != it.get('text'),
                     'why': n.get('why', ''), 'tag': x.get('tag'), 'lint': flags.get(it['key'], [])})
    res = {'status': 'ok', 'degraded': bool(degraded), 'items': rows, 'engine': engine, 'model': model,
           'calls': calls, 'seconds': round(time.time() - t0, 1), 'cost_usd': None}
    if trace is not None:
        res['trace'] = trace
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--engine', choices=('claude', 'codex'), default=os.environ.get('SORANI_ENGINE') or 'claude')
    ap.add_argument('--model')
    ap.add_argument('--effort', default=os.environ.get('SORANI_EFFORT'))
    ap.add_argument('--no-meaning', action='store_true')
    ap.add_argument('--no-rerank', action='store_true', help='Skip dialogue example selection')
    a = ap.parse_args()
    try:
        task = json.load(sys.stdin)
    except Exception as e:
        out({'status': 'error', 'reason': f'bad input: {e}'}, 1)
    try:
        if a.no_rerank:
            task['rerank'] = False
        res = run_task(task, a.engine, a.model, a.effort, not a.no_meaning)
    except Exception as e:
        out({'status': 'error', 'reason': f'{type(e).__name__}: {e}'}, 1)
    out(res, {'ok': 0, 'base_missing': 3}.get(res['status'], 1))


if __name__ == '__main__':
    main()
