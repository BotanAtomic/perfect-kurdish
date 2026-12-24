#!/usr/bin/env python3
"""Development experiments on fresh make_pair_bench.py or make_cordi_bench.py outputs.

  exp_methods.py <bench_dir> sample <name> [--k 5] [--pick top|cover] [--pool 30]
      one lean translation run -> <bench>/exp/<name>.json
  exp_methods.py <bench_dir> mbr <out> <name>...        consensus pick among stored runs (no model)
  exp_methods.py <bench_dir> judge <out> <name>...      Opus picks the best candidate per sentence
  exp_methods.py <bench_dir> attest <out> <name>        revise a run with corpus attestation of its words
  exp_methods.py <bench_dir> score <name>...            chrF++ of stored runs

pick=cover chooses the examples that together cover most words of the sentence (greedy), from the
best <pool> hits, instead of the top k.
"""
from pathlib import Path
import json, os, re, sqlite3, sys
from concurrent.futures import ThreadPoolExecutor

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B + '/tools')
sys.path.insert(0, B + '/evals')
import engine
import parallel as pm  # noqa: E402
from score_translation import chrf, chrf_stats, sentence_chrf  # noqa: E402
from norm import norm as _n, corpora_dir  # noqa: E402

D = str.maketrans('٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹', '01234567890123456789')
norm = lambda s: _n(s).translate(D)  # noqa: E731

if len(sys.argv) < 4:
    sys.exit(__doc__)
bench, cmd = sys.argv[1].rstrip('/'), sys.argv[2]
args = sys.argv[3:]
opt = lambda n, d=None: args[args.index(n) + 1] if n in args else d  # noqa: E731
items = json.load(open(bench + '/items.json'))
key = {x['id']: x for x in json.load(open(bench + '/key.json'))}
task_file = Path(bench, 'TASK.txt')
task = (task_file.read_text(encoding='utf-8').split('Write answers.json')[0].strip()
        if task_file.is_file() else 'Translate each English sentence into Central Kurdish (Soranî). Keep its id.')
os.makedirs(bench + '/exp', exist_ok=True)
ref = lambda i: norm(key[i].get('Standard') or key[i]['ref'])  # noqa: E731
refs = {norm(v) for x in key.values() for kk, v in x.items() if kk not in ('id', 'en') and isinstance(v, str)}
SCHEMA = {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "object", "properties": {
    "id": {"type": "integer"}, "ckb": {"type": "string"}}, "required": ["id", "ckb"], "additionalProperties": False}}},
    "required": ["items"], "additionalProperties": False}
SHOTS = ' Treat retrieved translations as examples of vocabulary and style. Return one translation per id.'


def load(name):
    return {a['id']: a['ckb'] for a in json.load(open(f'{bench}/exp/{name}.json'))}


def save(name, ans):
    json.dump([{'id': i, 'ckb': c} for i, c in ans.items()], open(f'{bench}/exp/{name}.json', 'w'), ensure_ascii=False, indent=1)
    return score(name, ans)


def score(name, ans):
    if set(ans) != set(key):
        raise ValueError('Answer IDs must match the benchmark exactly')
    ids = list(key)
    s = chrf([chrf_stats(norm(ans[i]), ref(i)) for i in ids])
    exact = sum(norm(ans[i]) == ref(i) for i in ids)
    print(f'{os.path.basename(bench):12} {name:28} chrF++ {s:5.1f}  exact {exact:3d}  n={len(ids)}', flush=True)
    return s


def ask(system, user):
    return engine.call('claude', 'opus', opt('--effort'), system, user, SCHEMA)


def batches(system, part):
    chunks = [items[i:i + 25] for i in range(0, len(items), 25)]
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(lambda ch: ask(system, '\n\n'.join(part(it) for it in ch)), chunks))
    return {a['id']: a['ckb'] for r in res for a in r}


def words(s):
    return {w for w in re.findall(r'[a-z0-9]+', s.lower()) if w not in pm.STOP}


def shots(k, pick, pool):
    excl = set()
    for s in json.load(open(bench + '/base/tools/.parallel-exclude.json')):
        excl.update((pm.key(s), pm.norm(s)))
    db = sqlite3.connect(f'file:{pm.DB}?mode=ro', uri=True, check_same_thread=False)
    idx, vecs = pm.meaning_index([it['en'] for it in items], True)
    out = {}
    if pick in ('xrank', 'xfuse'):
        if idx is None:
            sys.exit('Cross-language ranking requires a working embedding index.')
        # cross-lingual rerank: among the best <pool> pairs, prefer those whose Soranî side is closest in
        # meaning to the English sentence (drops misaligned pairs, ranks by what the Soranî really says)
        import parallel_vec as pv
        c = pv.client()
        pools = [[(en, ckb) for en, ckb, src in pm.search(db, it['en'], pool, None, frozenset(excl), idx, v) if norm(ckb) not in refs]
                 for it, v in zip(items, vecs)]
        flat = list(dict.fromkeys(ckb for p_ in pools for _, ckb in p_))
        cv = {}
        with ThreadPoolExecutor(8) as ex:
            for part, vs in zip([flat[i:i + 100] for i in range(0, len(flat), 100)],
                                ex.map(lambda part: pv.embed(c, part), [flat[i:i + 100] for i in range(0, len(flat), 100)])):
                cv.update(zip(part, vs))
        print('embedded Soranî sides:', len(flat), 'chars', sum(map(len, flat)), flush=True)
        dot = lambda a, b: sum(x * y for x, y in zip(a, b))  # noqa: E731
        for it, v, p_ in zip(items, vecs, pools):
            sim = sorted(range(len(p_)), key=lambda j: -dot(v, cv[p_[j][1]]))
            if pick == 'xfuse':  # reciprocal-rank fusion of the base order and the cross-lingual order
                pos = {j: r for r, j in enumerate(sim)}
                sim = sorted(range(len(p_)), key=lambda j: -(1 / (20 + j) + 1 / (20 + pos[j])))
            out[it['id']] = [p_[j] for j in sim[:k]]
        return out
    for it, v in zip(items, vecs):
        hits = [(en, ckb) for en, ckb, src in pm.search(db, it['en'], pool if pick == 'cover' else k, None, frozenset(excl), idx, v)
                if norm(ckb) not in refs]
        if pick == 'cover':
            need, chosen, rest = words(it['en']), [], list(hits)
            while rest and len(chosen) < k:
                # most new words covered; ties go to the better rank
                best = max(range(len(rest)), key=lambda j: (len(need & words(rest[j][0])), -j))
                if not need & words(rest[best][0]):
                    best = 0
                need -= words(rest[best][0])
                chosen.append(rest.pop(best))
            hits = chosen
        out[it['id']] = hits[:k]
    return out


if cmd == 'sample':
    k, pick, pool = int(opt('--k', 5)), opt('--pick', 'top'), int(opt('--pool', 30))
    sh = shots(k, pick, pool)
    mono, extra = {}, ''
    if opt('--mono'):  # Soranî passages close in meaning to the English sentence (not translations of it)
        import sorani_vec as sv
        ix = sv.Index()
        ref_lines = [r for r in refs if r.count(' ') >= 2]
        for it in items:
            hits = [t for _, _, _, t in ix.search(it['en'], 20) if not any(r in norm(t) for r in ref_lines)]
            mono[it['id']] = [' / '.join(t.split('\n'))[:300] for t in hits[:int(opt('--mono'))]]
        extra = ' Related passages are style references only.'
    save(args[0], batches(task + SHOTS + extra, lambda it: f"## id {it['id']}: {it['en']}\n" + '\n'.join(f'  {en} => {ckb}' for en, ckb in sh[it['id']])
                          + ''.join(f'\n  [Soranî text] {t}' for t in mono.get(it['id'], []))))

elif cmd == 'mbr':
    runs = [load(n) for n in args[1:]]
    ans = {}
    for it in items:
        c = [norm(r[it['id']]) for r in runs if it['id'] in r]
        raw = [r[it['id']] for r in runs if it['id'] in r]
        # the candidate closest on average to the others; ties go to the first run
        best = max(range(len(c)), key=lambda j: (sum(sentence_chrf(c[j], o) for n_, o in enumerate(c) if n_ != j), -j))
        ans[it['id']] = raw[best]
    save(args[0], ans)

elif cmd == 'judge':
    runs = [load(n) for n in args[1:]]
    sh = shots(5, 'top', 30)

    def part(it):
        seen, cands = set(), []
        for r in runs:
            if r.get(it['id']) and norm(r[it['id']]) not in seen:
                seen.add(norm(r[it['id']]))
                cands.append(r[it['id']])
        return (f"## id {it['id']}: {it['en']}\n" + '\n'.join(f'  {en} => {ckb}' for en, ckb in sh[it['id']])
                + '\n  candidates:\n' + '\n'.join(f'   - {c}' for c in cands))
    save(args[0], batches(task + ' Choose the most accurate, idiomatic candidate. Correct it if necessary.', part))

elif cmd == 'attest':
    draft = load(args[1])
    db = sqlite3.connect(f'file:{corpora_dir()}/sorani.db?mode=ro', uri=True)
    db.execute('create virtual table temp.tv using fts5vocab(main, t, row)')
    count = lambda w: (db.execute('select doc from temp.tv where term = ?', (w,)).fetchone() or (0,))[0]  # noqa: E731
    cache = {}

    def report(text):
        ws = re.findall(r'[؀-ۿ]+', _n(text))
        rare = []
        for w in dict.fromkeys(ws):
            if w not in cache:
                cache[w] = count(w)
            if cache[w] < 20:
                rare.append(f'«{w}» {cache[w]}')
        return ', '.join(rare)
    rep = {i: report(t) for i, t in draft.items()}
    print('sentences with a rare word:', sum(bool(v) for v in rep.values()), flush=True)
    sh = shots(5, 'top', 30)
    save(args[0], batches(task + SHOTS + ' Check rare draft words against context. Frequency alone cannot establish an error.',
                          lambda it: f"## id {it['id']}: {it['en']}\n" + '\n'.join(f'  {en} => {ckb}' for en, ckb in sh[it['id']])
                          + f"\n  draft: {draft.get(it['id'], '')}" + (f"\n  rare words: {rep[it['id']]}" if rep.get(it['id']) else '')))

elif cmd == 'bt':
    # blind back-translation, then a revision that sees where the meaning drifted
    draft = load(args[1])
    BT = {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "object", "properties": {
        "id": {"type": "integer"}, "en": {"type": "string"}}, "required": ["id", "en"], "additionalProperties": False}}},
        "required": ["items"], "additionalProperties": False}

    def back(chunk):
        source = '\n'.join(f"id {it['id']}: {draft[it['id']]}" for it in chunk)
        return engine.call('claude', 'opus', None, 'Translate each draft literally into English, preserving id.', source, BT)
    with ThreadPoolExecutor(4) as ex:
        bt = {a['id']: a['en'] for r in ex.map(back, [items[i:i + 25] for i in range(0, len(items), 25)]) for a in r}
    json.dump(bt, open(f'{bench}/exp/{args[0]}.bt.json', 'w'), ensure_ascii=False, indent=1)
    sh = shots(5, 'top', 30)
    save(args[0], batches(task + SHOTS + ' Use the English back-translation to detect and correct any change of meaning.',
                          lambda it: f"## id {it['id']}: {it['en']}\n" + '\n'.join(f'  {en} => {ckb}' for en, ckb in sh[it['id']])
                          + f"\n  draft: {draft.get(it['id'], '')}\n  back-translation of the draft: {bt.get(it['id'], '')}"))

elif cmd == 'score':
    for n in args:
        score(n, load(n))

else:
    sys.exit(__doc__)
