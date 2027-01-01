#!/usr/bin/env python3
"""Search the Soranî corpora index. Usage:
  corpus.py "<words>" [--spoken] [--no-asr] [--variety Hewlêr] [--source cordi] [--max 15] [--exact] [--count]

Each word matches as a prefix (بەدڵ finds بەدڵە, بەدڵت…); words must follow
each other in order. --exact matches whole words only. --spoken includes
only speech sources. --include-unverified also shows uncertain transcriptions
for manual review. Automatic drafts are never included. Search prefers the
local speech-only index (one row per utterance) when installed. Otherwise it
keeps film passages and podcasts from the legacy index. --count prints all
matching rows per source and register, including repeated utterances.
Use --spoken --source youtube-ear for listening notes.
Registers: spoken (film/series dialogue), spoken-noisy-spelling (podcast
transcripts: trust the words, not the spelling), written (web, news, Wikipedia:
full of Arabic loanwords, so frequency there never decides between a Kurdish
word and a loanword), written-simple, written-read-aloud, lexicon.
"""
import argparse, os, re, sqlite3, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm, corpora_dir  # noqa: E402

DB = os.path.join(corpora_dir(), 'sorani.db')
SPOKEN_DB = os.path.join(corpora_dir(), 'spoken.db')


def fts_query(text, exact):
    words = re.findall(r'\w+', norm(text))
    if not words:
        sys.exit('no words to search')
    return ' + '.join(f'"{w}"' if exact else f'"{w}"*' for w in words)


def search(text, spoken=False, variety=None, source=None, limit=15, exact=False, include_unverified=False):
    path = SPOKEN_DB if spoken and os.path.isfile(SPOKEN_DB) else DB
    db = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
    where = ['t match ?']
    args = [fts_query(text, exact)]
    if spoken:
        from spoken_index import SOURCES, REGISTERS
        allowed = [s for s in SOURCES if not source or s.startswith(source.lower())]
        where.append('source in (' + ','.join('?' for _ in allowed) + ')' if allowed else '0')
        args.extend(allowed)
        registers = REGISTERS
        if include_unverified:
            registers += ('spoken-uncertain', 'spoken-ear-uncertain', 'spoken-ear-possible-synthesis',
                          'spoken-ear-possible-synthesis-uncertain')
        where.append('register in (' + ','.join('?' for _ in registers) + ')')
        args.extend(registers)
    if variety:
        where.append('variety = ?')
        args.append(variety)
    if source and not spoken:
        where.append('source like ?')
        args.append(source + '%')
    sql = f"select text, source, register, variety, ref from t where {' and '.join(where)}"
    return db, sql, args, limit


def main():
    p = argparse.ArgumentParser()
    p.add_argument('text')
    p.add_argument('--spoken', action='store_true')
    p.add_argument('--include-unverified', action='store_true', help='Include uncertain speech for manual review')
    p.add_argument('--no-asr', action='store_true', help=argparse.SUPPRESS)  # legacy flag
    p.add_argument('--variety')
    p.add_argument('--source')
    p.add_argument('--max', type=int, default=15)
    p.add_argument('--exact', action='store_true')
    p.add_argument('--count', action='store_true')
    a = p.parse_args()
    db, sql, args, limit = search(a.text, a.spoken, a.variety, a.source, a.max, a.exact, a.include_unverified)
    if a.no_asr and not a.spoken:
        sql += " and register not like 'spoken-asr%'"
    if a.count:
        rows = db.execute(f'select source, register, variety, count(*) from ({sql}) group by 1,2,3 order by 4 desc', args).fetchall()
        for r in rows:
            print(f'{r[3]:>8}  {r[0]}  [{r[1]}{" " + r[2] if r[2] else ""}]')
        return
    if a.spoken and os.path.isfile(SPOKEN_DB):
        # Show a phrase once, preferring clear listening notes.
        sql = f'''with hits as (
            select *, row_number() over (partition by text order by
                register like '%possible-synthesis%', register like '%uncertain',
                register != 'spoken-ear', ref) as occurrence
            from ({sql})
        ) select text, source, register, variety, ref from hits where occurrence=1
        order by register like '%possible-synthesis%', register like '%uncertain',
            register = 'spoken-noisy-spelling', register != 'spoken-ear',
            length(text), text'''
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
        if a.spoken and ref:
            print(f'  {ref}')


if __name__ == '__main__':
    main()
