#!/usr/bin/env bash
# Open the Soranî workshop: a local page (http://127.0.0.1:8765) that writes or reviews Soranî with the
# engine and shows every step of the run (search results, prompts, raw answers, checks, explanation).
# Writing uses Claude Code (Opus) by default; the page also offers Codex (Astra).
set -eu
cd -- "$(dirname -- "$0")"
url=http://127.0.0.1:8765
if curl --silent --fail --max-time 2 "$url/api/status" | /usr/bin/grep -q '"engine": *"perfect-kurdish"'; then
  python3 -I -m webbrowser "$url/"; exit 0
fi
exec python3 -I tools/web.py --open
