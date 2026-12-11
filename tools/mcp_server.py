#!/usr/bin/env python3
"""MCP server (stdio) for the Soranî engine: lets any agent write, review and search Soranî.

Register it once per machine (absolute path):
  claude mcp add --scope user sorani -- python3 -I <repo>/tools/mcp_server.py
  codex:  in ~/.codex/config.toml
          [mcp_servers.sorani]
          command = "python3"
          args = ["-I", "<repo>/tools/mcp_server.py"]
Tools: sorani_write, sorani_review (tools/engine.py), sorani_search (the base's search tools).
The engine that writes is SORANI_ENGINE (claude, default; or codex), overridable per call.
Standard library only; newline-delimited JSON-RPC 2.0 on stdin/stdout, logs on stderr.
"""
import json, os, subprocess, sys, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

ITEM_PROPS = {
    "key": {"type": "string", "description": "Your id for this text (e.g. the string key)."},
    "en": {"type": "string", "description": "The meaning in English (best for the search)."},
    "fr": {"type": "string", "description": "The meaning in French (if no English)."},
    "text": {"type": "string", "description": "Current Soranî: required for review, optional draft for write."},
    "where": {"type": "string", "description": "Where it appears (button, notification title, …)."},
    "who": {"type": "string", "description": "Dialogue: who speaks."},
    "tag": {"type": "string", "description": "Dialogue: voice direction."},
    "prev": {"type": "string", "description": "Dialogue: the line before."},
    "next": {"type": "string", "description": "Dialogue: the line after."},
}
TASK_SCHEMA = {
    "type": "object",
    "properties": {
        "mode": {"type": "string", "enum": ["written", "dialogue"],
                 "description": "written: app, notifications, site, store, captions. dialogue: film lines, voice-overs, characters speaking."},
        "context": {"type": "string", "description": "Where the texts appear, who speaks, the premise, any instruction."},
        "items": {"type": "array", "items": {"type": "object", "properties": ITEM_PROPS, "required": ["key"]}},
        "voice": {"type": "boolean", "description": "Dialogue: also return the voice text (say) apart from the on-screen text."},
        "screen": {"type": "array", "items": {"type": "object"}, "description": "On-screen texts of a film [{shot, text}]."},
        "engine": {"type": "string", "enum": ["claude", "codex"], "description": "LLM that writes (default claude/Opus)."},
    },
    "required": ["mode", "items"],
}
TOOLS = [
    {"name": "sorani_write",
     "description": "Write Central Kurdish (Soranî) for hemû from a meaning, with the Kurdish base (translation memory, reviewed app strings, reviewer corrections, real spoken lines, house rules, lint). Returns per item: ckb, say (voice text, dialogue with voice), latin reading, French meaning, whether it changed, why. Takes 30–90 s.",
     "inputSchema": TASK_SCHEMA},
    {"name": "sorani_review",
     "description": "Review existing Soranî texts (give text on every item): keeps correct ones word for word, corrects the rest with a reason. Same output as sorani_write.",
     "inputSchema": TASK_SCHEMA},
    {"name": "sorani_search",
     "description": "Search the Kurdish base. source: memory (English→Soranî human translations), spoken (film/podcast lines by meaning, any language), corpus (8 M Soranî passages by keyword), app (hemû's app strings and reviewer corrections).",
     "inputSchema": {"type": "object", "properties": {
         "query": {"type": "string"},
         "source": {"type": "string", "enum": ["memory", "spoken", "corpus", "app"]},
         "max": {"type": "integer"}}, "required": ["query", "source"]}},
]


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def search(args):
    q, src, n = args['query'], args['source'], str(args.get('max') or 6)
    cmd = {'memory': ['parallel.py', q, '--max', n], 'spoken': ['semantic.py', q, '--spoken', '--max', n],
           'corpus': ['corpus.py', q, '--max', n], 'app': ['find.py', q]}[src]
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, cmd[0])] + cmd[1:], capture_output=True,
                       text=True, cwd=os.path.dirname(HERE), timeout=180)
    return (r.stdout or r.stderr or 'no result').strip()


def call(name, args):
    if name == 'sorani_search':
        return search(args), False
    import engine
    task = {k: args.get(k) for k in ('mode', 'context', 'items', 'voice', 'screen')}
    task['op'] = 'review' if name == 'sorani_review' else 'write'
    res = engine.run_task(task, args.get('engine') or os.environ.get('SORANI_ENGINE') or 'claude')
    return json.dumps(res, ensure_ascii=False, indent=1), res.get('status') != 'ok'


def handle(msg):
    method, mid = msg.get('method'), msg.get('id')
    if mid is None:  # notification
        return None
    if method == 'initialize':
        ver = (msg.get('params') or {}).get('protocolVersion') or '2025-06-18'
        result = {'protocolVersion': ver, 'capabilities': {'tools': {}},
                  'serverInfo': {'name': 'sorani', 'version': '1.0'},
                  'instructions': 'Use sorani_write / sorani_review for any Central Kurdish (Soranî) text for hemû; '
                                  'never write Soranî yourself. Pick mode written or dialogue.'}
    elif method == 'tools/list':
        result = {'tools': TOOLS}
    elif method == 'tools/call':
        p = msg.get('params') or {}
        try:
            text, err = call(p.get('name'), p.get('arguments') or {})
        except Exception as e:
            log(traceback.format_exc())
            text, err = f'{type(e).__name__}: {e}', True
        result = {'content': [{'type': 'text', 'text': text}], 'isError': err}
    elif method == 'ping':
        result = {}
    else:
        return {'jsonrpc': '2.0', 'id': mid, 'error': {'code': -32601, 'message': f'unknown method {method}'}}
    return {'jsonrpc': '2.0', 'id': mid, 'result': result}


def main():
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            reply = handle(json.loads(line))
        except Exception as e:
            reply = {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': str(e)}}
        if reply is not None:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False) + '\n')
            sys.stdout.flush()


if __name__ == '__main__':
    main()
