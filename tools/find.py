#!/usr/bin/env python3
"""Show how a word or phrase is really used. Usage: find.py "<text>" [max]
Searches the app strings, the corrections and the sentence corpus. Latin text
(e.g. English "counter offer") is matched against the English source strings."""
import json,os,sys
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
q=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 12
latin=not any('\u0600'<=c<='\u06ff' for c in q)
ql=q.lower()
hits=[r for r in map(json.loads,open(B+'/data/app-sorani.jsonl')) if (ql in (r.get('en') or '').lower() if latin else q in (r.get('ckb') or ''))]
print(f'# app strings: {len(hits)}')
for r in hits[:n]: print(f"  {r['key']} [{r['status']}] {r['ckb']}  <- {r['en']}")
hits=[r for r in map(json.loads,open(B+'/data/corrections.jsonl')) if (ql in r['en'].lower() if latin else (q in r['before'] or q in r['final'] or q in r['reviewer_proposal']))]
print(f'# corrections: {len(hits)}')
for r in hits[:n]: print(f"  {r['key']} ({r['decision']}) {r['before']} -> {r['final']} | {r['reviewer_reason'][:140]}")
hits=[l.strip() for l in open(B+'/corpora/common-voice-ckb.txt') if q in l]
print(f'# corpus sentences: {len(hits)}')
for l in hits[:n]: print('  '+l)
