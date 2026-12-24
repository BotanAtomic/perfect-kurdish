#!/usr/bin/env bash
# Run from a clone. The downloads are pinned in corpora/*.sha256.
set -euo pipefail
umask 077
cd -- "$(dirname -- "$0")"
root="$PWD"
base=${HEMU_KURDISH_DATA:-https://github.com/BotanAtomic/perfect-kurdish/releases/download/data-2026-12-11}
extra=${HEMU_KURDISH_EXTRA:-https://github.com/BotanAtomic/perfect-kurdish/releases/download/data-2026-12-24}
agent=0
mcp=0
data=1
for arg in "$@"; do
  case "$arg" in
    --agent) agent=1 ;;
    --mcp) mcp=1 ;;
    --no-data) data=0 ;;
    --help|-h) echo "Usage: ./setup.sh [--agent] [--mcp] [--no-data]"; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; exit 2 ;;
  esac
done
python3 -I -B -c "import sqlite3; sqlite3.connect(':memory:').execute('create virtual table f using fts5(t)')"

if command -v shasum >/dev/null; then
  checksum=(shasum -a 256)
else
  checksum=(sha256sum)
fi

fetch() {
  local url=$1 manifest=$2 file digest
  while read -r digest file; do
    echo "Checking $file"
    if ! echo "$digest  $file" | "${checksum[@]}" -c - >/dev/null 2>&1; then
      if ! curl -fsSL --retry 3 -C - "$url/$file" -o "$file" ||
         ! echo "$digest  $file" | "${checksum[@]}" -c -; then
        echo "Retrying $file from the beginning"
        curl -fsSL --retry 3 "$url/$file" -o "$file"
        echo "$digest  $file" | "${checksum[@]}" -c -
      fi
    fi
  done < "$manifest"
}

if (( data )); then
  [[ ! -L corpora-local && ! -L .install-data ]] || { echo 'Choose a clean checkout.' >&2; exit 1; }
  mkdir -p .install-data
  (
    cd .install-data
    if [[ ! -d ../corpora-local ]]; then
      fetch "$base" ../corpora/data-2026-12-11.sha256
      cat corpora-local.zip.part-a[a-f] > base.zip
      unzip -qo base.zip
      unzip -qo hemu-sorani-studio.zip.part-aa -d corpora-local
      mv corpora-local ../corpora-local
    fi
    if [[ ! -f ../corpora-local/.public-2026-12-24 ]]; then
      # In particular, never mix the public row numbers with a custom corpus.
      python3 -I -B - <<'PY'
from pathlib import Path
import json
p = Path('../corpora-local')
if not all((p / f).is_file() for f in ('sorani.db', 'sorani.db.counts.json', 'parallel.db')):
    raise SystemExit('Incomplete base in corpora-local. Keep your data and run setup in a clean clone.')
counts = json.loads((p / 'sorani.db.counts.json').read_text())
if sum(counts.values()) != 8419046 or (p / 'sorani.db').stat().st_size != 8515674112:
    raise SystemExit('This is not the December 11 base. Use a new clone or --no-data.')
if any((p / name).exists() for name in ['speech.db', 'speech-pairs.db', 'sorani-vec.db', 'downloads-2026-12-11']):
    raise SystemExit('Local indexes detected. Use a new clone or --no-data.')
PY
      fetch "$extra" ../corpora/data-2026-12-24.sha256
      unzip -qo sorani-extra-2026-12-24.zip
      python3 -I -B - <<'PY'
from pathlib import Path
from shutil import move
src, target = Path('corpora-local'), Path('../corpora-local')
for item in src.iterdir():
    if (target / item.name).exists() or (target / item.name).is_symlink():
        raise SystemExit(f'Existing {item.name}. Keep this checkout and use a new clone.')
for item in src.iterdir():
    move(item, target / item.name)
move('NOTICE.txt', target / 'NOTICE-2026-12-24.txt')
(target / '.public-2026-12-24').touch()
PY
    fi
  )
  if ! grep -q '"books-ukh"' corpora-local/sorani.db.counts.json; then
    python3 -I -B tools/add_corpus.py ukh
  fi
  python3 -I -B tools/written_examples.py build
  # Only remove files checked against this checkout's manifests.
  (cd .install-data
   python3 -I -B - <<'PY'
from pathlib import Path
for release in ('2026-12-11', '2026-12-24'):
    manifest = Path('../corpora', f'data-{release}.sha256')
    for row in manifest.read_text().splitlines():
        Path(Path(row.split()[1]).name).unlink(missing_ok=True)
Path('base.zip').unlink(missing_ok=True)
PY
  )
fi

# Check the actual installed data without invoking a writer or embedding service.
python3 -I -B - <<'PY'
import os, sqlite3, sys
sys.path.insert(0, os.path.abspath('tools'))
from pathlib import Path
from norm import studio_dir
for name, table in [('sorani', 't'), ('parallel', 'u'), ('speech', 'c'), ('speech-pairs', 'pairs'), ('sorani-vec', 'v')]:
    path = Path('corpora-local', name + '.db').resolve()
    if not path.is_file():
        raise SystemExit(f'Missing {name}.db. Run ./setup.sh in a clean clone.')
    with sqlite3.connect(path.as_uri() + '?mode=ro', uri=True) as db:
        if not db.execute(f'select 1 from {table} limit 1').fetchone():
            raise SystemExit(f'Empty index {name}')
        if name in ('speech', 'parallel', 'sorani-vec'):
            key = 'v' if name == 'speech' else 'id'
            rows = db.execute(f'select max({key}) from {table}').fetchone()[0]
            filename = name if name.endswith('-vec') else name + '-vec'
            vec = path.with_name(filename + '.f32')
            if not rows or not vec.is_file() or vec.stat().st_size != rows * 768 * 4:
                if name == 'parallel' and vec.is_file() and 0 < vec.stat().st_size < rows * 768 * 4:
                    print('Partial parallel vectors. Using keyword search. See corpora/EXTRA.md.', file=sys.stderr)
                else:
                    raise SystemExit(f'Incomplete vector file {vec.name}')
studio = Path(studio_dir())
if not all((studio / f).is_file() for f in ('data/studio.sqlite', 'gemini_client.py', 'retrieval.py', 'vector_search.py')):
    raise SystemExit('Set HEMU_SORANI_STUDIO to your extracted Hemu-Sorani folder.')
PY
python3 -I -B tools/parallel.py Hello --keywords --max 1 >/dev/null
if (( agent )); then
  mkdir -p ~/.claude/agents
  link="$HOME/.claude/agents/sorani.md"
  if [[ -e "$link" || -L "$link" ]]; then
    [[ -L "$link" && "$(readlink "$link")" == "$root/agents/sorani.md" ]] ||
      { echo "Existing agent left intact at $link" >&2; exit 1; }
  else
    ln -s "$root/agents/sorani.md" "$link"
  fi
fi
if (( mcp )); then
  if command -v claude >/dev/null; then
    claude mcp add --scope user sorani -- python3 -I "$root/tools/mcp_server.py"
  fi
  echo 'For Codex, add to ~/.codex/config.toml'
  echo '[mcp_servers.sorani]'
  echo 'command = "python3"'
  echo "args = [\"-I\", \"$root/tools/mcp_server.py\"]"
fi
echo 'Local indexes ready. Keyword search works offline. Meaning search needs GEMINI_API_KEY.'
