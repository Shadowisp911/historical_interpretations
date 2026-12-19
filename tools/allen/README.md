# Converting the Odyssey notes to Allen's text

How the Greek notes in `historical_notes/Greek/Odyssey/Greek text/` are converted from Murray's digital text to T. W. Allen's Oxford edition. There is no clean digital Allen, so each book is checked by eye against the scans.

1. Download the page images of Allen's volume from the Internet Archive (`homerioperarecog03homeuoft` for Books 1–12, `homerioperarecog04homeuoft` for 13–24; the `_jp2.zip` file has the best resolution) and convert the pages for the book to PNG.
2. OCR them with Tesseract's Ancient Greek model (`tesseract page.png out -l grc --psm 6 tsv`). The OCR is only a guide.
3. `align.py` matches each Murray line to an OCR line and records which scan page it is on. `diffs.py` lists likely differences, and `view.py` crops each page for reading.
4. Read every page against Murray's lines and write each line that differs, as Allen prints it, to a tab-separated edits file (`line<TAB>text`).
5. `build_allen.py` writes the book note (with page links to the scans) and the "Allen vs Murray" note.

The scripts have hard-coded `/tmp` paths from the session that first used them; adjust before reuse.
