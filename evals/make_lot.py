#!/usr/bin/env python3
"""Large multi-domain translation lot, split into chunks of 100 for parallel runs.

Usage: make_lot.py <out_dir> <seed> [--tatoeba N] [--flores N] [--tico N] [--cordi N]
                   [--avoid key.json ...]
Domains: tatoeba (everyday, sentences absent from sorani.db), flores (FLORES-200 devtest,
news/encyclopedia), tico (TICO-19 health texts, professional), cordi (film lines, standard
spoken reference). Items already used in any --avoid key are skipped.
Writes key-<domain>.json, <domain>-NN/items.json + TASK.txt, and base/ (a copy of the base:
meaning search locked off the app and the parallel collection, film reference lines blocked
in semantic.py and corpus.py, and every lot item, all of FLORES devtest and all of TICO-19
hidden from the translation memory).
"""
import csv, json, os, random, sqlite3, subprocess, sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, B + '/tools')
from norm import norm, corpora_dir  # noqa: E402
from parallel import modern, good  # noqa: E402

out, seed = os.path.abspath(sys.argv[1]), int(sys.argv[2])
a = sys.argv[3:]


def opt(name, default=0):
    return int(a[a.index(name) + 1]) if name in a else default


avoid = set()
if '--avoid' in a:
    for f in a[a.index('--avoid') + 1:]:
        if f.startswith('--'):
            break
        avoid |= {k['en'] for k in json.load(open(f))}
D = corpora_dir() + '/downloads-2026-12-10/'
V = ('Standard', 'Silêmanî', 'Hewlêr', 'Mehabad', 'Sine')
TASK = {
    'tatoeba': "Translation test: everyday sentences. items.json holds English sentences ({\"id\", \"en\"}). Translate each into natural standard Soranî (Central Kurdish), the way a Kurdish speaker would say or write it in everyday life: correct and natural, not a word-for-word calque, not literary. Kurdish letters only (ک ی ە).",
    'flores': "Translation test: written text. items.json holds English sentences from news and encyclopedia articles ({\"id\", \"en\"}). Translate each into standard written Soranî (Central Kurdish) as a good Kurdish newspaper or encyclopedia would: correct, natural, faithful, not a word-for-word calque. Kurdish letters only (ک ی ە); write foreign names as Kurdish media usually do.",
    'tico': "Translation test: health texts. items.json holds English sentences from health information and doctor-patient conversations ({\"id\", \"en\"}). Translate each into standard Soranî (Central Kurdish) as a professional health translator would: correct, clear, natural, faithful, not a word-for-word calque. Kurdish letters only (ک ی ە).",
    'cordi': "Translation test: film dialogue. items.json holds English lines from Kurdish films and series ({\"id\", \"en\"}). Translate each line into Soranî (Central Kurdish) as a character would really say it in a film: natural spoken standard Soranî, the way people talk, not literary, not bureaucratic, not a word-for-word calque. Use standard spoken forms rather than the marked speech of one city. Everyday words people really use in speech are fine here, including common loanwords; the app's house rules about Arabic loanwords and interface style do not apply to this test. Kurdish letters only (ک ی ە).",
}
random.seed(seed)
keys, hidden = {}, []

n = opt('--tatoeba')
if n:
    pairs = [(p['en'], p['ckb']) for p in map(json.loads, open(D + 'tatoeba/ckb-eng-pairs.jsonl'))]
    random.shuffle(pairs)
    db = sqlite3.connect(f'file:{corpora_dir()}/sorani.db?mode=ro', uri=True)
    pick, seen = [], set()
    for en, ckb in pairs:
        w = norm(ckb).replace('"', ' ').split()
        if len(w) < 3 or ckb in seen or en in avoid:
            continue
        if db.execute('select 1 from t where t match ? limit 1', ('"' + ' '.join(w) + '"',)).fetchone():
            continue
        seen.add(ckb)
        pick.append((en, ckb))
        if len(pick) == n:
            break
    keys['tatoeba'] = [{'id': i, 'en': en, 'ref': ckb} for i, (en, ckb) in enumerate(pick, 1)]
    hidden += [x for p in pick for x in p]

n = opt('--flores')
if n:
    F = D + 'flores200/flores200_dataset/devtest/'
    pairs = list(zip(open(F + 'eng_Latn.devtest').read().splitlines(), open(F + 'ckb_Arab.devtest').read().splitlines()))
    pick = random.sample([p for p in pairs if p[0] not in avoid], n)
    keys['flores'] = [{'id': i, 'en': en, 'ref': ckb} for i, (en, ckb) in enumerate(pick, 1)]
    hidden += [x for p in pairs for x in p]

n = opt('--tico')
if n:
    F = D + 'opus-tico-19/tico-19.ckb-en.'
    pairs = [(en, modern(ckb)) for en, ckb in zip(open(F + 'en').read().splitlines(), open(F + 'ckb').read().splitlines())]
    hidden += [x for p in pairs for x in p]
    ok = list(dict.fromkeys(p for p in pairs if good(*p) and len(p[0].split()) >= 4 and p[0] not in avoid))
    pick = random.sample(ok, n)
    keys['tico'] = [{'id': i, 'en': en, 'ref': ckb} for i, (en, ckb) in enumerate(pick, 1)]

n = opt('--cordi')
if n:
    rows = list(csv.DictReader(open(corpora_dir() + '/catalogue-2026-12-09/originaux/CORDI-alignements-300.tsv'), delimiter='\t'))
    left = [r for r in rows if r['English'] not in avoid]
    pick = random.sample(left, min(n, len(left)))
    keys['cordi'] = [{'id': i, 'en': r['English'], **{v: r[v] for v in V}} for i, r in enumerate(pick, 1)]
    hidden += [r[v] for r in pick for v in ('English',) + V]

# Base: the film bench builder already blocks every film reference line in both search tools.
tmp = out + '/.cordi-base'
subprocess.run([sys.executable, '-I', B + '/evals/make_cordi_bench.py', tmp, '1', '1'], check=True, stdout=subprocess.DEVNULL)
if os.path.exists(out + '/base'):
    import shutil
    shutil.rmtree(out + '/base')
os.makedirs(out, exist_ok=True)
os.rename(tmp + '/base', out + '/base')
import shutil
shutil.rmtree(tmp)
json.dump(hidden, open(out + '/base/tools/.parallel-exclude.json', 'w'), ensure_ascii=False)
for dom, key in keys.items():
    json.dump(key, open(f'{out}/key-{dom}.json', 'w'), ensure_ascii=False, indent=1)
    for c in range(0, len(key), 100):
        d = f'{out}/{dom}-{c // 100 + 1:02d}'
        os.makedirs(d, exist_ok=True)
        json.dump([{'id': k['id'], 'en': k['en']} for k in key[c:c + 100]], open(d + '/items.json', 'w'), ensure_ascii=False, indent=1)
        open(d + '/TASK.txt', 'w').write(TASK[dom] + '\n\nWrite answers.json: a JSON array with one object {"id": <id>, "ckb": "<your Soranî text>"} per item.\n')
    print(dom, len(key), 'items')
print(len(hidden), 'strings hidden from the memory')
