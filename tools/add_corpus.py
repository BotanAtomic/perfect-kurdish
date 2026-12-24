#!/usr/bin/env python3
"""Append a monolingual source to corpora-local/sorani.db without rebuilding it.

  add_corpus.py ukh     Kurdish Sorani Text Corpus (UKH / Kurdish Academy), version 1, CC BY 4.0:
                        books in 15 domains; reads corpora-local/downloads-2026-12-11/ukh-kurdish-academy/

Lines in Badini (Kurmanji in Arabic script, mixed into the file) are left out. A source already
in sorani.db.counts.json is refused (rebuild with build_index.py, then add again).
  add_corpus.py asosoft AsoSoft Text Corpus v1.0 (Veisi, MohammadAmini, Hosseini 2020), 75 M tokens of news,
                        books and magazines; non-commercial licence, used with the authors' agreement
                        (owner, 2026-12-11); reads corpora-local/downloads-2026-12-11/asosoft/text/
  add_corpus.py pewan   Pewan (KLPP; Esmaili et al. 2013): 115k Soranî news articles from Peyamner, old
                        spelling modernised; reads corpora-local/downloads-2026-12-11/pewan/Pewan/Corpora/docs/
"""
import glob, json, os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm, corpora_dir  # noqa: E402
from build_index import chunks  # noqa: E402

HOME = corpora_dir()
BADINI = re.compile(r'(^| )(ل|ژ|دێ|یێ|ئەڤ|ئەڤە|هندەک)( |$)|ڤە( |$)|کرنا |ێن ')
SOURCES = {'ukh': ('books-ukh', 'CC BY 4.0', 'written-books',
                   HOME + '/downloads-2026-12-11/ukh-kurdish-academy/*/output_kurdish_only.txt',
                   'https://data.mendeley.com/datasets/wgp928kh4z/1'),
           'asosoft': ('asosoft', 'non-commercial; used with the authors\' agreement', 'written',
                       HOME + '/downloads-2026-12-11/asosoft/text/asosoft.txt',
                       'https://github.com/AsoSoft/AsoSoft-Text-Corpus'),
           'pewan': ('news-pewan', 'no licence stated; cite KLPP', 'written-news',
                     HOME + '/downloads-2026-12-11/pewan/Pewan/Corpora/docs/*.txt',
                     'https://github.com/klpp/pewan')}


def lines(pattern):
    for path in sorted(glob.glob(pattern)):
        with open(path, encoding='utf-8', errors='replace') as f:
            yield from f


def main():
    name, lic, register, pattern, ref = SOURCES[sys.argv[1]]
    counts_file = HOME + '/sorani.db.counts.json'
    counts = json.load(open(counts_file))
    if name in counts:
        sys.exit(f'{name} is already in the index')
    if not glob.glob(pattern):
        sys.exit(f'No input for {name}. See corpora/EXTRA.md.')
    from parallel import modern
    db = sqlite3.connect(HOME + '/sorani.db')
    db.execute('begin immediate')
    db.execute('create table if not exists added_sources(source text primary key, total integer)')
    row = db.execute('select total from added_sources where source=?', (name,)).fetchone()
    if row:
        counts[name] = row[0]
        json.dump(counts, open(counts_file, 'w'), indent=1)
        return
    kept = skipped = 0
    seen = set()
    for i, line in enumerate(lines(pattern)):
        # Book vector ids refer to the original UKH import, before spelling changes.
        for c in chunks(line if name == 'books-ukh' else modern(line).replace('ـ', '')):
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
            print('lines', i, 'kept', kept, flush=True)
    if not kept:
        sys.exit(f'No usable passages for {name}')
    db.execute('insert into added_sources values (?,?)', (name, kept))
    db.commit()
    counts[name] = kept
    json.dump(counts, open(counts_file, 'w'), indent=1)
    print(name, 'kept', kept, 'left out', skipped)


if __name__ == '__main__':
    main()
