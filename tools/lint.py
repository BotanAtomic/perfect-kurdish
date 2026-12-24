#!/usr/bin/env python3
"""Mechanical checks for Soranî text. Usage: lint.py <file.jsonl> (field "ckb"),
lint.py --text "...", or lint.py --answers <answers.json> (array of {"id", "final"})
Finds what a machine can find for sure; wording quality is not judged here."""
import json,re,sys
CHECKS=[
 (re.compile('[يكةىؤإأآ]'),'Arabic letter (use ی ک ە; never ي ك ة ى)'),
 (re.compile('[صضطظثذ]'),'letter outside the Soranî alphabet (Arabic spelling kept)'),
 (re.compile('[0-9]'),'Western digit (Soranî text uses ٠١٢٣٤٥٦٧٨٩)'),
 (re.compile('[۰-۹]'),'Persian digit (use ٠١٢٣٤٥٦٧٨٩)'),
 (re.compile('‌'),'zero-width non-joiner (old spelling of ە)'),
 (re.compile('[ً-ْ]'),'Arabic vowel mark'),
 (re.compile('  +'),'double space'),
]
# word -> replacement decided by the owner or kept from a review (see data/corrections.jsonl)
# The listing term stays fixed in dialogue too, including inflected forms.
LISTING={'ئیعلان':'ڕیکلام','ڕێکلام':'ڕیکلام'}
BANNED={'وەسف':'ڕوونکردنەوە','قبوڵ':'پەسەند','شوقە':'ئەپارتمان','ئۆفلاین':'ئینتەرنێتت نییە','هەڵبژاردە':'بژاردە','ئاکسسوارات':'ئاکسسوار'}
# phrases that are always wrong in hemû text
PHRASES={'هەوڵ بدەوە':'«هەوڵ بدەرەوە» (the app\'s retry phrase)','ئەپی هەموو':'the brand is written «hemû» in Latin letters, never «هەموو»',
 'لە هەموو دا':'the brand is written «hemû» in Latin letters'}
def lint(t):
    s=re.sub(r'\{\{.*?\}\}|hemû|https?://\S+','¤',t)
    kurdish=re.search('[\u0600-\u06ff]',re.sub('[\u0660-\u0669]','',s))
    out=[m for rx,m in CHECKS if rx.search(s) and (kurdish or 'digit' not in m)]
    out+=[f'listing term: «{b}» → «{g}»' for b,g in LISTING.items() if b in s]
    out+=[f'decided word: «{b}» → «{g}»' for b,g in BANNED.items() if b in s]
    out+=[f'«{b}»: {g}' for b,g in PHRASES.items() if b in s]
    return out
if __name__=='__main__':
    if sys.argv[1]=='--text':
        print(lint(sys.argv[2]) or 'ok'); sys.exit()
    if sys.argv[1]=='--answers':
        bad=[(a.get('id'),m) for a in json.load(open(sys.argv[2])) for m in lint(a.get('final') or '')]
        for i,m in bad: print(f'{i}\t{m}')
        print(f'{len(bad)} finding(s)' if bad else 'ok'); sys.exit()
    n=0
    for line in open(sys.argv[1]):
        r=json.loads(line); t=r.get('ckb') or ''
        for m in lint(t):
            n+=1; print(f"{r.get('key')}\t{m}\t{t[:70]}")
    print(n,'finding(s)',file=sys.stderr)
