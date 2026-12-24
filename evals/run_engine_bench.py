#!/usr/bin/env python3
"""Run the current engine on fresh make_pair_bench.py or make_cordi_bench.py development sets."""
import argparse
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import engine
import parallel

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('chunks', type=Path, nargs='+')
parser.add_argument('--run', default='engine')
parser.add_argument('--engine', choices=('claude', 'codex'), default='claude')
parser.add_argument('--mode', choices=('written', 'dialogue'))
args = parser.parse_args()
os.environ['SORANI_WRITTEN_EXAMPLES'] = '0'

# Exclusion lists are process-local. Do not share one list across concurrent chunks.
for ch in args.chunks:
    excluded = ch / 'base/tools/.parallel-exclude.json'
    if not excluded.is_file():
        parser.error(f'Missing retrieval exclusions at {excluded}')
    parallel.EXCL_FILE = str(excluded)
    mode = args.mode or ('written' if ch.name.startswith(('flores', 'tico')) else 'dialogue')
    instructions = ch / 'TASK.txt'
    items = json.loads((ch / 'items.json').read_text(encoding='utf-8'))
    task = {'op': 'write', 'mode': mode, 'annotate': False,
            'context': instructions.read_text(encoding='utf-8') if instructions.is_file() else '',
            'items': [{'key': str(it['id']), 'en': it['en']} for it in items]}
    res = engine.run_task(task, args.engine)
    if res.get('status') != 'ok':
        sys.exit(res.get('reason') or 'Engine run failed')
    answers = [{'id': int(x['key']), 'ckb': x['ckb']} for x in res['items'] if x.get('ckb')]
    if sorted(x['id'] for x in answers) != sorted(it['id'] for it in items):
        sys.exit('Incomplete engine output')
    d = ch / f'run-{args.run}'
    d.mkdir(exist_ok=True)
    meta = {k: res.get(k) for k in ('status', 'seconds', 'calls', 'degraded', 'engine', 'model')}
    meta['mode'] = mode
    (d / 'answers.json').write_text(json.dumps(answers, ensure_ascii=False, indent=1), encoding='utf-8')
    (d / 'meta.json').write_text(json.dumps(meta, indent=1), encoding='utf-8')
    print(ch.name, meta, flush=True)
