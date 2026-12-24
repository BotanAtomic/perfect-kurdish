#!/usr/bin/env python3
"""The owner's remarks on texts the engine wrote, kept and found again by meaning.

  owner_notes.py                     list the notes
Library: add(mode, meaning, ckb, note, run=None); near(qvec, mode, k=2) -> the notes whose text was
closest in meaning to a new one (same mode), so the engine shows them to the writer.
Notes live in data/owner-notes.jsonl (one JSON object per line: date, mode, meaning, ckb, note, run).
The note is kept word for word as the owner typed it (French, Soranî in Kurdish or Latin letters).
"""
import json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FILE = os.path.join(os.path.dirname(HERE), 'data', 'owner-notes.jsonl')
SEED = os.path.join(os.path.dirname(FILE), 'dialogue-feedback.jsonl')
# With the 768-dim index, 0.80 retained all 44 EN/FR paraphrase matches.
# At 0.70 even unrelated short sentences routinely received two owner notes.
FLOOR = 0.80


def load():
    rows = []
    for path in (SEED, FILE):
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                rows.extend(json.loads(line) for line in f if line.strip())
    return rows


def add(mode, meaning, ckb, note, run=None):
    row = {'date': time.strftime('%Y-%m-%d'), 'mode': mode, 'meaning': meaning.strip(), 'ckb': ckb.strip(),
           'note': note.strip(), 'run': run}
    with open(FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')
    return row


def _vectors(rows):
    from norm import corpora_dir
    import parallel_vec as pv
    cache = os.path.join(corpora_dir(), 'owner-notes-vec.json')
    vec = json.load(open(cache)) if os.path.exists(cache) else {}
    todo = list(dict.fromkeys(r['meaning'] for r in rows if r['meaning'] not in vec))
    if todo:
        vec.update(zip(todo, pv.embed(pv.client(), todo)))
        json.dump(vec, open(cache, 'w'))
    return vec


def near(qvec, mode, k=2):
    rows = [r for r in load() if r.get('mode') == mode]
    if not rows or qvec is None:
        return []
    vec = _vectors(rows)
    scored = sorted(((sum(a * b for a, b in zip(qvec, vec[r['meaning']])), i) for i, r in enumerate(rows)), reverse=True)
    return [rows[i] for s, i in scored[:k] if s >= FLOOR]


if __name__ == '__main__':
    for r in load():
        print(f"{r.get('date', 'sample')} [{r['mode']}] {r['meaning']} | {r['ckb']} | {r['note']}")
