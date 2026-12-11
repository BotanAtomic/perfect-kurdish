#!/bin/zsh
# Set up the Kurdish base after `git clone`: downloads the data that is not in git
# (corpora-local, about 14 GB unzipped, and the Soranî studio index) from the private
# bucket, checks it, unzips it, and runs a smoke test.
#
#   ./setup.sh                 data into ./corpora-local and ../Hemu-Sorani
#   ./setup.sh --agent         also link agents/sorani.md into ~/.claude/agents/ (Claude Code)
#
# Needs: gcloud signed in with an account that can read gs://hemu-fd2f4-kurdish-base,
# about 30 GB free disk during setup, python3, unzip. Meaning search also needs a Gemini key
# (GEMINI_API_KEY, or ~/dev/hemu/mobile/ai-tools/gemini.env).
set -euo pipefail
BUCKET=gs://hemu-fd2f4-kurdish-base/data
ROOT=${0:A:h}
STUDIO=${HEMU_SORANI_STUDIO:-${ROOT:h}/Hemu-Sorani}
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

ACCESS_HELP="The data is in a private Google Cloud bucket ($BUCKET).
Ask Botan (contact@botan.dev) for read access, giving the Google account you use with gcloud,
then sign in with: gcloud auth login"
if ! command -v gcloud >/dev/null; then
  echo "gcloud is not installed (https://cloud.google.com/sdk/docs/install)."; echo "$ACCESS_HELP"; exit 1
fi
echo "Downloading data from $BUCKET"
if ! gcloud storage cp "$BUCKET/*" "$TMP/"; then
  echo; echo "Download failed: no access to the bucket, or not signed in."; echo "$ACCESS_HELP"; exit 1
fi
(cd "$TMP" && shasum -a 256 -c SHA256SUMS)

echo "Unzipping corpora-local into $ROOT"
unzip -q -o "$TMP/perfect-kurdish-corpora-local.zip" -d "$ROOT"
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
