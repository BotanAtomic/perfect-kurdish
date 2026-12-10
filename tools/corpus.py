#!/usr/bin/env python3
"""Search the Soranî corpora index. Usage:
  corpus.py "<words>" [--spoken] [--variety Hewlêr] [--source cordi] [--max 15] [--exact] [--count]

Each word matches as a prefix (بەدڵ finds بەدڵە, بەدڵت…); words must follow
each other in order. --exact matches whole words only. --spoken keeps film
dialogue and podcasts. --count prints hits per source and register only.
Registers: spoken (film/series dialogue), spoken-noisy-spelling (podcast
transcripts: trust the words, not the spelling), written (web, news, Wikipedia:
full of Arabic loanwords, so frequency there never decides between a Kurdish
word and a loanword), written-simple, written-read-aloud, lexicon.
"""
import argparse, os, re, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm  # noqa: E402

DB = os.path.expanduser('~/.hemu-ultra/kurdish-corpora/sorani.db')


def fts_query(text, exact):
    words = re.findall(r'\w+', norm(text))
    if not words:
        sys.exit('no words to search')
    return ' + '.join(f'"{w}"' if exact else f'"{w}"*' for w in words)


def search(text, spoken=False, variety=None, source=None, limit=15, exact=False):
    db = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    where = ['t match ?']
    args = [fts_query(text, exact)]
    if spoken:
        where.append("register like 'spoken%'")
    if variety:
        where.append('variety = ?')
        args.append(variety)
    if source:
        where.append('source like ?')
        args.append(source + '%')
    sql = f"select text, source, register, variety, ref from t where {' and '.join(where)}"
    return db, sql, args, limit


def main():
    p = argparse.ArgumentParser()
    p.add_argument('text')
    p.add_argument('--spoken', action='store_true')
    p.add_argument('--variety')
    p.add_argument('--source')
    p.add_argument('--max', type=int, default=15)
    p.add_argument('--exact', action='store_true')
    p.add_argument('--count', action='store_true')
    a = p.parse_args()
    db, sql, args, limit = search(a.text, a.spoken, a.variety, a.source, a.max, a.exact)
    if a.count:
        rows = db.execute(f'select source, register, variety, count(*) from ({sql}) group by 1,2,3 order by 4 desc', args).fetchall()
        for r in rows:
            print(f'{r[3]:>8}  {r[0]}  [{r[1]}{" " + r[2] if r[2] else ""}]')
        return
    rows = db.execute(sql + ' limit ?', args + [limit]).fetchall()
    print(f'# {len(rows)} shown')
    for text, source, register, variety, ref in rows:
        tag = f'{source} · {register}{" · " + variety if variety else ""}'
        body = text.replace('\n', ' / ')
        if len(body) > 300:
            m = re.search(re.escape(norm(a.text).split()[0]), norm(body))
            start = max(0, (m.start() if m else 0) - 120)
            body = ('…' if start else '') + body[start:start + 300] + '…'
        print(f'- [{tag}] {body}')


if __name__ == '__main__':
    main()
