import json,random,sys,urllib.request,os
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
URL='http://127.0.0.1:8091/v1/chat/completions'
SYS='تۆ یاریدەدەرێکی زیرەک و بەتوانایت کە بە کوردیی سۆرانیی ستاندارد و ڕوون وەڵام دەدەیتەوە.'
def ask(user,max_tokens=300,temp=0.2):
    body={'messages':[{'role':'system','content':SYS},{'role':'user','content':user}],'max_tokens':max_tokens,'temperature':temp,'chat_template_kwargs':{'enable_thinking':False}}
    r=urllib.request.urlopen(urllib.request.Request(URL,json.dumps(body).encode(),{'content-type':'application/json'}),timeout=180)
    return json.load(r)['choices'][0]['message']['content'].strip()
P='ئەم دەقە لە ئەپێکی کڕین و فرۆشتندا بەکاردێت (واتاکەی بە ئینگلیزی: "{en}"). ئەگەر هەڵەی تێدایە یان سروشتی نییە، ڕاستی بکەرەوە؛ ئەگەر باشە، وەک خۆی بینووسەوە. تەنها دەقەکە بنووسە، بێ ڕوونکردنەوە.\n\nدەق: {t}'
random.seed(11)
cor=[json.loads(l) for l in open(B+'data/corrections.jsonl')]
changed=[c for c in cor if c['decision']=='kept' and len(c['before'])<70 and '{{' not in c['before']]
rows=[json.loads(l) for l in open(B+'data/app-sorani.jsonl')]
same=[r for r in rows if r['status']=='reviewed' and r['review']['verdict']=='kept as is' and 12<len(r['ckb'])<70 and '{{' not in r['ckb'] and not r['key'].startswith('taxonomy')]
out=[]
for c in random.sample(changed,25):
    a=ask(P.format(en=c['en'],t=c['before']))
    out.append({'set':'mazdak_changed','key':c['key'],'en':c['en'],'input':c['before'],'mazdak':c['final'],'model':a})
for r in random.sample(same,25):
    a=ask(P.format(en=r['en'],t=r['ckb']))
    out.append({'set':'mazdak_kept','key':r['key'],'en':r['en'],'input':r['ckb'],'mazdak':r['ckb'],'model':a})
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
n=lambda s:' '.join(s.replace('‌','').split()).strip('.«» ')
ch=[o for o in out if o['set']=='mazdak_changed']; kp=[o for o in out if o['set']=='mazdak_kept']
print('mazdak changed (25): model left unchanged',sum(n(o['model'])==n(o['input']) for o in ch),'| model = mazdak final',sum(n(o['model'])==n(o['mazdak']) for o in ch))
print('mazdak kept (25): model left unchanged',sum(n(o['model'])==n(o['input']) for o in kp))
