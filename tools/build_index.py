#!/usr/bin/env python3
"""Build the Soranî search index (SQLite FTS5) from the corpora kept outside git.

Usage: build_index.py [--skip-web]
Reads  ~/.hemu-ultra/kurdish-corpora/ (see corpora/MANIFEST.md)
Writes ~/.hemu-ultra/kurdish-corpora/sorani.db

Only sources whose licence allows commercial use are indexed. The 300 CORDI
parallel lines are the spoken-register test set: they and every film passage
containing one of them are left out.
"""
import json, os, re, sqlite3, sys

HOME = os.path.expanduser('~/.hemu-ultra/kurdish-corpora')
CAT = HOME + '/catalogue-2026-12-09'
DB = HOME + '/sorani.db'
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from norm import norm  # noqa: E402


def cordi_test_lines():
    lines = set()
    with open(CAT + '/originaux/CORDI-alignements-300.tsv', encoding='utf-8') as f:
        next(f)
        for row in f:
            for cell in row.rstrip('\n').split('\t')[1:]:
                c = norm(cell)
                if len(c) > 12:
                    lines.add(c)
    return lines


def chunks(text, limit=320):
    """Split long documents into sentence-sized pieces."""
    for para in re.split(r'\n+', text):
        para = para.strip()
        if not para:
            continue
        if len(para) <= limit:
            yield para
            continue
        buf = ''
        for s in re.split(r'(?<=[.!؟?])\s+', para):
            if buf and len(buf) + len(s) > limit:
                yield buf
                buf = ''
            buf = (buf + ' ' + s).strip()
        if buf:
            yield buf


def main():
    skip_web = '--skip-web' in sys.argv
    if os.path.exists(DB):
        os.remove(DB)
    db = sqlite3.connect(DB)
    db.execute("""create virtual table t using fts5(
        n, text unindexed, source unindexed, license unindexed,
        register unindexed, variety unindexed, ref unindexed,
        tokenize = 'unicode61 remove_diacritics 0')""")
    test = cordi_test_lines()
    counts = {}

    def add(text, source, lic, register, variety='', ref=''):
        n = norm(text)
        if not n.strip():
            return
        db.execute('insert into t values (?,?,?,?,?,?,?)', (n, text, source, lic, register, variety, ref))
        counts[source] = counts.get(source, 0) + 1

    # Film and series dialogue (spoken, region = production city).
    skipped = 0
    for line in open(CAT + '/index/dialogues-films.jsonl', encoding='utf-8'):
        d = json.loads(line)
        if any(norm(u) in test for u in d['text'].split('\n')):
            skipped += 1
            continue
        add(d['text'], 'cordi-films', 'CC BY-SA 4.0', 'spoken', d.get('production_city', ''),
            f"{d.get('title', '')} {d.get('episode', '')}".strip())
    print('cordi passages left out (test overlap):', skipped)

    # Podcasts and TV talk (spoken; transcribers' spelling is loose).
    for line in open(CAT + '/index/sorani-parle-zainab.jsonl', encoding='utf-8'):
        d = json.loads(line)
        add(d['text'], 'zainab-podcasts', 'CC BY 4.0', 'spoken-noisy-spelling')

    # Children's stories with French and English (simple written).
    for line in open(CAT + '/index/histoires-CC-BY.jsonl', encoding='utf-8'):
        d = json.loads(line)
        add(d['text'], 'storybooks', d['license'], 'written-simple', '', d.get('fr', ''))

    # Wordnet definitions and inflection tables.
    for line in open(CAT + '/index/lexique-kurdnet.jsonl', encoding='utf-8'):
        d = json.loads(line)
        add(' / '.join(d.get('lemmas') or []) + ' : ' + d['text'], 'kurdnet', 'CC BY-SA 4.0', 'lexicon')
    for line in open(CAT + '/index/flexions-unimorph.jsonl', encoding='utf-8'):
        d = json.loads(line)
        add(d['text'].replace('\n', ' | '), 'unimorph', 'CC BY-SA 3.0', 'lexicon')

    # Common Voice sentences already in the base.
    for line in open(BASE + '/corpora/common-voice-ckb.txt', encoding='utf-8'):
        add(line.strip(), 'common-voice', 'CC0', 'written-read-aloud')
    db.commit()

    # Large written web corpus (news, Wikipedia, web pages).
    if not skip_web:
        for i, line in enumerate(open(HOME + '/kurdishcorpus-ckb.jsonl', encoding='utf-8')):
            d = json.loads(line)
            src = 'web-' + (d.get('source') or 'unknown')
            for c in chunks(d.get('text') or ''):
                if len(c) >= 15:
                    add(c, src, d.get('license') or '', 'written', '', d.get('url') or '')
            if i % 50000 == 0:
                db.commit()
                print('web docs', i, flush=True)
    db.commit()
    db.execute("insert into t(t) values('optimize')")
    db.commit()
    json.dump(counts, open(HOME + '/sorani.db.counts.json', 'w'), indent=1)
    print(json.dumps(counts, indent=1))


if __name__ == '__main__':
    main()
