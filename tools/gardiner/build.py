"""Build the vault notes for the Contendings of Horus and Set.

Inputs (this folder):
  aes_tokens.tsv  Lutz Popko's transliteration (AES / TLA data, CC BY-SA 4.0), one word per row
                  with its sentence number and papyrus page,line.
  english.txt     Our English translation. "## Title" starts a section; "@S<n> text" starts a
                  paragraph whose first Egyptian sentence is number n.
Writes the Egyptian text note and the two English notes into the vault folder.
"""
import os
import re
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
VAULT = os.path.join(ROOT, 'historical_notes', 'Egyptian', 'Contendings of Horus and Set')
SCAN = 'https://archive.org/details/GardinerLateEgyptianStoriesPdf/page/n{}/mode/1up'
# First papyrus line on each page of Gardiner, Late-Egyptian Stories (1932).
LES_START = [(37, (1, 1)), (38, (1, 8)), (39, (2, 5)), (40, (3, 2)), (41, (3, 11)), (42, (4, 6)),
             (43, (5, 3)), (44, (5, 13)), (45, (6, 8)), (46, (7, 3)), (47, (7, 12)), (48, (8, 6)),
             (49, (9, 1)), (50, (9, 10)), (51, (10, 7)), (52, (11, 3)), (53, (11, 12)), (54, (12, 9)),
             (55, (13, 5)), (56, (14, 2)), (57, (14, 9)), (58, (15, 4)), (59, (15, 10)), (60, (16, 4))]
TITLE = 'The Contendings of Horus and Set'
KEY = '[[Egyptian/Contendings of Horus and Set/00 Name key|00 Name key]]'


def scan_link(les):
    # Two PDF pages per Gardiner page (text, then notes); p. 37 is PDF page 90.
    return f'*[Gardiner p. {les}]({SCAN.format(90 + 2 * (les - 37) - 1)})*'


def tokens():
    rows = []
    for line in open(os.path.join(HERE, 'aes_tokens.tsv'), encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        s, ref, w = line.rstrip('\n').split('\t')
        p, l = (int(x) for x in ref.split(','))
        rows.append((int(s), (p, l), w))
    return rows


def lines(rows):
    out = OrderedDict()
    for _, ref, w in rows:
        out.setdefault(ref, []).append(w)
    return out


def sentence_refs(rows):
    refs = {}
    for s, ref, _ in rows:
        refs.setdefault(s, ref)
    return refs


def english():
    """Return [(section title, [(first sentence, text), ...]), ...]."""
    secs = []
    for raw in open(os.path.join(HERE, 'english.txt'), encoding='utf-8'):
        raw = raw.rstrip('\n')
        if raw.startswith('## '):
            secs.append((raw[3:].strip(), []))
        elif raw.startswith('@S'):
            m = re.match(r'@S(\d+) (.*)$', raw)
            secs[-1][1].append((int(m.group(1)), m.group(2)))
        elif raw.strip():
            raise ValueError('stray line: ' + raw)
    return secs


def write(name, text):
    os.makedirs(os.path.dirname(name), exist_ok=True)
    with open(name, 'w', encoding='utf-8') as f:
        f.write(text)


def egyptian_note(rows):
    ls = lines(rows)
    starts = {ref: les for les, ref in LES_START}
    pages = sorted({p for p, _ in ls})
    out = ['---', f'title: "{TITLE}: Egyptian text"', 'source: "Papyrus Chester Beatty I, recto 1,1-16,8"',
           'base_text: "A. H. Gardiner, Late-Egyptian Stories (Brussels, 1932), pp. 37-60"',
           'transliteration: "Lutz Popko, Thesaurus Linguae Aegyptiae (via AES), CC BY-SA 4.0"', '---', '',
           f'# {TITLE}: Egyptian text', '',
           'The story in transliteration, line by line as it stands on the papyrus (Papyrus Chester Beatty I, '
           'recto, pages 1 to 16). Each line is numbered page,line, as in Gardiner\'s hieroglyphic edition, and '
           'the link before a line opens the page of Gardiner\'s book where it starts.', '',
           'The transliteration is by Lutz Popko for the Thesaurus Linguae Aegyptiae, taken from the open '
           '[AES corpus](https://github.com/simondschweitzer/aes) and used under the '
           '[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) licence; this note may be shared on '
           'the same terms. Signs used: [ ] restored where the papyrus is damaged, 〈 〉 left out by the scribe '
           'and added, { } written by the scribe but superfluous, ( ) understood but not written, ⸮ ? doubtful, '
           '⸢ ⸣ partly damaged. Dots and commas inside words mark word endings (.pl plural, .du dual, =f "his", '
           '=s "her").', '',
           f'English: [[{TITLE} (English)]] · reading version: [[{TITLE} (English, reading)]] · names: {KEY}', '',
           '## Pages', '', ' · '.join(f'[[#Page {p}|{p}]]' for p in pages), '']
    cur = None
    for (p, l), ws in ls.items():
        if p != cur:
            out += [f'## Page {p}', '']
            cur = p
        if (p, l) in starts:
            out += [scan_link(starts[(p, l)]), '']
        out += [f'**{p},{l}** ' + ' '.join(ws) + f' ^l{p}-{l}', '']
    write(os.path.join(VAULT, 'Egyptian text', f'{TITLE} (Egyptian).md'), '\n'.join(out))


def english_notes(rows):
    refs = sentence_refs(rows)
    secs = english()
    n = sum(len(ps) for _, ps in secs)
    num = ['---', f'title: "{TITLE}"', 'translated_from: "Papyrus Chester Beatty I, Egyptian text in Gardiner (1932)"',
           'translator: "Claude, for this project"', f'sections: {len(secs)}', f'paragraphs: {n}', '---', '',
           f'# {TITLE}', '',
           f'A plain English translation made directly from the Late Egyptian text in [[{TITLE} (Egyptian)]]. '
           'The number before each paragraph is the papyrus page and line where it starts, so 5,3 is page 5, line 3. '
           'The section headings are ours; the papyrus runs on without breaks. Square brackets mark words lost in '
           'gaps in the papyrus and restored by editors; (?) marks a word whose meaning is uncertain. Names are in '
           f'Egyptian; {KEY} gives the familiar Greek forms (Horus, Seth, Isis, Osiris). Reading version without '
           f'numbers: [[{TITLE} (English, reading)]].', '', '## Sections', '']
    num.append(' · '.join(f'[[#{t}|{t}]]' for t, _ in secs))
    num.append('')
    read = ['---', f'title: "{TITLE}"', '---', '', f'# {TITLE}', '',
            f'*Reading version. The same translation as [[{TITLE} (English)]], without line numbers. '
            f'Familiar forms of the names: {KEY}.*', '']
    for t, ps in secs:
        num += [f'## {t}', '']
        read += [f'## {t}', '']
        for s, text in ps:
            p, l = refs[s]
            num += [f'**{p},{l}** {text} ^s{s}', '']
            read += [text, '']
    write(os.path.join(VAULT, f'{TITLE} (English).md'), '\n'.join(num))
    write(os.path.join(VAULT, f'{TITLE} (English, reading).md'), '\n'.join(read))
    return secs


def main():
    rows = tokens()
    egyptian_note(rows)
    secs = english_notes(rows)
    # Sanity checks: paragraphs in order, every sentence covered by some paragraph.
    firsts = [s for _, ps in secs for s, _ in ps]
    assert firsts == sorted(firsts) and firsts[0] == 1, 'paragraphs out of order'
    assert max(s for s, _, _ in rows) >= firsts[-1]
    print(f'{len(rows)} words, {len(lines(rows))} papyrus lines, {len(secs)} sections, {len(firsts)} paragraphs')


if __name__ == '__main__':
    main()
