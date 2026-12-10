#!/usr/bin/env python3
"""Translation memory: English sentences close to yours, with their human Soranî translation.

Usage: parallel.py "<English sentence>" [--max 5] [--source cordi|tatoeba|flores]
       parallel.py --batch <items.json> [--max 3]     (items: [{"id", "en"}, ...])
       parallel.py --build                            (rebuild corpora-local/parallel.db)

Sources (human translations, see corpora/MANIFEST.md):
  cordi   — film dialogue, standard spoken Soranî (300 lines)
  tatoeba — everyday sentences, volunteers (12k)
  flores  — news and encyclopedia, professionals (2k)
Use the hits for word choice and turns of phrase; they are not always perfect.
A file tools/.parallel-exclude.json (list of strings) hides any pair whose English or
Soranî matches one of them (used by blind benches).
"""
import csv, json, os, re, sqlite3, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm, corpora_dir  # noqa: E402

DB = corpora_dir() + '/parallel.db'
EXCL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.parallel-exclude.json')
STOP = set('a an the to of in on at for and or is are was were be been it this that i you he she we they my your his her '
           'our their me him us them do does did not no so with as by from have has had will would can could'.split())


def key(s):
    return re.sub(r'\W+', ' ', (s or '').lower()).strip()


def build():
    D = corpora_dir() + '/downloads-2026-12-10/'
    rows = []
    for r in csv.DictReader(open(corpora_dir() + '/catalogue-2026-12-09/originaux/CORDI-alignements-300.tsv'), delimiter='\t'):
        rows.append(('cordi', r['English'], r['Standard']))
    for p in map(json.loads, open(D + 'tatoeba/ckb-eng-pairs.jsonl')):
        rows.append(('tatoeba', p['en'], p['ckb']))
    for split, ext in (('dev', 'dev'), ('devtest', 'devtest')):
        F = D + f'flores200/flores200_dataset/{split}/'
        for en, ckb in zip(open(F + f'eng_Latn.{ext}').read().splitlines(), open(F + f'ckb_Arab.{ext}').read().splitlines()):
            rows.append(('flores', en, ckb))
    if os.path.exists(DB):
        os.remove(DB)
    db = sqlite3.connect(DB)
    db.execute("create virtual table p using fts5(en, ckb unindexed, source unindexed, tokenize='porter unicode61')")
    db.executemany('insert into p values (?,?,?)', [(en, ckb, s) for s, en, ckb in rows])
    db.commit()
    print(len(rows), 'pairs indexed in', DB)


def search(db, text, n, source=None, excl=frozenset()):
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
    if not words:
        return []
    q = ' OR '.join(f'"{w}"' for w in dict.fromkeys(words))
    sql = 'select en, ckb, source from p where p match ?' + (' and source = ?' if source else '') + ' order by bm25(p) limit ?'
    args = [q] + ([source] if source else []) + [n * 4 + len(excl and [1])]
    out = []
    for en, ckb, src in db.execute(sql, args):
        if key(en) in excl or norm(ckb) in excl or key(en) == key(text):
            continue
        out.append((en, ckb, src))
        if len(out) == n:
            break
    return out


def main():
    a = sys.argv[1:]
    if a[:1] == ['--build']:
        return build()
    n = int(a[a.index('--max') + 1]) if '--max' in a else None
    source = a[a.index('--source') + 1] if '--source' in a else None
    excl = set()
    if os.path.exists(EXCL_FILE):
        for s in json.load(open(EXCL_FILE)):
            excl.add(key(s))
            excl.add(norm(s))
    db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    if a[0] == '--batch':
        for it in json.load(open(a[1])):
            print(f"## {it['id']} | {it['en']}")
            for en, ckb, src in search(db, it['en'], n or 3, source, excl):
                print(f'  [{src}] {en} => {ckb}')
        return
    for en, ckb, src in search(db, a[0], n or 5, source, excl):
        print(f'- [{src}] {en} => {ckb}')


if __name__ == '__main__':
    main()
