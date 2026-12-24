#!/usr/bin/env python3
"""Local web page for the Soranî engine, with the full trace of each run.

  python3 -I tools/web.py [--port 8765] [--open]

POST /api/run  {"mode": "written"|"dialogue", "text": "<one meaning per line>", "context": "",
                "current": "<current Soranî, one per line, optional>", "engine": "claude"|"codex"}
  -> the engine result with "trace" (see engine.py), saved under runs/ so it can be reopened.
GET /api/runs            the saved runs, newest first (id, time, mode, first line)
GET /api/runs/<id>       one saved run
Local only (127.0.0.1); nothing is logged besides the saved runs.
"""
import argparse, json, os, re, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine  # noqa: E402

RUNS = os.environ.get('SORANI_RUNS') or os.path.expanduser('~/.hemu-ultra/kurdish-runs')
PAGE = os.path.join(HERE, 'web.html')
FRENCH = re.compile(r"[àâçéèêëîïôùûœ]|\b(le|la|les|des|une|est|pour|vous|votre|ton|je|tu|et|que|dans|avec)\b", re.I)
SLOTS = threading.BoundedSemaphore(2)


def build_task(body):
    mode = body.get('mode') if body.get('mode') in ('written', 'dialogue') else 'written'
    lines = [x.strip() for x in str(body.get('text') or '').splitlines() if x.strip()]
    current = [x.strip() for x in str(body.get('current') or '').splitlines() if x.strip()]
    if not lines:
        raise ValueError('Écrivez le sens du texte (français ou anglais), une ligne par texte.')
    if len(lines) > 40:
        raise ValueError('40 lignes au plus par demande.')
    if current and len(current) != len(lines):
        raise ValueError('Le sorani actuel doit avoir autant de lignes que le sens.')
    items = []
    for i, line in enumerate(lines):
        it = {'key': str(i + 1), 'fr' if FRENCH.search(line) else 'en': line}
        if current:
            it['text'] = current[i]
        if mode == 'dialogue' and len(lines) > 1:
            it['prev'], it['next'] = (lines[i - 1] if i else None), (lines[i + 1] if i + 1 < len(lines) else None)
        items.append(it)
    return {'op': 'review' if current else 'write', 'mode': mode, 'context': str(body.get('context') or '').strip(),
            'voice': mode == 'dialogue' and bool(body.get('voice')), 'trace': True, 'items': items}


def saved():
    out = []
    for f in sorted(os.listdir(RUNS), reverse=True) if os.path.isdir(RUNS) else []:
        if f.endswith('.json'):
            try:
                r = json.load(open(os.path.join(RUNS, f), encoding='utf-8'))
                first = r['task']['items'][0]
                out.append({'id': f[:-5], 'time': r.get('time'), 'mode': r['task'].get('mode'),
                            'first': first.get('fr') or first.get('en') or '', 'n': len(r['task']['items'])})
            except Exception:
                continue
    return out[:60]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, payload, kind='application/json; charset=utf-8'):
        data = payload if isinstance(payload, bytes) else json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def local(self):
        port = self.server.server_port
        ok = self.headers.get('Host', '').lower() in (f'127.0.0.1:{port}', f'localhost:{port}')
        origin = self.headers.get('Origin')
        return ok and (origin is None or origin.lower() == 'http://' + self.headers['Host'].lower())

    def do_GET(self):
        if not self.local():
            return self.send(403, {'error': 'Accès local uniquement.'})
        path = self.path.split('?')[0]
        if path == '/':
            return self.send(200, open(PAGE, 'rb').read(), 'text/html; charset=utf-8')
        if path == '/api/status':
            return self.send(200, {'studio': 'hemu-sorani', 'engine': 'perfect-kurdish', 'default_model': engine.DEFAULT_MODEL})
        if path == '/api/runs':
            return self.send(200, {'runs': saved()})
        m = re.fullmatch(r'/api/runs/([0-9A-Za-z-]+)', path)
        if m and os.path.exists(os.path.join(RUNS, m.group(1) + '.json')):
            return self.send(200, open(os.path.join(RUNS, m.group(1) + '.json'), 'rb').read())
        self.send(404, {'error': 'Introuvable.'})

    def do_POST(self):
        if not self.local():
            return self.send(403, {'error': 'Accès local uniquement.'})
        if self.path == '/api/note':  # the owner's remark on one result: kept for the next texts close in meaning
            try:
                n = int(self.headers.get('Content-Length', 0))
                b = json.loads(self.rfile.read(n)) if 0 < n <= 20_000 else {}
                if not all(isinstance(b.get(k), str) and b[k].strip() for k in ('meaning', 'ckb', 'note')):
                    raise ValueError
                import owner_notes
                row = owner_notes.add('dialogue' if b.get('mode') == 'dialogue' else 'written', b['meaning'], b['ckb'],
                                      b['note'][:2000], str(b.get('run') or '')[:40])
                return self.send(200, {'saved': row})
            except ValueError:
                return self.send(400, {'error': 'Remarque illisible.'})
        if self.path != '/api/run':
            return self.send(404, {'error': 'Introuvable.'})
        try:
            n = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(n)) if 0 < n <= 200_000 else None
            task = build_task(body or {})
        except ValueError as e:
            return self.send(400, {'error': str(e) if 'ligne' in str(e) or 'sens' in str(e) else 'Demande illisible.'})
        if not SLOTS.acquire(blocking=False):
            return self.send(429, {'error': 'Deux demandes sont déjà en cours. Réessayez dans un instant.'})
        try:
            eng = body.get('engine') if body.get('engine') in ('claude', 'codex') else 'claude'
            res = engine.run_task(task, eng)
            if res.get('status') != 'ok':
                return self.send(502, {'error': res.get('reason') or res.get('status')})
            run = {'id': time.strftime('%Y%m%d-%H%M%S'), 'time': time.strftime('%Y-%m-%d %H:%M'), 'task': task, 'result': res}
            os.makedirs(RUNS, exist_ok=True)
            json.dump(run, open(os.path.join(RUNS, run['id'] + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            self.send(200, run)
        except Exception as e:
            self.send(500, {'error': f'Le moteur a échoué ({type(e).__name__}: {str(e)[:300]}).'})
        finally:
            SLOTS.release()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=8765)
    ap.add_argument('--open', action='store_true')
    a = ap.parse_args()
    http = ThreadingHTTPServer(('127.0.0.1', a.port), Handler)
    url = f'http://127.0.0.1:{http.server_port}/'
    print(url, flush=True)
    if a.open:
        webbrowser.open(url)
    try:
        http.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
