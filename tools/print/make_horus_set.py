"""Printable English-only Contendings of Horus and Set: writes /tmp/print/horus_set.html (render with render_horus_set.js)."""
import html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'gardiner'))
from build import english, VAULT  # noqa: E402


def smart(t):
    t = re.sub(r'(^|[\s(\[—])"', '\\1\u201c', t)
    t = re.sub(r"(^|[\s(\[—])'", '\\1\u2018', t)
    t = t.replace('"', '\u201d').replace("'", '\u2019')
    return t


def inline(t):
    return html.escape(smart(t), quote=False)


def key_rows():
    rows = []
    for line in open(os.path.join(VAULT, '00 Name key.md'), encoding='utf-8'):
        if line.startswith('| ') and not line.startswith('| Egyptian') and not line.startswith('| ---'):
            c = [x.strip() for x in line.strip().strip('|').split('|')]
            rows.append((c[0], c[1], c[3]))
    return rows


css = '''
@font-face{font-family:G;src:url("file:///tmp/fonts/EBGaramond%5Bwght%5D.ttf");font-style:normal;font-weight:400 800}
@font-face{font-family:G;src:url("file:///tmp/fonts/EBGaramond-Italic%5Bwght%5D.ttf");font-style:italic;font-weight:400 800}
@page{size:Letter;margin:0.85in 0.95in 0.9in 0.95in}
body{font-family:G,serif;font-size:11.5pt;line-height:1.4;color:#111}
.title{page-break-after:always;text-align:center;padding-top:2.2in}
.title h1{font-size:38pt;font-weight:500;letter-spacing:.08em;margin:0}
.title .by{font-size:15pt;margin-top:.15in;font-style:italic}
.title .tr{font-size:12pt;margin-top:1.6in;line-height:1.6}
.note{page-break-after:always;max-width:5in;margin:1in auto 0}
.note h2,.key h2{font-weight:500;font-size:15pt;text-align:center;letter-spacing:.05em}
.key{page-break-after:always}
.key p{max-width:5.4in;margin:0 auto 1em}
.cols{column-count:2;column-gap:.4in;font-size:9.5pt;line-height:1.3}
.kr{break-inside:avoid;padding-left:1em;text-indent:-1em}
.kr b{font-weight:600}
.story h2{text-align:center;font-weight:500;font-size:20pt;letter-spacing:.06em;margin:.5in 0 .4in}
.story{page-break-before:always}
.ch h3{text-align:center;font-weight:500;font-size:13pt;letter-spacing:.1em;margin:1.4em 0 .6em;break-after:avoid}
p{margin:0;text-indent:1.4em;text-align:justify;hyphens:auto}
h3+p{text-indent:0}
.s{margin:.5em 0 .6em 2.4em;break-inside:avoid;position:relative}
.l{padding-left:1.4em;text-indent:-1.4em}
.n{position:absolute;left:-2.4em;width:1.8em;text-align:right;text-indent:0;font-size:8.5pt;color:#777;padding-top:.25em}
'''
note = '''<div class="note"><h2>About this translation</h2>
<p>This is a plain English translation of <i>The Contendings of Horus and Set</i>, an Egyptian story written in Late Egyptian on Papyrus Chester Beatty I, copied at Thebes in the reign of Ramesses V, about 1150 BC. It was made from the Egyptian text as edited by Alan Gardiner (<i>Late-Egyptian Stories</i>, Brussels, 1932), using Lutz Popko’s transliteration for the Thesaurus Linguae Aegyptiae.</p>
<p>The aim is to give what the Egyptian says in natural English, without notes or commentary. The papyrus runs on without breaks; the section headings are added for the reader. Square brackets mark words lost in gaps in the papyrus and restored by editors, and (?) marks a word whose meaning is uncertain.</p>
<p>Names are given in a simple spelling of their Egyptian form (Heru, Set, Aset, Wesir). The key that follows lists them with the familiar Greek forms found in most books (Horus, Seth, Isis, Osiris).</p></div>'''


def main():
    t = 'The Contendings of Horus and Set'
    h = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>' + t + '</title><style>' + css + '.kr i{color:#555}</style></head><body>',
         '<div class="title"><h1>THE CONTENDINGS<br>OF HORUS AND SET</h1><div class="by">from Papyrus Chester Beatty I</div>'
         '<div class="tr">A plain English translation<br>from the Late Egyptian text edited by Alan Gardiner</div></div>', note]
    k = ['<div class="key"><h2>Key to the names</h2><p>The Egyptian form of each name as it appears in the translation, '
         'with the familiar form used in most books, and who or what it is.</p><div class="cols">']
    for eg, fam, who in key_rows():
        alt = '' if fam == eg else f' &nbsp;{html.escape(fam)}.'
        k.append(f'<div class="kr"><b>{html.escape(eg)}</b>{alt} <i>{html.escape(who)}</i></div>')
    h.append(''.join(k) + '</div></div>')
    body = []
    for title, paras in english():
        body.append(f'<div class="ch"><h3>{inline(title.upper())}</h3>' + ''.join(f'<p>{inline(x)}</p>' for _, x in paras) + '</div>')
    h.append('<div class="story"><h2>THE CONTENDINGS OF HORUS AND SET</h2>' + ''.join(body) + '</div>')
    h.append('</body></html>')
    os.makedirs('/tmp/print', exist_ok=True)
    open('/tmp/print/horus_set.html', 'w', encoding='utf-8').write('\n'.join(h))
    print('ok')


if __name__ == '__main__':
    main()
