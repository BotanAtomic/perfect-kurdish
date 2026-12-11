#!/usr/bin/env python3
"""Run tools/engine.py on bench chunks: run_engine_bench.py <chunk_dir>... [--run engine] [--engine claude] [--method agent|fast]
Mode per chunk name: flores/tico -> written, tatoeba/cordi -> dialogue. Context = the chunk's TASK.txt.
Writes <chunk>/run-<run>/answers.json ([{"id", "ckb"}]) and meta.json (seconds, cost, calls)."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import engine  # noqa: E402

args = sys.argv[1:]
run = args[args.index('--run') + 1] if '--run' in args else 'engine'
eng = args[args.index('--engine') + 1] if '--engine' in args else 'claude'
method = args[args.index('--method') + 1] if '--method' in args else 'agent'
chunks = [a for a in args if os.path.isdir(a)]


def one(ch):
    name = os.path.basename(ch.rstrip('/'))
    mode = 'written' if name.startswith(('flores', 'tico')) else 'dialogue'
    items = json.load(open(os.path.join(ch, 'items.json')))
    task = {'op': 'write', 'mode': mode, 'context': open(os.path.join(ch, 'TASK.txt')).read(),
            'items': [{'key': str(it['id']), 'en': it['en']} for it in items]}
    res = engine.run_task(task, eng, method=method)
    d = os.path.join(ch, f'run-{run}')
    os.makedirs(d, exist_ok=True)
    json.dump([{'id': int(x['key']), 'ckb': x['ckb']} for x in res.get('items', []) if x.get('ckb')],
              open(os.path.join(d, 'answers.json'), 'w'), ensure_ascii=False, indent=1)
    meta = {k: res.get(k) for k in ('status', 'reason', 'seconds', 'cost_usd', 'calls', 'degraded', 'model', 'method')}
    json.dump(meta, open(os.path.join(d, 'meta.json'), 'w'), indent=1)
    return name, meta


with ThreadPoolExecutor(len(chunks)) as ex:
    for name, meta in ex.map(one, chunks):
        print(name, meta, flush=True)
