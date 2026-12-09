#!/usr/bin/env python3
"""Show how a word or phrase is really used. Usage: find.py "<text>" [max]
Searches the reviewed app strings, the corrections and the sentence corpus."""
import json,os,sys
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
q=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 12
hits=[r for r in map(json.loads,open(B+'/data/app-sorani.jsonl')) if q in (r.get('ckb') or '')]
print(f'# app strings: {len(hits)}')
for r in hits[:n]: print(f"  {r['key']} [{r['status']}] {r['ckb']}  <- {r['en']}")
hits=[r for r in map(json.loads,open(B+'/data/corrections.jsonl')) if q in r['before'] or q in r['final'] or q in r['reviewer_proposal']]
print(f'# corrections: {len(hits)}')
for r in hits[:n]: print(f"  {r['key']} ({r['decision']}) {r['before']} -> {r['final']} | {r['reviewer_reason'][:140]}")
hits=[l.strip() for l in open(B+'/corpora/common-voice-ckb.txt') if q in l]
print(f'# corpus sentences: {len(hits)}')
for l in hits[:n]: print('  '+l)
