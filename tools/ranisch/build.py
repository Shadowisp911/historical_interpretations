"""Build the Völsunga saga notes from the transcriptions in text/ and english/.

Usage: python3 build.py OUT_DIR        (OUT_DIR = historical_notes/Norse/Völsunga saga)

text/NN.txt: Ranisch's Old Norse (2nd ed. 1908, Bugge's text), typed from the scans.
  ## Kapitel N      chapter heading
  @p N              Ranisch page N starts here
  a line            one paragraph
  = a line          a verse line; '=' alone separates two stanzas
english/NN.txt: the translation, same layout without the @p lines.

A page break inside a paragraph is typed as two lines with '@p N' between them;
the two halves are joined again when the first half does not end a sentence.
The English files may split a paragraph the same way. Paragraphs are numbered
per chapter (chapter.paragraph), and the English and Old Norse numbers match.
"""
import os, re, sys, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = 'dievolsungasagabuggerani'
OFF = 26   # PDF / scan page n(p + OFF - 1) shows Ranisch page p
END = ('.', '!', '?', '“', '”', '"', ':', '…')


def page_link(p):
    return f'[Ranisch p. {p}](https://archive.org/details/{ARCHIVE}/page/n{p + OFF - 1}/mode/1up)'


def parse(path):
    """Return (title, items): ('page', n) | ('para', [text or ('page', n)]) | ('verse', [lines])."""
    title, items = None, []
    pending_page = None
    for raw in open(path, encoding='utf-8'):
        line = raw.rstrip('\n').rstrip()
        if not line:
            continue
        if line.startswith('## '):
            title = line[3:]; continue
        if line.startswith('@p '):
            pending_page = int(line[3:]); continue
        if line.startswith('='):
            text = line[1:].strip()
            if items and items[-1][0] == 'verse':
                if pending_page is not None:
                    items[-1][1].append(('page', pending_page)); pending_page = None
                items[-1][1].append(text)
            else:
                if pending_page is not None:
                    items.append(('page', pending_page)); pending_page = None
                items.append(('verse', [text]))
            continue
        # prose line
        last = items[-1] if items else None
        cont = last and last[0] == 'para' and isinstance(last[1][-1], str) and not last[1][-1].endswith(END)
        if cont:
            if pending_page is not None:
                last[1].append(('page', pending_page)); pending_page = None
            last[1].append(line)
        else:
            if pending_page is not None:
                items.append(('page', pending_page)); pending_page = None
            items.append(('para', [line]))
    if pending_page is not None:
        items.append(('page', pending_page))
    return title, items


def join_para(parts, link=True):
    out = ''
    for p in parts:
        if isinstance(p, tuple):
            if link:
                out += f' *{page_link(p[1])}* '
            continue
        if out.endswith('-'):
            out = out[:-1] + p
        elif out.endswith(' '):
            out += p
        else:
            out += (' ' if out else '') + p
    return re.sub(r' {2,}', ' ', out).strip()


def verse_md(lines, link=True):
    """Stanzas separated by blank '=' lines; returns list of markdown blocks."""
    blocks, cur = [], []
    for ln in lines:
        if isinstance(ln, tuple):
            if link:
                cur.append(f'*{page_link(ln[1])}*')
            continue
        if ln == '':
            if cur: blocks.append(cur); cur = []
            continue
        if cur and re.match(r'^\d+\. ', ln):  # a numbered stanza starts a new block
            blocks.append(cur); cur = []
        cur.append(ln)
    if cur: blocks.append(cur)
    md = []
    for b in blocks:
        m = re.match(r'^(\d+)\. (.*)$', b[0])
        if m:
            b = [f'**{m.group(1)}** ' + m.group(2)] + b[1:]
        md.append('> ' + '  \n> '.join(b))
    return md, len(blocks)


def chapters():
    return sorted(int(os.path.basename(p)[:2]) for p in glob.glob(os.path.join(HERE, 'text', '*.txt')))


def load(n):
    _, on = parse(os.path.join(HERE, 'text', f'{n:02d}.txt'))
    ep = os.path.join(HERE, 'english', f'{n:02d}.txt')
    en = parse(ep)[1] if os.path.exists(ep) else None
    return on, en


def check(n, on, en):
    a = [it[0] for it in on if it[0] != 'page']
    b = [it[0] for it in en if it[0] != 'page']
    if a != b:
        print(f'chapter {n}: Old Norse layout {a}\n           English layout   {b}')
        return False
    for x, y in zip([it for it in on if it[0] == 'verse'], [it for it in en if it[0] == 'verse']):
        lx = [l for l in x[1] if isinstance(l, str)]
        if len(lx) != len(y[1]):
            print(f'chapter {n}: verse line count {len(lx)} vs English {len(y[1])}: {lx[0]}')
            return False
    return True


TITLE = 'Völsunga saga'


def build(out):
    os.makedirs(os.path.join(out, 'Old Norse text'), exist_ok=True)
    chs = chapters()
    data = {n: load(n) for n in chs}
    ok = all(check(n, *data[n]) for n in chs if data[n][1] is not None)
    done = [n for n in chs if data[n][1] is not None]
    pages = [p for n in chs for it in data[n][0] for p in ([it[1]] if it[0] == 'page' else [x[1] for x in it[1] if isinstance(x, tuple)])]
    # Old Norse note
    L = ['---', f'title: "{TITLE}"', 'base_text: "Die Vǫlsungasaga, nach Bugges Text herausgegeben von Wilhelm Ranisch, 2nd ed. (Berlin, 1908)"',
         f'ranisch_pages: "{min(pages)}–{max(pages)}"', f'chapters: {len(chs)}', '---', '',
         f'# {TITLE}: Old Norse text', '',
         "The Old Norse text of the saga as printed by Wilhelm Ranisch (2nd ed., Berlin 1908), who reprints Sophus Bugge's edition of the one manuscript (Copenhagen, NKS 1824 b 4to). "
         "It was typed from the scans and checked against them page by page. Chapter numbers are Ranisch's. The paragraphs are numbered chapter by chapter (3.2 is the second paragraph of chapter 3), and the English uses the same numbers. "
         "Ranisch writes þ for both þ and ð, ę for æ and ǿ for œ; that spelling is kept here. Dots mark places where the manuscript is damaged (most of all on its first page); square brackets are the editor's additions. Verses are numbered as Ranisch numbers them. "
         f'English: [[{TITLE} (English)]] · reading version: [[{TITLE} (English, reading)]].', '']
    L += ['## Chapters', '', ' · '.join(f'[[#Kapitel {n}|{n}]]' for n in chs), '']
    for n in chs:
        on, _ = data[n]
        L += [f'## Kapitel {n}', '']
        k = 0
        for it in on:
            if it[0] == 'page':
                L += [f'*{page_link(it[1])}*', '']
            elif it[0] == 'para':
                k += 1
                L += [f'**{n}.{k}** ' + join_para(it[1]) + f' ^c{n}-{k}', '']
            else:
                md, _ = verse_md(it[1])
                for b in md:
                    L += [b, '']
    open(os.path.join(out, 'Old Norse text', f'{TITLE} (Old Norse).md'), 'w', encoding='utf-8').write('\n'.join(L).rstrip() + '\n')
    if not done:
        return ok
    head = ['---', f'title: "{TITLE}"', f'translated_from: "Ranisch\'s Old Norse text (1908), {TITLE} (Old Norse)"',
            'translator: "Claude, for this project"', f'chapters_translated: {len(done)} of {len(chs)}', '---', '']
    A = head + [f'# {TITLE} (The Saga of the Völsungs)', '',
                f"A plain English translation made directly from Ranisch's Old Norse text in [[{TITLE} (Old Norse)]], paragraph for paragraph, with the same chapter and paragraph numbers. "
                "There are no notes. Dots mark the places where the manuscript cannot be read. "
                "Names are in Old Norse; [[Norse/Völsunga saga/00 Name key|00 Name key]] gives their plain English spellings. "
                f'Reading version without numbers: [[{TITLE} (English, reading)]].', '',
                '## Chapters', '', ' · '.join(f'[[#Chapter {n}|{n}]]' for n in done), '']
    B = ['---', f'title: "{TITLE}"', '---', '', f'# {TITLE} (The Saga of the Völsungs)', '',
         f'*Reading version. The same translation as [[{TITLE} (English)]], without paragraph numbers. Plain English spellings of the names: [[Norse/Völsunga saga/00 Name key|00 Name key]].*', '']
    for n in done:
        _, en = data[n]
        A += [f'## Chapter {n}', '']; B += [f'## Chapter {n}', '']
        k = 0
        for it in en:
            if it[0] == 'para':
                k += 1
                t = join_para(it[1], link=False)
                A += [f'**{n}.{k}** {t} ^c{n}-{k}', '']; B += [t, '']
            elif it[0] == 'verse':
                md, _ = verse_md(it[1], link=False)
                for b in md:
                    A += [b, '']; B += [b, '']
    open(os.path.join(out, f'{TITLE} (English).md'), 'w', encoding='utf-8').write('\n'.join(A).rstrip() + '\n')
    open(os.path.join(out, f'{TITLE} (English, reading).md'), 'w', encoding='utf-8').write('\n'.join(B).rstrip() + '\n')
    return ok


def name_key(out):
    names = json.load(open(os.path.join(HERE, 'names.json'), encoding='utf-8'))
    text = {n: open(os.path.join(HERE, 'english', f'{n:02d}.txt'), encoding='utf-8').read() for n in chapters()
            if os.path.exists(os.path.join(HERE, 'english', f'{n:02d}.txt'))}
    rows = []
    for on, plain in sorted(names.items(), key=lambda kv: fold(kv[0]).lower()):
        where = [n for n, t in text.items() if re.search(r'(?<!\w)' + re.escape(on) + r'(?!\w)', t)]
        if where:
            rows.append((on, plain, where))
    L = ['---', 'title: "Völsunga saga: name key"', '---', '', '# Völsunga saga: name key', '',
         'The translation keeps the Old Norse names in their standard dictionary form, as in the Poetic Edda notes. '
         'This key gives the plain English spelling often used in older books, where þ is written th, ð d, ǫ or ö o, æ ae, and accents are dropped. '
         'The last column gives the chapters where each name appears.', '',
         '| Old Norse | Plain English | Chapters |', '| --- | --- | --- |']
    for on, plain, where in rows:
        L.append(f'| {on} | {plain} | {ranges(where)} |')
    open(os.path.join(out, '00 Name key.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    # names with Old Norse letters that are not in the key
    known = set(names)
    miss = {}
    for n, t in text.items():
        for w in re.findall(r'\b[A-ZÁÉÍÓÚÝÞÆÖǪ][\wáéíóúýþðæöǫøœ]*[þðáéíóúýöæǫ][\wáéíóúýþðæöǫøœ]*', t):
            base = re.sub(r"(s|ar|ir|ur|a|i|u)$", '', w)
            if w not in known and not any(k.startswith(base) for k in known):
                miss.setdefault(w, []).append(n)
    if miss:
        print('names not in names.json:', ', '.join(f'{w} ({ranges(sorted(set(v)))})' for w, v in sorted(miss.items())))


def fold(w):
    for x, y in (('Þ', 'Th'), ('þ', 'th'), ('ð', 'd'), ('Æ', 'Ae'), ('æ', 'ae'), ('Ö', 'O'), ('ö', 'o'), ('ǫ', 'o'),
                 ('Á', 'A'), ('á', 'a'), ('É', 'E'), ('é', 'e'), ('Í', 'I'), ('í', 'i'), ('Ó', 'O'), ('ó', 'o'),
                 ('Ú', 'U'), ('ú', 'u'), ('Ý', 'Y'), ('ý', 'y')):
        w = w.replace(x, y)
    return w


def ranges(ns):
    out, i = [], 0
    while i < len(ns):
        j = i
        while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1:
            j += 1
        out.append(str(ns[i]) if i == j else f'{ns[i]}–{ns[j]}')
        i = j + 1
    return ', '.join(out)


if __name__ == '__main__':
    out = sys.argv[1]
    ok = build(out)
    if os.path.exists(os.path.join(HERE, 'names.json')):
        name_key(out)
    sys.exit(0 if ok else 1)
