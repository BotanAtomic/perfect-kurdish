#!/bin/zsh
# Open the Soranî studio (web UI on http://127.0.0.1:8765) installed by setup.sh.
# Writing uses Claude Code (Opus) by default; HEMU_WRITER=astra ./studio.sh uses Codex instead.
set -eu
STUDIO=${HEMU_SORANI_STUDIO:-${0:A:h:h}/Hemu-Sorani}
[[ -f $STUDIO/server.py ]] || { echo "Studio not found at $STUDIO: run ./setup.sh first (or set HEMU_SORANI_STUDIO)."; exit 1; }
exec zsh "$STUDIO/Lancer le studio.command"
