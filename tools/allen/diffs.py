import json, sys, re, unicodedata, difflib
r=json.load(open('/tmp/scripts/last.json'))
APOS="ʼ’᾽'᾿`΄"
def toks(s):
    s=unicodedata.normalize('NFC',s)
    for a in APOS: s=s.replace(a,'’')
    s=re.sub(r'[“”"«»]','',s).replace(';',';')
    s=re.sub(r'\s+\d+\s*$','',s)
    return re.findall(r"[^\s,.·;:’]+’?|[,.·;:]", s)
lo,hi=int(sys.argv[1]),int(sys.argv[2])
for x in r:
    if not lo<=x['n']<=hi: continue
    if x['ocr'] is None: print(x['n'],'UNMATCHED |',x['murray']); continue
    a,b=toks(x['murray']),toks(x['ocr'])
    sm=difflib.SequenceMatcher(None,a,b); ops=[]
    for t,i1,i2,j1,j2 in sm.get_opcodes():
        if t!='equal': ops.append(f"{' '.join(a[i1:i2]) or '∅'}→{' '.join(b[j1:j2]) or '∅'}")
    if ops: print(x['n'],' ; '.join(ops))
