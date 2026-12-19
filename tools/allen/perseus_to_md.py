import sys, os, re, xml.etree.ElementTree as ET
src, out = sys.argv[1], sys.argv[2]
ns = '{http://www.tei-c.org/ns/1.0}'
root = ET.parse(src).getroot()
os.makedirs(out, exist_ok=True)
books = [d for d in root.iter(ns+'div') if d.get('subtype') == 'book']
total = 0
for b in books:
    n = int(b.get('n'))
    lines = []
    for l in b.iter(ns+'l'):
        txt = re.sub(r'\s+', ' ', ''.join(l.itertext())).strip()
        lines.append((l.get('n'), txt))
    total += len(lines)
    with open(os.path.join(out, f'Odyssey {n:02d} (Greek).md'), 'w', encoding='utf-8') as f:
        f.write('---\n')
        f.write(f'book: {n}\nlines: {len(lines)}\n')
        f.write('source: "A. T. Murray (ed.), Homer: The Odyssey, Loeb, 1919. Digital text: Perseus Digital Library, tlg0012.tlg002.perseus-grc2"\n')
        f.write('licence: "Greek text public domain; Perseus encoding CC BY-SA 4.0"\n')
        f.write('---\n\n')
        f.write(f'# Odyssey, Book {n}\n\n')
        f.write('Each line ends with a block id (for example `^l1`), so a translation note can link straight to a line with `[[Odyssey %02d (Greek)#^l1]]`.\n\n' % n)
        for ln, txt in lines:
            f.write(f'`{ln}` {txt} ^l{ln}\n')
print(len(books), total)
