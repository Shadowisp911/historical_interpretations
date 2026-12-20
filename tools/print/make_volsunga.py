"""Printable English-only Völsunga saga: writes /tmp/print/volsunga.html (render with render_volsunga.js)."""
import html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ranisch'))
from build import parse, join_para, chapters  # noqa: E402
VAULT = os.path.join(os.path.dirname(ROOT), 'historical_notes', 'Norse', 'Völsunga saga')


def smart(t):
    t = re.sub(r'(^|[\s(\[—])"', '\\1\u201c', t)
    t = t.replace('"', '\u201d').replace("'", '\u2019')
    return t


def inline(t):
    return html.escape(smart(t), quote=False)


def verse(lines):
    blocks, cur = [], []
    for ln in lines:
        if isinstance(ln, tuple):
            continue
        if ln == '' or (cur and re.match(r'^\d+\. ', ln)):
            if cur: blocks.append(cur)
            cur = [] if ln == '' else [ln]
            continue
        cur.append(ln)
    if cur: blocks.append(cur)
    out = []
    for b in blocks:
        m = re.match(r'^(\d+)\. (.*)$', b[0])
        mark = ''
        if m:
            mark = f'<span class="n">{m.group(1)}</span>'
            b = [m.group(2)] + b[1:]
        out.append('<div class="s">' + ''.join(f'<div class="l">{mark if k == 0 else ""}{inline(l)}</div>' for k, l in enumerate(b)) + '</div>')
    return ''.join(out)


def chapter(n):
    title, items = parse(os.path.join(ROOT, 'ranisch', 'english', f'{n:02d}.txt'))
    body = []
    for it in items:
        if it[0] == 'para':
            body.append(f'<p>{inline(join_para(it[1], link=False))}</p>')
        elif it[0] == 'verse':
            body.append(verse(it[1]))
    return f'<div class="ch"><h3>CHAPTER {n}</h3>' + ''.join(body) + '</div>'


def key_rows():
    rows = []
    for line in open(os.path.join(VAULT, '00 Name key.md'), encoding='utf-8'):
        if line.startswith('| ') and not line.startswith('| Old Norse') and not line.startswith('| ---'):
            c = [x.strip() for x in line.strip().strip('|').split('|')]
            rows.append((c[0], c[1]))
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
.saga h2{text-align:center;font-weight:500;font-size:20pt;letter-spacing:.06em;margin:.5in 0 .4in}
.saga{page-break-before:always}
.ch h3{text-align:center;font-weight:500;font-size:13pt;letter-spacing:.1em;margin:1.4em 0 .6em;break-after:avoid}
p{margin:0;text-indent:1.4em;text-align:justify;hyphens:auto}
h3+p{text-indent:0}
.s{margin:.5em 0 .6em 2.4em;break-inside:avoid;position:relative}
.l{padding-left:1.4em;text-indent:-1.4em}
.n{position:absolute;left:-2.4em;width:1.8em;text-align:right;text-indent:0;font-size:8.5pt;color:#777;padding-top:.25em}
'''
note = '''<div class="note"><h2>About this translation</h2>
<p>This is a plain English translation of the <i>Völsunga saga</i>, the Saga of the Völsungs, made paragraph by paragraph from the Old Norse text of Sophus Bugge as edited by Wilhelm Ranisch (<i>Die Vǫlsungasaga</i>, 2nd edition, Berlin, 1908). The saga was written in Iceland in the thirteenth century and survives in a single manuscript of about 1400.</p>
<p>The aim is to give what the Old Norse says in natural English, without notes or commentary. The chapters are Ranisch’s forty-three chapters. The verses the saga quotes from older poems are set as verse, with Ranisch’s verse numbers in the margin.</p>
<p>Names are given in their Old Norse form (Sigurðr, Guðrún, Óðinn). The name key that follows lists them with the plain English spellings found in many older books. Square brackets mark words Ranisch supplied where the manuscript has a gap or a slip, and rows of dots mark places where the manuscript cannot be read.</p></div>'''


def main():
    h = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>The Saga of the Völsungs</title><style>' + css + '</style></head><body>',
         '<div class="title"><h1>THE SAGA OF<br>THE VÖLSUNGS</h1><div class="by">Völsunga saga</div>'
         '<div class="tr">A plain English translation<br>from the Old Norse text of Sophus Bugge and Wilhelm Ranisch</div></div>', note]
    k = ['<div class="key"><h2>Key to the names</h2><p>The Old Norse form of each name as it appears in the translation, '
         'with the plain English spelling used in many older books.</p><div class="cols">']
    for on, plain in key_rows():
        k.append(f'<div class="kr"><b>{html.escape(on)}</b> &nbsp;{html.escape(plain)}</div>')
    h.append(''.join(k) + '</div></div>')
    h.append('<div class="saga"><h2>THE SAGA OF THE VÖLSUNGS</h2>' + ''.join(chapter(n) for n in chapters()) + '</div>')
    h.append('</body></html>')
    os.makedirs('/tmp/print', exist_ok=True)
    open('/tmp/print/volsunga.html', 'w', encoding='utf-8').write('\n'.join(h))
    print('ok')


if __name__ == '__main__':
    main()
