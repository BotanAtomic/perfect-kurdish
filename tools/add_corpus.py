#!/usr/bin/env python3
"""Append a monolingual source to corpora-local/sorani.db without rebuilding it.

  add_corpus.py ukh     Kurdish Sorani Text Corpus (UKH / Kurdish Academy), version 1, CC BY 4.0:
                        books in 15 domains; reads corpora-local/downloads-2026-12-11/ukh-kurdish-academy/

Lines in Badini (Kurmanji in Arabic script, mixed into the file) are left out. A source already
in sorani.db.counts.json is refused (rebuild with build_index.py, then add again).
"""
import glob, json, os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm, corpora_dir  # noqa: E402
from build_index import chunks  # noqa: E402

HOME = corpora_dir()
BADINI = re.compile(r'(^| )(ل|ژ|دێ|یێ|ئەڤ|ئەڤە|هندەک)( |$)|ڤە( |$)|کرنا |ێن ')
SOURCES = {'ukh': ('books-ukh', 'CC BY 4.0', 'written-books',
                   HOME + '/downloads-2026-12-11/ukh-kurdish-academy/*/output_kurdish_only.txt',
                   'https://data.mendeley.com/datasets/wgp928kh4z/1')}


def main():
    name, lic, register, pattern, ref = SOURCES[sys.argv[1]]
    counts_file = HOME + '/sorani.db.counts.json'
    counts = json.load(open(counts_file))
    if name in counts:
        sys.exit(f'{name} is already in the index')
    path = glob.glob(pattern)[0]
    db = sqlite3.connect(HOME + '/sorani.db')
    kept = skipped = 0
    seen = set()
    for i, line in enumerate(open(path, encoding='utf-8', errors='replace')):
        for c in chunks(line):
            if len(c) < 25 or len(BADINI.findall(c)) >= 2:
                skipped += 1
                continue
            n = norm(c)
            h = hash(n)
            if h in seen:
                skipped += 1
                continue
            seen.add(h)
            db.execute('insert into t values (?,?,?,?,?,?,?)', (n, c, name, lic, register, '', ref))
            kept += 1
        if i % 500000 == 0:
            db.commit()
            print('lines', i, 'kept', kept, flush=True)
    db.commit()
    counts[name] = kept
    json.dump(counts, open(counts_file, 'w'), indent=1)
    print(name, 'kept', kept, 'left out', skipped)


if __name__ == '__main__':
    main()
