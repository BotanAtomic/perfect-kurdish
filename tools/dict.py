#!/usr/bin/env python3
"""Look a word up in VejinLex (lex.vejin.net, several Kurdish dictionaries). Usage: dict.py <word>
Prints the entries found. A dictionary confirms a word and its sense; it does not judge a sentence."""
import html,re,sys,urllib.parse,urllib.request
w=sys.argv[1]
req=urllib.request.Request('https://lex.vejin.net/ck/search?t='+urllib.parse.quote(w),headers={'User-Agent':'Mozilla/5.0'})
t=urllib.request.urlopen(req,timeout=25).read().decode('utf-8','ignore')
t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
m=re.search(r'(\d+)\s+ئەنجام(.*?)(?:ناوەندی ڤەژین|VejinBooks)',t)
print((m.group(1)+' result(s):'+m.group(2)).strip() if m else 'no result')
