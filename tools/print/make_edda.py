"""Printable English-only Poetic Edda: writes /tmp/print/edda.html (render with render_edda.js)."""
import html, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'neckel'))
from build import parse, META  # noqa: E402
VAULT = os.path.join(os.path.dirname(ROOT), 'historical_notes', 'Norse', 'Poetic Edda')


def smart(t):
    t = re.sub(r'(^|[\s(\[—])"', '\\1\u201c', t)
    t = t.replace('"', '\u201d').replace("'", '\u2019')
    return t


def inline(t):
    t = html.escape(smart(t), quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    t = re.sub(r'\*(.+?)\*', r'<i>\1</i>', t)
    return t


def poem(code):
    m = META[code]
    _, items = parse(os.path.join(ROOT, 'neckel', 'text', code + '.txt'))
    _, eitems = parse(os.path.join(ROOT, 'neckel', 'english', code + '.txt'))
    eng = {it[1]: it[2] for it in eitems if it[0] == 'stanza'}
    prose = [it[1] for it in eitems if it[0] == 'prose']
    out, pi = [], 0
    for it in items:
        if it[0] == 'rule':
            out.append('<div class="rule">———</div>')
        elif it[0] == 'prose':
            out.append(f'<p class="prose">{inline(prose[pi])}</p>'); pi += 1
        elif it[0] == 'stanza':
            num = it[1]
            mark = '' if num.startswith('v') or not num else f'<span class="n">{num}</span>'
            lines = ''.join(f'<div class="l">{mark if k == 0 else ""}{inline(l)}</div>' for k, l in enumerate(eng[num]))
            out.append(f'<div class="s">{lines}</div>')
    return m, ''.join(out)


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
@page{size:Letter;margin:0.8in 0.9in 0.85in 0.8in}
body{padding-left:2.2em;font-family:G,serif;font-size:11.5pt;line-height:1.38;color:#111}
.title{page-break-after:always;text-align:center;padding-top:2.2in;margin-left:-2.2em}
.title h1{font-size:40pt;font-weight:500;letter-spacing:.08em;margin:0}
.title .by{font-size:15pt;margin-top:.15in;font-style:italic}
.title .tr{font-size:12pt;margin-top:1.6in;line-height:1.6}
.note{page-break-after:always;max-width:5in;margin:1in auto 0;font-size:11.5pt}
.note h2,.key h2,.contents h2,.part h2{font-weight:500;font-size:15pt;text-align:center;letter-spacing:.05em}
.contents{page-break-after:always;max-width:5in;margin:.2in auto 0;font-size:11pt;line-height:1.25}
.contents div{display:flex;justify-content:space-between;margin:.04em 0}
.contents .grp{margin-top:.6em;font-style:italic}
.key{page-break-after:always;margin-left:-2.2em}
.key p{max-width:5.4in;margin:0 auto 1em}
.cols{column-count:2;column-gap:.4in;font-size:9.5pt;line-height:1.3}
.kr{break-inside:avoid;padding-left:1em;text-indent:-1em}
.kr b{font-weight:600}
.part{page-break-before:always;page-break-after:always;padding-top:3in;margin-left:-2.2em}
.part h2{font-size:20pt}.part p{text-align:center;font-style:italic}
.poem{page-break-before:always}
.poem h2{text-align:center;font-weight:500;font-size:19pt;letter-spacing:.06em;margin:.4in 0 0}
.poem .sub{text-align:center;font-style:italic;margin:.05in 0 .35in}
.s{margin-bottom:.7em;break-inside:avoid}
.l{position:relative;padding-left:1.4em;text-indent:-1.4em}
.n{position:absolute;left:-2.6em;width:2.2em;text-align:right;text-indent:0;font-size:8.5pt;color:#777;top:.25em}
.prose{margin:.2em 0 .8em;text-align:justify;hyphens:auto}
.rule{text-align:center;margin:.4em 0 .9em;color:#555}
'''
note = '''<div class="note"><h2>About this translation</h2>
<p>This is a plain English translation of the Poetic Edda, made stanza by stanza and line by line from the Old Norse text edited by Gustav Neckel (<i>Edda: Die Lieder des Codex Regius nebst verwandten Denkmälern</i>, Heidelberg, 1914). It contains the thirty-one poems of the Codex Regius in the order of the manuscript, followed by four related poems from other manuscripts: <i>Baldrs draumar</i>, <i>Rígsþula</i>, <i>Hyndluljóð</i> and <i>Grottasöngr</i>.</p>
<p>The aim is to give what the Old Norse says in natural English, without notes or commentary. Each line of English stands for one line of the Old Norse, and the small numbers in the margin are Neckel’s stanza numbers. The prose passages of the manuscript are translated where they stand.</p>
<p>Names are given in their Old Norse form (Óðinn, Þórr, Yggdrasill). The name key that follows lists them with the plain English spellings found in many older books. Square brackets mark lines Neckel thought were later additions, and rows of dots mark gaps in the manuscript.</p></div>'''


def main():
    codes = sorted(META, key=lambda c: META[c]['n'])
    poems = [poem(c) for c in codes]
    h = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>The Poetic Edda</title><style>' + css + '</style></head><body>',
         '<div class="title"><h1>THE POETIC EDDA</h1><div class="by">The poems of the Codex Regius<br>and four related poems</div>'
         '<div class="tr">A plain English translation<br>from the Old Norse text of Gustav Neckel</div></div>', note]
    c = ['<div class="contents"><h2>Contents</h2><div class="grp">The Codex Regius</div>']
    for m, _ in poems:
        if m['n'] == 32:
            c.append('<div class="grp">Poems from other manuscripts</div>')
        c.append(f'<div><span>{m["n"]}. {html.escape(m["name"])}</span><span><i>{html.escape(smart(m["english"]))}</i></span></div>')
    h.append(''.join(c) + '</div>')
    k = ['<div class="key"><h2>Key to the names</h2><p>The Old Norse form of each name as it appears in the translation, '
         'with the plain English spelling used in many older books. Where a name has a meaning that is usually translated, the meaning is given too.</p><div class="cols">']
    for on, plain in key_rows():
        k.append(f'<div class="kr"><b>{html.escape(on)}</b> &nbsp;{html.escape(plain)}</div>')
    h.append(''.join(k) + '</div></div>')
    h.append('<div class="part"><h2>THE CODEX REGIUS</h2></div>')
    for m, body in poems:
        if m['n'] == 32:
            h.append('<div class="part"><h2>POEMS FROM OTHER MANUSCRIPTS</h2></div>')
        h.append(f'<div class="poem"><h2>{html.escape(m["name"])}</h2><div class="sub">{html.escape(smart(m["english"]))}</div>{body}</div>')
    h.append('</body></html>')
    os.makedirs('/tmp/print', exist_ok=True)
    open('/tmp/print/edda.html', 'w', encoding='utf-8').write('\n'.join(h))
    print('ok', len(poems))


if __name__ == '__main__':
    main()
