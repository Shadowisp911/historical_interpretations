import sys, re, unicodedata
# build_allen.py murray.md edits.tsv book vol_id leaf_offset pages(spec "19:1,20:25,...") out.md diffs.md
mur_path, ed_path, book, vol, pages_spec, out, dout = sys.argv[1:8]
book=int(book)
mur={}
for line in open(mur_path, encoding='utf-8'):
    m=re.match(r'^`(\d+)` (.*) \^l\d+$', line.rstrip('\n'))
    if m: mur[int(m.group(1))]=m.group(2)
ed={}
for line in open(ed_path, encoding='utf-8'):
    if line.strip():
        n,t=line.rstrip('\n').split('\t',1); ed[int(n)]=t
pages=[tuple(map(int,p.split(':'))) for p in pages_spec.split(',')]  # (pdfpage, firstline)
def page_of(n):
    cur=None
    for pdf,first in pages:
        if n>=first: cur=pdf
    return cur
def letters(s):
    s=unicodedata.normalize('NFD',s)
    return ' '.join(''.join(c for c in w if unicodedata.category(c)[0]=='L').lower().replace('ς','σ') for w in s.split())
N=max(mur)
with open(out,'w',encoding='utf-8') as f:
    f.write('---\n')
    f.write(f'book: {book}\nlines: {N}\n')
    f.write('edition: "T. W. Allen (ed.), Homeri Opera III–IV, Oxford Classical Texts, 2nd ed., 1917–19"\n')
    f.write('checked: "Every line compared by eye with the scan of Allen\'s edition (Internet Archive), starting from the Perseus digital text of Murray 1919"\n')
    f.write('licence: "Greek text public domain; base digital text from Perseus (CC BY-SA 4.0)"\n')
    f.write('---\n\n')
    f.write(f'# Odyssey, Book {book}\n\n')
    f.write(f'Greek text of T. W. Allen\'s Oxford edition. The page markers link to Allen\'s printed page on the Internet Archive, where his footnotes on manuscript variants are. Lines where Allen differs from Murray\'s Loeb text are listed in [[Odyssey {book:02d} (Allen vs Murray)]].\n\n')
    f.write(f'Each line ends with a block id (for example `^l1`), so a translation note can link straight to a line with `[[Odyssey {book:02d} (Greek)#^l1]]`.\n\n')
    lastp=None
    for n in range(1,N+1):
        p=page_of(n)
        if p!=lastp:
            f.write(f'\n*[Allen p. {p-18}](https://archive.org/details/{vol}/page/n{p-1}/mode/1up)*\n\n'); lastp=p
        t=ed.get(n,mur[n])
        f.write(f'`{n}` {t} ^l{n}\n')
words=[];punct=[];nu=[]
def nonu(s): return ' '.join(w[:-1] if w.endswith('ν') and len(w)>2 else w for w in letters(s).split())
for n in sorted(ed):
    a,b=mur[n],ed[n]
    if a==b: continue
    if letters(a)==letters(b): punct.append(n)
    elif nonu(a)==nonu(b): nu.append(n)
    else: words.append(n)
with open(dout,'w',encoding='utf-8') as f:
    f.write(f'---\nbook: {book}\n---\n\n# Odyssey {book}: Allen vs Murray\n\n')
    f.write(f'Where T. W. Allen\'s Oxford text (used in [[Odyssey {book:02d} (Greek)]]) differs from A. T. Murray\'s 1919 Loeb text. Each pair shows Allen first, then Murray.\n\n')
    f.write(f'## Different words ({len(words)} lines)\n\nThese are real textual choices: a different word, word form or spelling.\n\n')
    for n in words: f.write(f'- **{n}** Allen: {ed[n]}  \n  Murray: {mur[n]}\n')
    f.write(f'\n## Final ν only ({len(nu)} lines)\n\nAllen often drops the "movable ν" that Murray prints at the end of a word (ἔπερσε for ἔπερσεν). It changes nothing in meaning.\n\n')
    f.write(', '.join(f'[[Odyssey {book:02d} (Greek)#^l{n}|{n}]]' for n in nu)+'\n')
    f.write(f'\n## Punctuation, accents and capitals only ({len(punct)} lines)\n\nAllen prints quotation marks around speeches, capitals at paragraph starts, diaeresis marks (ϊ, ϋ), and slightly different punctuation. The words are the same.\n\n')
    f.write(', '.join(f'[[Odyssey {book:02d} (Greek)#^l{n}|{n}]]' for n in punct)+'\n')
print(len(words), len(nu), len(punct))
