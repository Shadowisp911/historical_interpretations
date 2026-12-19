import sys, csv, re, unicodedata, difflib, glob, json, os
# usage: align.py murray_book.md tsv_glob... -> json of flagged lines
mfile, tsvs = sys.argv[1], sys.argv[2:]
def strip(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c)[0] == 'L')
    return unicodedata.normalize('NFC', s).lower().replace('ς','σ')
APOS = "ʼ’᾽'᾿`΄"
def norm(s):
    s = unicodedata.normalize('NFC', s)
    for a in APOS: s = s.replace(a, '’')
    s = re.sub(r'[“”"«»]', '', s)
    s = s.replace(';', ';').replace('·', '·')
    s = re.sub(r'\s+\d+\s*$', '', s)
    return re.sub(r'\s+', ' ', s).strip()
mur = []
for line in open(mfile, encoding='utf-8'):
    m = re.match(r'^`(\d+)` (.*) \^l\d+$', line.rstrip('\n'))
    if m: mur.append((int(m.group(1)), m.group(2)))
ocr = []  # (page, text, bbox)
for t in tsvs:
    page = re.search(r'(\d+)\.tsv$', t).group(1)
    rows = list(csv.DictReader(open(t, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    lines = {}
    for r in rows:
        if r['level'] != '5' or not r['text'].strip(): continue
        k = (r['block_num'], r['par_num'], r['line_num'])
        L = lines.setdefault(k, {'w': [], 'x0': 1e9, 'y0': 1e9, 'x1': 0, 'y1': 0})
        x, y, w, h = map(int, (r['left'], r['top'], r['width'], r['height']))
        L['w'].append((x, r['text'])); L['x0'] = min(L['x0'], x); L['y0'] = min(L['y0'], y)
        L['x1'] = max(L['x1'], x+w); L['y1'] = max(L['y1'], y+h)
    for k, L in sorted(lines.items(), key=lambda kv: kv[1]['y0']):
        txt = ' '.join(w for _, w in sorted(L['w']))
        ocr.append((page, txt, (L['x0'], L['y0'], L['x1'], L['y1'])))
# sequential alignment: for each murray line, search window ahead in ocr
res = []; j = 0
for n, mt in mur:
    ms = strip(mt); best = (0, None)
    for k in range(j, min(j+40, len(ocr))):
        r = difflib.SequenceMatcher(None, ms, strip(ocr[k][1])).ratio()
        if r > best[0]: best = (r, k)
        if r >= 0.8: break
    r, k = best
    if k is None or r < 0.5:
        res.append({'n': n, 'murray': mt, 'ocr': None, 'ratio': r}); continue
    j = k + 1
    page, ot, bb = ocr[k]
    # trim junk before first Greek word matching start & trailing line number
    a, b = norm(mt), norm(ot)
    res.append({'n': n, 'murray': mt, 'ocr': ot, 'page': page, 'bbox': bb, 'ratio': round(r,3), 'same': a == b, 'same_letters': strip(mt) == strip(ot)})
json.dump(res, open(sys.argv[0].replace('align.py','') + 'last.json', 'w'), ensure_ascii=False)
tot = len(res); same = sum(1 for x in res if x.get('same')); sl = sum(1 for x in res if x.get('same_letters')); miss = sum(1 for x in res if x['ocr'] is None)
print(tot, 'exact', same, 'letters-equal', sl, 'unmatched', miss)
