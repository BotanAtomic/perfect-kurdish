#!/usr/bin/env python3
"""Build the public data archive: the local data minus what may not be redistributed.

  python3 -I tools/make_public_data.py <out-dir>

Writes <out-dir>/corpora-local/ (parallel.db, parallel-vec.f32, sorani.db and counts) and
<out-dir>/Hemu-Sorani/ (the Soranî studio code and index). Leaves out:
  - translation-memory sources without a redistribution licence: subtitles (OpenSubtitles terms),
    ted (CC BY-NC-ND), news (no licence stated), opus100 (OPUS-100 terms). Their English text is
    removed too and their meaning vectors are zeroed, so sentence ids still line up.
  - hemû's own strings and internal notes from the studio index (collections hemu, notes).
  - raw downloads and source files (only needed to rebuild the indexes).
The full data stays in the private bucket (setup.sh --full).
"""
import os, shutil, sqlite3, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from norm import corpora_dir  # noqa: E402

DROP_SOURCES = ('subtitles', 'ted', 'news', 'opus100')
DROP_COLLECTIONS = ('hemu', 'notes')
DIMS = 768


def parallel(src, out):
    db_path = os.path.join(out, 'parallel.db')
    shutil.copyfile(os.path.join(src, 'parallel.db'), db_path)
    db = sqlite3.connect(db_path)
    q = ','.join('?' * len(DROP_SOURCES))
    db.execute(f'delete from p where source in ({q})', DROP_SOURCES)
    db.execute(f'delete from pp where source in ({q})', DROP_SOURCES)
    gone = [r[0] for r in db.execute('select id from u where id not in (select u from pp)')]
    db.execute('update u set en = null where id not in (select u from pp)')
    db.execute("insert into p(p) values('optimize')")
    db.commit()
    db.execute('vacuum')
    kept = db.execute('select count(*) from pp').fetchone()[0]
    db.close()
    vec = os.path.join(out, 'parallel-vec.f32')
    shutil.copyfile(os.path.join(src, 'parallel-vec.f32'), vec)
    zero = bytes(4 * DIMS)
    with open(vec, 'r+b') as f:
        for uid in gone:
            f.seek((uid - 1) * 4 * DIMS)
            f.write(zero)
    print(f'parallel: {kept} pairs kept, {len(gone)} sentences blanked')


def studio(src, out):
    shutil.copytree(src, out, ignore=shutil.ignore_patterns('__pycache__', '*.lock', 'studio.sqlite'))
    db_path = os.path.join(out, 'data', 'studio.sqlite')
    shutil.copyfile(os.path.join(src, 'data', 'studio.sqlite'), db_path)
    sys.path.insert(0, src)
    from retrieval import norm  # the studio's own normaliser, as used when it built the index
    db = sqlite3.connect(db_path)
    q = ','.join('?' * len(DROP_COLLECTIONS))
    db.execute(f'delete from vectors where id in (select id from docs where collection in ({q}))', DROP_COLLECTIONS)
    db.execute(f'delete from docs where collection in ({q})', DROP_COLLECTIONS)
    # lex is contentless: rebuild it from the remaining documents so no trace of the dropped ones stays
    db.execute('drop table lex')
    db.execute("create virtual table lex using fts5(title,body,scope,content='', tokenize='unicode61')")
    for k, coll, title, text in db.execute('select k, collection, title, text from docs').fetchall():
        db.execute('insert into lex(rowid,title,body,scope) values(?,?,?,?)', (k, norm(title), norm(text), coll))
    db.execute("insert into lex(lex) values('optimize')")
    n = db.execute('select count(*) from docs').fetchone()[0]
    db.execute("insert or replace into settings values('documents', ?)", (str(n),))
    db.commit()
    db.execute('vacuum')
    db.close()
    print(f'studio: {n} documents kept')


def main():
    out = os.path.abspath(sys.argv[1])
    src = corpora_dir()
    cl = os.path.join(out, 'corpora-local')
    os.makedirs(cl, exist_ok=False)
    parallel(src, cl)
    for name in ('sorani.db', 'sorani.db.counts.json'):
        shutil.copyfile(os.path.join(src, name), os.path.join(cl, name))
    import semantic
    studio(semantic.STUDIO, os.path.join(out, 'Hemu-Sorani'))


if __name__ == '__main__':
    main()
