"""Crop the main text (above the footnote rule) from Neckel's page scans.

Usage: python3 crop.py JP2_DIR OUT_DIR PAGE [PAGE ...]
PAGE is Neckel's printed page number; leaf = page + 19 in the archive.org scan
(16324390938888bsb-11023168). Two consecutive pages can be stacked into one
image with PAGE-PAGE2 (e.g. 1-2).
"""
import sys, os
from PIL import Image

OFF = 19
PREFIX = '16324390938888bsb11023168'

def longest_run(px, w, y, thr):
    run = best = gap = 0
    for x in range(w):
        if px[x, y] < thr:
            run += 1 + gap; gap = 0; best = max(best, run)
        elif run and gap < 3:
            gap += 1
        else:
            run = gap = 0
    return best


def main_text(jp2dir, page):
    im = Image.open(os.path.join(jp2dir, f'{PREFIX}_{page+OFF:04d}.jp2')).convert('L')
    w, h = im.size
    px = im.load()
    cut = h
    # footnote rule: a thin row (below 15% of the page) with a long dark run
    for y in range(int(h * 0.15), int(h * 0.97)):
        r = longest_run(px, w, y, 175)
        if (r > w * 0.5 and longest_run(px, w, y - 5, 175) < w * 0.2
                and longest_run(px, w, y + 6, 175) < w * 0.2) or \
           (r > w * 0.3 and longest_run(px, w, y - 9, 175) < w * 0.15
                and longest_run(px, w, y + 9, 175) < w * 0.15):
            cut = y; break
    return im.crop((60, 0, min(w, 1050), min(h, cut + 4)))


def save(crops, name):
    W = max(c.size[0] for c in crops); H = sum(c.size[1] for c in crops)
    canvas = Image.new('L', (W, H), 255); y = 0
    for c in crops:
        canvas.paste(c, (0, y)); y += c.size[1]
    canvas.save(os.path.join(out, name))
    print(name, canvas.size)


jp2dir, out = sys.argv[1], sys.argv[2]
if sys.argv[3] == 'auto':
    # batch pages START..END into images no taller than 2800 px
    start, end = int(sys.argv[4]), int(sys.argv[5])
    batch, first, H = [], start, 0
    for p in range(start, end + 1):
        c = main_text(jp2dir, p)
        if batch and H + c.size[1] > int(os.environ.get("MAXH", 2800)):
            save(batch, f'b{first}-{p-1}.png'); batch, first, H = [], p, 0
        batch.append(c); H += c.size[1]
    save(batch, f'b{first}-{end}.png')
else:
    for arg in sys.argv[3:]:
        save([main_text(jp2dir, int(p)) for p in arg.split('-')], f'p{arg}.png')
