#!/usr/bin/env python3
"""Translation memory: English sentences close to yours, with their human Soranî translation.

Usage: parallel.py "<English sentence>" [--max 5] [--source cordi|tatoeba|flores]
       parallel.py --batch <items.json> [--max 3]     (items: [{"id", "en"}, ...])
       parallel.py --build                            (rebuild corpora-local/parallel.db)

Sources (see corpora/MANIFEST.md), best first:
  cordi     — film dialogue, standard spoken Soranî
  tatoeba   — everyday sentences, volunteers
  flores    — news and encyclopedia, professional translators
  tico      — health and COVID texts, professional translators
  medicine  — medicine leaflets
  wikimedia — Wikipedia articles translated by editors
  ui        — software interface strings (translatewiki, Ubuntu): buttons, menus, messages
  news      — Kurdish news and other web texts with an English version (loose, some religious text)
  opus100   — mixed web pairs, many Quran commentaries (loose)
Lower sources rank lower. Use the hits for word choice and turns of phrase; they are not always
perfect, and the news/opus100 ones are often free renderings.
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


TIER = {'cordi': 1, 'tatoeba': 1, 'flores': 1, 'tico': 1, 'medicine': 1, 'wikimedia': 1,
        'ui': 2, 'news': 3, 'opus100': 3}
WEIGHT = {1: 1.0, 2: 0.85, 3: 0.55}
AR = re.compile('[\u0600-\u06FF]')
LAT = re.compile('[A-Za-z]')


def modern(ckb):
    """Old Soranî spelling (ه + ZWNJ, Arabic kaf/yeh) to the current one, for display."""
    return ckb.replace('\u06be', '\u0647').replace('\u0647\u200c', '\u06d5').replace('\u0643', '\u06a9').replace('\u064a', '\u06cc').replace('\u200c', '').strip()


def good(en, ckb):
    en, ckb = (en or '').strip(), (ckb or '').strip()
    if len(en.split()) < 2 or len(ckb.split()) < 2 or len(en) > 600:
        return False
    if len(AR.findall(ckb)) < 0.6 * len(ckb.replace(' ', '')) or len(LAT.findall(en)) < 0.5 * len(en.replace(' ', '')):
        return False
    return 0.5 <= len(ckb) / len(en) <= 2.5


def build():
    D = corpora_dir() + '/downloads-2026-12-10/'
    rows = []
    for r in csv.DictReader(open(corpora_dir() + '/catalogue-2026-12-09/originaux/CORDI-alignements-300.tsv'), delimiter='\t'):
        rows.append(('cordi', r['English'], r['Standard']))
    for p in map(json.loads, open(D + 'tatoeba/ckb-eng-pairs.jsonl')):
        rows.append(('tatoeba', p['en'], p['ckb']))
    for split in ('dev', 'devtest'):
        F = D + f'flores200/flores200_dataset/{split}/'
        for en, ckb in zip(open(F + f'eng_Latn.{split}').read().splitlines(), open(F + f'ckb_Arab.{split}').read().splitlines()):
            rows.append(('flores', en, ckb))
    for name, src in (('tico-19', 'tico'), ('wikimedia', 'wikimedia'), ('translatewiki', 'ui'), ('Ubuntu', 'ui'), ('InterdialectCorpus', 'news')):
        F = D + f'opus-{name}/{name}.ckb-en.'
        for en, ckb in zip(open(F + 'en').read().splitlines(), open(F + 'ckb').read().splitlines()):
            rows.append((src, en, ckb))
    import glob
    best = {}
    for f in glob.glob(D + 'hf-medicine-brochures/**/*.Eng.txt', recursive=True):
        doc = re.match(r'(\d+)', os.path.basename(f)).group(1)
        rank = 2 if 'v2' in f else 1 if 'RP' in f else 0
        if rank >= best.get(doc, (-1, ''))[0]:
            best[doc] = (rank, f)
    for _, f in best.values():
        k = f[:-len('.Eng.txt')] + '.Krd.txt'
        if os.path.exists(k):
            strip = lambda t: re.sub(r'<[^>]+>', '', t).strip()
            for en, ckb in zip(open(f).read().splitlines(), open(k).read().splitlines()):
                rows.append(('medicine', strip(en), strip(ckb)))
    for p in map(json.loads, open(D + 'hf-opus100-ku/ckb-arabic-script.jsonl')):
        rows.append(('opus100', p['en'], p['ckb']))
    csv.field_size_limit(10 ** 8)
    r = csv.reader(open(D + 'hf-sorani-parallel/Sorani.csv'))
    next(r)
    for row in r:
        if len(row) == 2:
            rows.append(('news', row[1], row[0]))
    seen, keep, per = set(), [], {}
    for s, en, ckb in rows:
        ckb = modern(ckb or '')
        if s not in ('cordi', 'tatoeba', 'flores') and not good(en, ckb):
            continue
        k = (key(en), norm(ckb))
        if k in seen:
            continue
        seen.add(k)
        keep.append((en.strip(), ckb, s, TIER[s]))
        per[s] = per.get(s, 0) + 1
    if os.path.exists(DB):
        os.remove(DB)
    db = sqlite3.connect(DB)
    db.execute("create virtual table p using fts5(en, ckb unindexed, source unindexed, tier unindexed, tokenize='porter unicode61')")
    db.executemany('insert into p values (?,?,?,?)', keep)
    db.commit()
    print(len(keep), 'pairs indexed in', DB, per)


def search(db, text, n, source=None, excl=frozenset()):
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
    if not words:
        return []
    q = ' OR '.join(f'"{w}"' for w in dict.fromkeys(words))
    sql = 'select en, ckb, source, tier, bm25(p) from p where p match ?' + (' and source = ?' if source else '') + ' order by bm25(p) limit ?'
    args = [q] + ([source] if source else []) + [n * 12 + len(excl and [1]) * 0]
    hits = sorted(db.execute(sql, args).fetchall(), key=lambda h: h[4] * WEIGHT[int(h[3])])
    out = []
    for en, ckb, src, _, _ in hits:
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
