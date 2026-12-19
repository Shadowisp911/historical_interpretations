"""Build the Poetic Edda notes from the transcriptions in text/ and english/.

Usage: python3 build.py OUT_DIR CODE [CODE ...]   (CODE = file stem, e.g. 01_vsp)

text/CODE.txt: Neckel's Old Norse, typed from the scans.
  ## Title          poem title as Neckel prints it
  @p N             Neckel page N starts here
  12 a | b         stanza 12 starts; ' | ' separates the two half-lines
  a | b            a long line;  a line without ' | ' is a full line
  @LODD            the Loddfáfnir refrain of Hávamál (three lines)
  > text           prose (one paragraph per line; {@p N} marks a page break inside it)
  ---              Neckel's section rule
  blank line       ends a stanza
english/CODE.txt: the translation, same layout without the ' | ' and @p,
  one English line per Old Norse line, stanza numbers matching.
"""
import os, re, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = '16324390938888bsb-11023168'
OFF = 19
LODD = ['Ráðomk þér, Loddfáfnir, | en þú ráð nemir —',
        'nióta mundo, ef þú nemr,',
        'þér muno góð, ef þú getr —:']
EM = '\u2003\u2003'
META = json.load(open(os.path.join(HERE, 'poems.json'), encoding='utf-8'))


def parse(path):
    """Return (title, items): ('page', n) | ('stanza', num, lines, {line_index: page}) | ('prose', text) | ('rule',)"""
    title, items, cur, unnum = None, [], None, 0
    def close():
        nonlocal cur
        if cur:
            num, lines, breaks = cur
            inner = {k: p for k, p in breaks if k < len(lines)}
            items.append(('stanza', num, lines, inner))
            items.extend(('page', p) for k, p in breaks if k >= len(lines))
        cur = None
    for raw in open(path, encoding='utf-8'):
        line = raw.rstrip('\n').rstrip()
        if line.startswith('## '):
            title = line[3:]; continue
        if not line:
            close(); continue
        if line.startswith('@p '):
            if cur: cur[2].append((len(cur[1]), int(line[3:])))
            else: items.append(('page', int(line[3:])))
            continue
        if line == '---':
            close(); items.append(('rule',)); continue
        if line.startswith('> '):
            close(); items.append(('prose', line[2:])); continue
        if line.startswith('~ '):   # unnumbered verse (e.g. lines quoted inside prose)
            close(); unnum += 1; cur = [f'v{unnum}', [], []]; line = line[2:]
            cur[1].append(line); continue
        m = re.match(r'^(\d+[a-z]?) (.*)$', line)
        if m:
            close(); cur = [m.group(1), [], []]; line = m.group(2)
        if cur is None:
            cur = ['', [], []]
        if line == '@LODD':
            cur[1].extend(LODD)
        else:
            cur[1].append(line)
    close()
    return title, items


def page_link(p):
    return f'[Neckel p. {p}](https://archive.org/details/{ARCHIVE}/page/n{p+OFF}/mode/1up)'


def fmt_norse(line):
    return EM.join(h.strip() for h in line.split(' | '))


def build(code, outdir):
    meta = META[code]
    title, items = parse(os.path.join(HERE, 'text', code + '.txt'))
    epath = os.path.join(HERE, 'english', code + '.txt')
    eng = None
    if os.path.exists(epath):
        _, eitems = parse(epath)
        eng = {it[1]: it[2] for it in eitems if it[0] == 'stanza'}
        eprose = [it[1] for it in eitems if it[0] == 'prose']
    n = meta['n']; name = meta['name']
    stem = f'{n:02d} {name}'
    pages = [it[1] for it in items if it[0] == 'page'] + [int(x) for it in items if it[0] == 'prose' for x in re.findall(r'\{@p (\d+)\}', it[1])] + [p for it in items if it[0] == 'stanza' for p in it[3].values()]
    stanzas = [it for it in items if it[0] == 'stanza']
    nstanzas = len([s for s in stanzas if not s[1].startswith('v')])
    # Old Norse note
    L = ['---', f'poem: "{name}"', f'neckel_title: "{title}"', f'number: {n}',
         'base_text: "Gustav Neckel, Edda (Heidelberg, 1914), vol. I"',
         f'neckel_pages: "{min(pages)}–{max(pages)}"', f'stanzas: {nstanzas}', '---', '',
         f'# {name}: Old Norse text', '',
         f"Neckel's text of *{title}* as printed in his 1914 edition, typed from the scans and checked against them page by page. "
         "Stanza numbers are Neckel's (he leaves out or moves a few stanzas of the manuscript, so some numbers are missing or out of order). "
         "Half-lines are separated by a wide space. Square brackets are Neckel's marks for lines he thought were later additions; dots mark gaps in the manuscript. "
         f'English: [[{stem} (English)]].', '']
    pi = 0
    for it in items:
        if it[0] == 'page':
            L += [f'*{page_link(it[1])}*', '']
        elif it[0] == 'rule':
            L += ['<center>———</center>', '']
        elif it[0] == 'prose':
            L += [re.sub(r'\{@p (\d+)\}', lambda m: f'*{page_link(int(m.group(1)))}*', it[1]), '']
        elif it[0] == 'stanza':
            num, lines = it[1], it[2]
            breaks = it[3]
            out = []
            for k, ln in enumerate(lines):
                if k in breaks:
                    out.append(f'*{page_link(breaks[k])}*')
                out.append(fmt_norse(ln))
            if num.startswith('v'):
                L.append('  \n'.join(out) + f' ^{num}'); L.append('')
            else:
                out[0] = f'**{num}** ' + out[0]
                L.append('  \n'.join(out) + f' ^s{num}'); L.append('')
    open(os.path.join(outdir, 'Old Norse text', stem + ' (Old Norse).md'), 'w', encoding='utf-8').write('\n'.join(L).rstrip() + '\n')
    if eng is None:
        return
    # English notes
    missing = [s[1] for s in stanzas if s[1] not in eng]
    if missing:
        print(code, 'English missing stanzas', missing)
    for s in stanzas:
        if s[1] in eng and len(eng[s[1]]) != len(s[2]):
            print(code, 'stanza', s[1], 'line count', len(s[2]), 'vs English', len(eng[s[1]]))
    head = ['---', f'poem: "{name}"', f'number: {n}',
            f'translated_from: "Neckel\'s Old Norse text (1914), {stem} (Old Norse)"',
            'translator: "Claude, for this project"', '---', '']
    A = head + [f'# {name} ({meta["english"]})', '',
                f"A plain English translation made directly from Neckel's Old Norse in [[{stem} (Old Norse)]], "
                "stanza for stanza and line for line, with Neckel's stanza numbers. There are no notes. "
                "Names are in Old Norse; [[00 Name key]] gives their plain English spellings.", '']
    B = head[:3] + ['---', '', f'# {name} ({meta["english"]})', '',
                    f'*Reading version. The same translation as [[{stem} (English)]], without stanza numbers. Plain English spellings of the names: [[00 Name key]].*', '']
    pi = 0
    for it in items:   # follow the Old Norse layout: rules, prose and stanzas
        if it[0] == 'rule':
            A += ['<center>———</center>', '']; B += ['<center>———</center>', '']
        elif it[0] == 'prose':
            text = eprose[pi] if pi < len(eprose) else '[prose not yet translated]'; pi += 1
            A += [text, '']; B += [text, '']
        elif it[0] == 'stanza':
            lines = [l.replace(' | ', ' ') for l in eng.get(it[1], ['[not yet translated]'])]
            if it[1].startswith('v'):
                A.append('  \n'.join(lines) + f' ^{it[1]}'); A.append('')
            else:
                A.append(f'**{it[1]}** ' + '  \n'.join(lines) + f' ^s{it[1]}'); A.append('')
            B.append('  \n'.join(lines)); B.append('')
    if pi != len(eprose):
        print(code, 'prose paragraphs: Old Norse', pi, 'English', len(eprose))
    open(os.path.join(outdir, stem + ' (English).md'), 'w', encoding='utf-8').write('\n'.join(A).rstrip() + '\n')
    open(os.path.join(outdir, stem + ' (English, reading).md'), 'w', encoding='utf-8').write('\n'.join(B).rstrip() + '\n')


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(os.path.join(out, 'Old Norse text'), exist_ok=True)
    for code in sys.argv[2:]:
        build(code, out)
    # refresh the poem list in the sources note
    src = os.path.join(out, 'Poetic Edda sources.md')
    if os.path.exists(src):
        s = open(src, encoding='utf-8').read()
        head = s[:s.index('<!-- poems -->') + len('<!-- poems -->')]
        rows = []
        for code, m in sorted(META.items(), key=lambda kv: kv[1]['n']):
            stem = f"{m['n']:02d} {m['name']}"
            if os.path.exists(os.path.join(out, stem + ' (English).md')):
                rows.append(f"- {m['n']} {m['name']} ({m['english']}): [[{stem} (English, reading)|reading version]] · [[{stem} (English)|numbered]] · [[{stem} (Old Norse)|Old Norse]]")
        open(src, 'w', encoding='utf-8').write(head + '\n' + '\n'.join(rows) + '\n')
    # name key: Old Norse names used in the English, with plain English spellings
    names = json.load(open(os.path.join(HERE, 'names.json'), encoding='utf-8'))
    texts = {}
    for code, m in META.items():
        p = os.path.join(HERE, 'english', code + '.txt')
        if os.path.exists(p):
            texts[m['n']] = open(p, encoding='utf-8').read()
    used = []
    for on, plain in names.items():
        key = on.split(' (')[0]
        where = [n for n, t in sorted(texts.items()) if re.search(r'(?<!\w)' + re.escape(key) + r'(?!\w)', t)]
        if where:
            used.append((key, plain, where))
    # names with Old Norse letters that are not listed get an automatic plain spelling
    def fold(w):
        for x, y in (('Þ', 'Th'), ('þ', 'th'), ('ð', 'd'), ('Ð', 'D'), ('Æ', 'Ae'), ('æ', 'ae'), ('Œ', 'Oe'), ('œ', 'oe'),
                     ('Ö', 'O'), ('ö', 'o'), ('ǫ', 'o'), ('ø', 'o'), ('Á', 'A'), ('á', 'a'), ('É', 'E'), ('é', 'e'),
                     ('Í', 'I'), ('í', 'i'), ('Ó', 'O'), ('ó', 'o'), ('Ú', 'U'), ('ú', 'u'), ('Ý', 'Y'), ('ý', 'y')):
            w = w.replace(x, y)
        return w
    known = {k for k, _, _ in used}
    titles = {m['name'].split()[0] for m in META.values()}
    found = {}
    for n, t in texts.items():
        for w in re.findall(r"(?<!\w)[A-ZÁÉÍÓÚÝÞÆÖŒØ][\wáéíóúýþðæöœøǫ]*", t):
            if w in known or w in titles or fold(w) == w:
                continue
            found.setdefault(w, set()).add(n)
    for w, ns in found.items():
        used.append((w, fold(w), sorted(ns)))
    used.sort(key=lambda u: fold(u[0]).lower())
    K = ['---', 'title: "Poetic Edda: name key"', '---', '', '# Poetic Edda: name key', '',
         'The translation keeps the Old Norse names in their standard dictionary form. This key gives the plain English spelling '
         'often used in older books, where þ is written th, ð d, ǫ or ö o, and accents are dropped. A few names whose meaning '
         'is usually translated (Valföðr, Father of the Slain) are given with their meaning instead.', '',
         '| Old Norse | Plain English | Poems |', '| --- | --- | --- |']
    for on, plain, where in used:
        K.append(f"| {on} | {plain} | {', '.join(str(w) for w in where)} |")
    open(os.path.join(out, '00 Name key.md'), 'w', encoding='utf-8').write('\n'.join(K) + '\n')
