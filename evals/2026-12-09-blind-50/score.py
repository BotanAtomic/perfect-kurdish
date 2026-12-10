import json,sys,os
S=os.path.dirname(os.path.abspath(__file__))
key={k['id']:k for k in json.load(open(S+'/key.json'))}
n=lambda s:' '.join((s or '').replace('‌','').split()).strip().rstrip('.')
def score(path,show=False):
    a={x['id']:x for x in json.load(open(path))}
    ch=[k for k in key.values() if k['set']=='mazdak_changed']; kp=[k for k in key.values() if k['set']=='mazdak_kept']
    det=[k for k in ch if n(a[k['id']]['final'])!=n(k['input'])]
    same=[k for k in det if n(a[k['id']]['final'])==n(k['mazdak'])]
    fa=[k for k in kp if n(a[k['id']]['final'])!=n(k['input'])]
    print(f"{os.path.basename(path):28} detected {len(det)}/25 | identical to mazdak {len(same)}/25 | false alarms {len(fa)}/25")
    if show:
        for k in ch:
            x=a[k['id']]; tag='SAME' if k in same else ('DIFF' if k in det else 'MISS')
            print(f"  [{tag}] {k['input']} | maz: {k['mazdak']} | model: {x['final']} | {x.get('why','')[:90]}")
        for k in fa:
            x=a[k['id']]; print(f"  [FALSE?] {k['input']} -> {x['final']} | {x.get('why','')[:110]}")
for p in sys.argv[1:]:
    score(p, show=p.endswith('fable.json'))
