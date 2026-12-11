#!/bin/zsh
# Set up the Kurdish base after `git clone`: downloads the data that is not in git
# (corpora-local, about 10 GB unzipped, and the Soranî studio index) from this repository's
# GitHub release, checks it, unzips it, and runs a smoke test. Licences: DATA-LICENCES.md.
#
#   ./setup.sh                 data into ./corpora-local and ../Hemu-Sorani
#   ./setup.sh --agent         also link agents/sorani.md into ~/.claude/agents/ (Claude Code)
#
# Needs: about 25 GB free disk during setup, curl, python3, unzip. Meaning search also needs
# a Gemini key (GEMINI_API_KEY, or ~/dev/hemu/mobile/ai-tools/gemini.env).
set -euo pipefail
RELEASE=${HEMU_KURDISH_DATA:-https://github.com/BotanAtomic/perfect-kurdish/releases/download/data-2026-12-11}
ROOT=${0:A:h}
STUDIO=${HEMU_SORANI_STUDIO:-${ROOT:h}/Hemu-Sorani}
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

echo "Downloading data from $RELEASE (about 4.5 GB)"
curl -fsSL "$RELEASE/SHA256SUMS" -o "$TMP/SHA256SUMS"
for f in $(awk '{print $2}' "$TMP/SHA256SUMS"); do
  echo "  $f"; curl -fL --retry 3 -C - "$RELEASE/$f" -o "$TMP/$f"
done
(cd "$TMP" && shasum -a 256 -c SHA256SUMS)
cat "$TMP"/corpora-local.zip.part-* > "$TMP/corpora-local.zip"
cat "$TMP"/hemu-sorani-studio.zip.part-* > "$TMP/hemu-sorani-studio.zip"

echo "Unzipping corpora-local into $ROOT"
unzip -q -o "$TMP/corpora-local.zip" -d "$ROOT"
echo "Unzipping the Soranî studio index into ${STUDIO:h}"
mkdir -p "${STUDIO:h}"
unzip -q -o "$TMP/hemu-sorani-studio.zip" -d "${STUDIO:h}"
[[ ${STUDIO:t} == Hemu-Sorani ]] || mv "${STUDIO:h}/Hemu-Sorani" "$STUDIO"

if [[ ${1:-} == --agent ]]; then
  mkdir -p ~/.claude/agents
  ln -sf "$ROOT/agents/sorani.md" ~/.claude/agents/sorani.md
  echo "Linked the sorani agent into ~/.claude/agents"
fi

cd "$ROOT"
python3 -I tools/corpus.py "سڵاو" --max 1 >/dev/null && echo "corpus: ok"
python3 -I tools/parallel.py "Hello" --keywords --max 1 >/dev/null && echo "translation memory: ok"
HEMU_SORANI_STUDIO="$STUDIO" python3 -I tools/semantic.py "hello" --spoken --max 1 >/dev/null \
  && echo "meaning search: ok" || echo "meaning search: unavailable (Gemini key?)"
echo
echo "Done. Add to your shell profile: export HEMU_SORANI_STUDIO=\"$STUDIO\""
