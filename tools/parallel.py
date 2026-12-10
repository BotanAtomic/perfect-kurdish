#!/usr/bin/env python3
"""Translation memory: English sentences close to yours, with their human Soranî translation.

Usage: parallel.py "<English sentence>" [--max 5] [--source cordi|tatoeba|flores]
       parallel.py --batch <items.json> [--max 3]     (items: [{"id", "en"}, ...])
       parallel.py --build                            (rebuild corpora-local/parallel.db; this also
                                                       drops the meaning vectors: rerun parallel_vec.py --build)
       parallel.py --add conv|subtitles|ted               (append a source, keeping the vectors)
       add --keywords to skip the meaning search (otherwise used when the vectors are complete)

Sources (see corpora/MANIFEST.md), best first:
  cordi     — film dialogue, standard spoken Soranî
  tatoeba   — everyday sentences, volunteers
  flores    — news and encyclopedia, professional translators
  tico      — health and COVID texts, professional translators
  medicine  — medicine leaflets
  wikimedia — Wikipedia articles translated by editors
  conv      — short everyday conversation sentences, human translations (Karzan/en-ku-12k)
  ui        — software interface strings (translatewiki, Ubuntu): buttons, menus, messages
  ted       — TED talks (volunteer translators): spoken, first person, explanatory
  subtitles — film and series subtitles (OpenSubtitles, fan translations): real dialogue, uneven spelling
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


TIER = {'cordi': 1, 'tatoeba': 1, 'flores': 1, 'tico': 1, 'medicine': 1, 'wikimedia': 1, 'conv': 1,
        'ui': 2, 'subtitles': 2, 'ted': 2, 'news': 3, 'opus100': 3}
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
    for f in (DB, corpora_dir() + '/parallel-vec.f32'):
        if os.path.exists(f):
            os.remove(f)
    db = sqlite3.connect(DB)
    db.execute("create virtual table p using fts5(en, ckb unindexed, source unindexed, tier unindexed, tokenize='porter unicode61')")
    db.executemany('insert into p values (?,?,?,?)', keep)
    db.commit()
    print(len(keep), 'pairs indexed in', DB, per)


def extra_rows(name):
    """Sources added after the first build (parallel.py --add <name>)."""
    D = corpora_dir() + '/downloads-2026-12-10/'
    if name == 'conv':
        for r in json.load(open(D + 'hf-en-ku-12k/en-ku-12k.json')):
            for t in r.get('translations') or []:
                yield 'conv', r['sentence'], t
    elif name == 'subtitles':
        F = D + 'opus-OpenSubtitles/OpenSubtitles.en-ku.'
        for en, ckb in zip(open(F + 'en').read().splitlines(), open(F + 'ku').read().splitlines()):
            if re.search('[ڕڵێۆە]', ckb):  # Soranî lines only (the set also holds Kurmancî)
                yield 'subtitles', en, ckb
    elif name == 'ted':
        F = D + 'opus-TED2020/TED2020.en-ku.'
        for en, ckb in zip(open(F + 'en').read().splitlines(), open(F + 'ku').read().splitlines()):
            if re.search('[ڕڵێۆە]', ckb):
                yield 'ted', en, ckb


def add(name):
    """Append a source to the memory, keeping the meaning vectors: new English goes to the end of
    table u, so parallel_vec.py --build only embeds the new sentences."""
    db = sqlite3.connect(DB)
    seen = {(key(en), norm(ckb)) for en, ckb in db.execute('select en, ckb from p')}
    keep = []
    for s_, en, ckb in extra_rows(name):
        ckb = modern(ckb or '')
        k = (key(en), norm(ckb))
        if k in seen or not good(en, ckb):
            continue
        seen.add(k)
        keep.append((en.strip(), ckb, s_, TIER[s_]))
    db.executemany('insert into p values (?,?,?,?)', keep)
    if db.execute("select 1 from sqlite_master where name='u'").fetchone():
        db.executemany('insert or ignore into u(en) values (?)', [(k[0],) for k in keep])
        db.executemany('insert into pp select ?, ?, ?, ?, id from u where en = ?', [(e, c, s_, t, e) for e, c, s_, t in keep])
    db.commit()
    print(len(keep), name, 'pairs added; run parallel_vec.py --build to embed the new English')


def keyword_hits(db, text, k, source=None):
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
    if not words:
        return []
    q = ' OR '.join(f'"{w}"' for w in dict.fromkeys(words))
    sql = 'select en, ckb, source, tier, bm25(p) from p where p match ?' + (' and source = ?' if source else '') + ' order by bm25(p) limit ?'
    rows = db.execute(sql, [q] + ([source] if source else []) + [k]).fetchall()
    return [r[:4] for r in sorted(rows, key=lambda h: h[4] * WEIGHT[int(h[3])])]


def meaning_hits(db, idx, vec, k, source=None):
    out = []
    for score, uid in idx.top(vec, k):
        for en, ckb, src, tier in db.execute('select en, ckb, source, tier from pp where u = ? order by tier', (uid,)):
            if not source or src == source:
                out.append((en, ckb, src, tier))
    return out


def search(db, text, n, source=None, excl=frozenset(), idx=None, vec=None):
    """Keyword hits, fused with meaning hits when the vectors exist (reciprocal rank, weighted by source trust)."""
    lists = [keyword_hits(db, text, n * 12, source)]
    if idx is not None and vec is not None:
        lists.append(meaning_hits(db, idx, vec, n * 12, source))
    score, pair = {}, {}
    for hits in lists:
        for rank, (en, ckb, src, tier) in enumerate(hits):
            k = (key(en), norm(ckb))
            if key(en) in excl or norm(ckb) in excl or key(en) == key(text):
                continue
            score[k] = score.get(k, 0) + WEIGHT[int(tier)] / (20 + rank)
            pair[k] = (en, ckb, src)
    return [pair[k] for k in sorted(score, key=score.get, reverse=True)[:n]]


def meaning_index(texts, use):
    """(Index, vectors for texts) when the meaning vectors are complete and wanted, else (None, [None]*len)."""
    none = (None, [None] * len(texts))
    if not use:
        return none
    try:
        import parallel_vec as pv
        db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
        total = db.execute('select max(id) from u').fetchone()[0]
        if not os.path.exists(pv.VEC) or os.path.getsize(pv.VEC) // (4 * pv.DIMS) < total:
            return none
        return pv.Index(), pv.embed(pv.client(), texts)
    except Exception as e:  # no network or no key: keywords only, and say so
        print(f'# meaning search unavailable ({type(e).__name__}); keyword hits only', file=sys.stderr)
        return none


def main():
    a = sys.argv[1:]
    if a[:1] == ['--build']:
        return build()
    if a[:1] == ['--add']:
        return add(a[1])
    n = int(a[a.index('--max') + 1]) if '--max' in a else None
    source = a[a.index('--source') + 1] if '--source' in a else None
    excl = set()
    if os.path.exists(EXCL_FILE):
        for s in json.load(open(EXCL_FILE)):
            excl.add(key(s))
            excl.add(norm(s))
    db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    use = '--keywords' not in a
    if a[0] == '--batch':
        items = json.load(open(a[1]))
        idx, vecs = meaning_index([it['en'] for it in items], use)
        for it, vec in zip(items, vecs):
            print(f"## {it['id']} | {it['en']}")
            for en, ckb, src in search(db, it['en'], n or 3, source, excl, idx, vec):
                print(f'  [{src}] {en} => {ckb}')
        return
    idx, vecs = meaning_index([a[0]], use)
    for en, ckb, src in search(db, a[0], n or 5, source, excl, idx, vecs[0]):
        print(f'- [{src}] {en} => {ckb}')


if __name__ == '__main__':
    main()
