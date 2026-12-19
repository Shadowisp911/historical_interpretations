import re, html, sys, os
D='/home/user/historical_interpretations/historical_notes/Greek/Odyssey'
books=[]
for n in range(1,25):
    num=open(f'{D}/Odyssey {n:02d} (English).md').read().splitlines()
    ids=[re.match(r'^`([0-9a-z]+)`',l).group(1) for l in num if re.match(r'^`[0-9a-z]+`',l)]
    rd=open(f'{D}/Odyssey {n:02d} (English, reading).md').read()
    body=rd.split('\n',)  # lines
    i=[k for k,l in enumerate(body) if l.startswith('*Reading')][0]
    body=body[i+1:]
    paras=[];cur=[]
    for l in body:
        l=l.rstrip()
        if not l.strip():
            if cur: paras.append(cur); cur=[]
        else: cur.append(l)
    if cur: paras.append(cur)
    k=0; out=[]
    for p in paras:
        ls=[]
        for l in p:
            t=html.escape(l.strip())
            idn=ids[k]; k+=1
            mark=f'<span class="n">{idn}</span>' if idn.isdigit() and int(idn)%10==0 else ''
            ls.append(f'<div class="l">{mark}{t}</div>')
        out.append('<div class="p">'+''.join(ls)+'</div>')
    assert k==len(ids),(n,k,len(ids))
    books.append((n,''.join(out)))
roman='I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV'.split()
css='''
@font-face{font-family:G;src:url("file:///tmp/fonts/EBGaramond%255Bwght%255D.ttf");font-style:normal;font-weight:400 800}
@font-face{font-family:G;src:url("file:///tmp/fonts/EBGaramond-Italic%255Bwght%255D.ttf");font-style:italic;font-weight:400 800}
@page{size:Letter;margin:0.8in 0.9in 0.85in 0.7in;
}

body{padding-left:3em;font-family:G,serif;font-size:11.5pt;line-height:1.38;color:#111}
.title{page-break-after:always;text-align:center;padding-top:2.2in;margin-left:-3em}
.title h1{font-size:40pt;font-weight:500;letter-spacing:.08em;margin:0}
.title .by{font-size:15pt;margin-top:.15in;font-style:italic}
.title .tr{font-size:12pt;margin-top:1.6in;line-height:1.6}
.note{page-break-after:always;max-width:5in;margin:1.2in auto 0;font-size:11.5pt}
.note h2{font-weight:500;font-size:15pt;text-align:center;letter-spacing:.05em}
.book{page-break-before:always}
.book h2{text-align:center;font-weight:500;font-size:17pt;letter-spacing:.12em;margin:.4in 0 .35in}
.p{margin-bottom:.62em}
.l{position:relative;padding-left:1.4em;text-indent:-1.4em;break-inside:avoid}
.n{position:absolute;left:-2.4em;width:2.6em;text-align:right;text-indent:0;font-size:8.5pt;color:#777;top:.25em}
.l .n{left:-3.2em}
'''
note='''<div class="note"><h2>About this translation</h2>
<p>This is a plain English translation of Homer’s <i>Odyssey</i>, made line by line from the Greek text edited by T. W. Allen (Oxford Classical Texts, 1917&ndash;19). Each line of English stands for one line of Greek, and the small numbers in the margin mark every tenth line, so any passage can be found again in the Greek.</p>
<p>The aim is to give what the Greek says in natural English, without notes or commentary. Greek forms of names are used (Odysseus, Athena), and Homer’s repeated epithets, such as &ldquo;grey-eyed Athena&rdquo; and &ldquo;rosy-fingered Dawn&rdquo;, are kept because they are part of how the poem was made.</p>
<p>The breaks between paragraphs follow the paragraph and speech breaks in Allen’s Greek.</p></div>'''
h=['<!DOCTYPE html><html><head><meta charset="utf-8"><title>The Odyssey</title><style>'+css+'</style></head><body>',
'<div class="title"><h1>THE ODYSSEY</h1><div class="by">Homer</div><div class="tr">A plain English translation<br>from the Greek text of T. W. Allen</div></div>',note]
for n,b in books:
    h.append(f'<div class="book"><h2>BOOK {roman[n-1]}</h2>{b}</div>')
h.append('</body></html>')
open('/tmp/print/odyssey.html','w').write('\n'.join(h))
print('ok')
