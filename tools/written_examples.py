"""Optional local examples for written UI copy. They never decide house wording.

    python3 -I tools/written_examples.py build
    python3 -I tools/written_examples.py build --replace my.tsv more.jsonl

Each build starts from the reviewed app strings. Extra UTF-8 files have named
columns (TSV header or JSONL objects): en, ckb, optionally fr and usage. Only
import examples you can share with your chosen writer. Output is local to this
checkout. Rebuilding replaces all previous imports, never the source files.
"""
import argparse
import array
import csv
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unicodedata
from contextlib import closing
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOCAL = ROOT / 'corpora-local' / 'written-examples'
VOCABULARY = HERE / 'illustrations' / 'vocabulary.json'

if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
from norm import norm


def _private(directory):
    return (directory.is_dir() and not directory.is_symlink()
            and directory.stat().st_uid == os.getuid() and not directory.stat().st_mode & 0o077)


def _pairs(path, reviewed=False):
    if path.suffix.lower() not in ('.jsonl', '.tsv'):
        raise ValueError('Expected a .jsonl or .tsv file')
    with path.open(encoding='utf-8-sig', newline='') as f:
        if path.suffix.lower() == '.tsv':
            rows = csv.DictReader(f, delimiter='\t')
            if not {'en', 'ckb'}.issubset(rows.fieldnames or []):
                raise ValueError('TSV header must include en and ckb')
        else:
            rows = (json.loads(line) for line in f if line.strip())
        for i, row in enumerate(rows, 1):
            if not isinstance(row, dict):
                raise ValueError(f'Expected an object at row {i}')
            if reviewed and row.get('status') != 'reviewed':
                continue
            pair = (row.get('en'), row.get('fr', ''), row.get('ckb'),
                    row.get('usage', 'app' if reviewed else 'UI'))
            if (not all(isinstance(s, str) for s in pair)
                    or not pair[0].strip() or not pair[2].strip()):
                raise ValueError(f'Expected nonempty en and ckb and optional fr and usage strings at row {i}')
            yield pair


def build(files, replace=False):
    LOCAL.mkdir(parents=True, mode=0o700, exist_ok=True)
    if not _private(LOCAL):
        raise ValueError('written-examples must be a private directory owned by you (chmod 700)')
    target = LOCAL / 'examples.db'
    if target.exists() and not replace:
        if files:
            raise ValueError('Use --replace to rebuild with all desired imports')
        print('Keeping existing written examples. Use --replace to rebuild.')
        return
    with tempfile.TemporaryDirectory(dir=LOCAL) as tmp:
        path = Path(tmp) / 'examples.db'
        path.touch(mode=0o600)
        with closing(sqlite3.connect(path)) as db, db:
            db.execute('CREATE TABLE meta (name TEXT PRIMARY KEY, value TEXT)')
            db.execute("INSERT INTO meta VALUES ('checkout', ?)", (str(ROOT),))
            db.execute("""CREATE TABLE examples (
                id INTEGER PRIMARY KEY, en TEXT, fr TEXT, ckb TEXT, usage TEXT,
                mode TEXT DEFAULT 'written', grade TEXT DEFAULT 'selected', en_vec BLOB, fr_vec BLOB)""")
            insert = 'INSERT INTO examples (en, fr, ckb, usage) VALUES (?, ?, ?, ?)'
            db.executemany(insert, _pairs(ROOT / 'data' / 'app-sorani.jsonl', reviewed=True))
            for source in files:
                db.executemany(insert, _pairs(source))
            count = db.execute('SELECT count(*) FROM examples').fetchone()[0]
        path.replace(target)
    _load.cache_clear()
    print(f'Indexed {count} written examples locally.')


def _directory():
    if os.getenv('SORANI_WRITTEN_DIR'):
        return Path(os.environ['SORANI_WRITTEN_DIR']).expanduser().resolve()
    if (LOCAL / 'examples.db').exists():
        return LOCAL
    return Path.home() / '.hemu-ultra' / 'sorani-written'


def key(text):
    text = unicodedata.normalize('NFKD', norm(text).casefold())
    return ' '.join(re.findall(r'[^\W_]+', ''.join(c for c in text if not unicodedata.combining(c))))


@lru_cache(maxsize=1)
def _load():
    directory = _directory()
    path = directory / 'examples.db'
    if not path.is_file() or path.is_symlink() or not (ROOT / '.git').exists():
        return None
    if not _private(directory):
        return None
    db = sqlite3.connect(path.as_uri() + '?mode=ro&immutable=1', uri=True)
    try:
        if db.execute("SELECT value FROM meta WHERE name = 'checkout'").fetchone() != (str(HERE.parent),):
            return None
        db.row_factory = sqlite3.Row
        rows = list(db.execute("SELECT id, en, fr, ckb, usage, en_vec, fr_vec FROM examples "
                               "WHERE mode = 'written' AND grade = 'selected' ORDER BY id"))
    finally:
        db.close()
    vocabulary = directory / 'vocabulary.json'
    vocab = json.loads((vocabulary if vocabulary.is_file() else VOCABULARY).read_text(encoding='utf-8'))
    alias = {w: g.split()[0] for g in vocab['groups'] for w in g.split()}
    ignore, strict, reject = (set(vocab[k].split()) for k in ('ignored', 'strict', 'reject'))

    phrases = vocab.get('phrases', {})
    pattern = re.compile(r'\b(?:' + '|'.join(map(re.escape, sorted(phrases, key=len, reverse=True))) + r')\b')
    people = [set(group.split()) for group in vocab.get('people', [])]

    def concepts(text):
        if phrases:
            text = pattern.sub(lambda m: phrases[m.group()], text)
        words = set(text.split())
        return ({alias.get(w, w) for w in words - ignore},
                {i for i, group in enumerate(people) if group & words})

    # Failures and negations can be close to the corresponding affirmative.
    # Make these examples exact-only on both sides, even across languages.
    index = [(r, lang, concepts(key(r[lang]))) for r in rows
             if not (set(key(r['en'] + ' ' + r['fr']).split()) & reject)
             for lang in ('en', 'fr')]
    return rows, index, concepts, strict, reject


def library():
    if (os.getenv('SORANI_APP_EXCLUDE') or (HERE / '.parallel-exclude.json').exists()
            or os.getenv('SORANI_WRITTEN_EXAMPLES') == '0'):
        return None
    try:
        return _load()
    except (OSError, sqlite3.Error, ValueError, KeyError) as exc:
        print(f'# local examples unavailable ({type(exc).__name__})', file=sys.stderr)
        return None


def containing(query):
    data = library()
    q = key(query)
    return [r for r in data[0] if any(q in key(r[k]) for k in ('en', 'fr', 'ckb'))] if data and q else []


@lru_cache(maxsize=128)
def _vectors(query):
    # The optional local macOS helper uses NaturalLanguage sentence models, revision 1.
    helper = _directory() / 'embed'
    try:
        if not helper.is_file() or helper.is_symlink() or helper.stat().st_uid != os.getuid():
            return {}
        p = subprocess.run([helper], input=json.dumps({'en': [query], 'fr': [query]}),
                           text=True, capture_output=True, timeout=3, check=True)
        return {lang: rows[0] for lang, rows in json.loads(p.stdout).items() if rows}
    except (OSError, subprocess.SubprocessError, ValueError):
        return {}


def near(query):
    """Offer one close example or abstain. A vector alone can reverse an action or currency."""
    data = library()
    if not data or not query or len(query) > 240:
        return None
    rows, index, concepts, strict, reject = data
    text = key(query)
    if not text:
        return None
    for r in rows:
        if text in (key(r['en']), key(r['fr']), key(r['ckb'])):
            return r
    q, speaker = concepts(text)
    if (set(text.split()) | q) & reject:
        return None
    scores = {}
    for r, lang, (d, other) in index:
        if speaker and other and speaker != other:
            continue
        if (q ^ d) & strict or len(q & d) < 2:
            continue
        overlap = 2 * len(q & d) / (len(q) + len(d))
        if overlap < 0.65:
            continue
        vec = r[lang + '_vec'] and _vectors(query).get(lang)
        if not vec:
            if q != d:
                continue
            score = 1.0
        else:
            doc = array.array('f', r[lang + '_vec'])
            cosine = sum(a * b for a, b in zip(vec, doc))
            if cosine < (0.45 if lang == 'en' else 0.65):
                continue
            score = 0.65 * overlap + 0.35 * cosine
        scores[r] = max(score, scores.get(r, 0))
    ranked = sorted(scores, key=scores.get, reverse=True)
    if not ranked or scores[ranked[0]] < 0.76:
        return None
    if len(ranked) > 1 and scores[ranked[0]] - scores[ranked[1]] < 0.05:
        return None
    return ranked[0]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=['build'])
    parser.add_argument('--replace', action='store_true', help='replace any existing index and imports')
    parser.add_argument('files', nargs='*', type=Path)
    args = parser.parse_intermixed_args()
    try:
        build(args.files, args.replace)
    except (OSError, sqlite3.Error, ValueError, csv.Error) as exc:
        parser.error(str(exc))
