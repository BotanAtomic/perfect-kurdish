#!/bin/zsh
# Install the Kurdish base on another machine from the private bucket.
# Needs: gcloud signed in with an account that can read gs://hemu-fd2f4-kurdish-base,
# about 30 GB free disk, python3, unzip. A Gemini key (GEMINI_API_KEY, or the
# usual ~/dev/hemu/mobile/ai-tools/gemini.env) is needed only for meaning search.
#
#   tools/setup_base.sh [target-dir]     default target: ~/dev/perfect-kurdish
#
# The Soranî studio index goes to <target>/../Hemu-Sorani; export
# HEMU_SORANI_STUDIO=<that path> when it is not at its default location.
set -euo pipefail
BUCKET=gs://hemu-fd2f4-kurdish-base/latest
TARGET=${1:-$HOME/dev/perfect-kurdish}
STUDIO=${TARGET:h}/Hemu-Sorani
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

echo "Downloading archives to $TMP"
gcloud storage cp "$BUCKET/*" "$TMP/"
(cd "$TMP" && shasum -a 256 -c SHA256SUMS)

if [[ -d $TARGET/.git ]]; then
  echo "Code already at $TARGET; fetching from the bundle"
  git -C "$TARGET" fetch "$TMP/perfect-kurdish.bundle" 'refs/heads/*:refs/remotes/bundle/*'
else
  git clone "$TMP/perfect-kurdish.bundle" "$TARGET"
fi
echo "Unzipping corpora (about 14 GB)"
unzip -q -o "$TMP/perfect-kurdish-corpora-local.zip" -d "$TARGET"
echo "Unzipping the Soranî studio index to $STUDIO"
unzip -q -o "$TMP/hemu-sorani-studio.zip" -d "${STUDIO:h}"

cd "$TARGET"
python3 -I tools/corpus.py "سڵاو" --max 1 >/dev/null && echo "corpus: ok"
python3 -I tools/parallel.py "Hello" --keywords --max 1 >/dev/null && echo "translation memory: ok"
echo "Done. If the studio index is not at the default path: export HEMU_SORANI_STUDIO=$STUDIO"
