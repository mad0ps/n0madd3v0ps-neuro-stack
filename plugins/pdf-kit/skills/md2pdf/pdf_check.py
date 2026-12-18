#!/usr/bin/env python3
"""Pixel checks for PDFs rendered by md2pdf.py. Rasterize first: pdftoppm -png -r 100 OUT.pdf <dir>/page

Usage:  python3 pdf_check.py dark|light '<dir>/page*.png'   (needs Pillow; exit 1 if any page fails)

1. Edges: dark theme -> page corners dark (full bleed); light theme -> corners white (real margins).
2. Code-block spill: text must not escape a fenced code block. A block = rows crossed by one LONG contiguous run of the
   block colour (> 40% of the page width) over >= 20 pixel rows. Short runs are inline `code` chips, and 1-3 px tall runs
   are long inline paths: prose next to them is not a spill.
   The block colour is matched with tolerance 1: in the dark theme the table header #243141 is within 3 of the block
   background #22303f, so a looser tolerance turns every table header into a "code block".
   The scan starts 4 px right of the block, past its own 1 px border and antialiasing.

Colours come from the palettes in md2pdf.py, so the check follows any palette change.
"""
import glob
import sys

from PIL import Image

from md2pdf import DARK, LIGHT


def rgb(hex_colour):
    h = hex_colour.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def eq(p, q, t=3):
    return all(abs(a - b) <= t for a, b in zip(p, q))


if len(sys.argv) != 3 or sys.argv[1] not in ("dark", "light"):
    sys.exit("usage: python3 pdf_check.py dark|light '<dir>/page*.png'")
theme, pattern = sys.argv[1], sys.argv[2]
palette = DARK if theme == "dark" else LIGHT
BG, BLOCK = rgb(palette["BG"]), rgb(palette["CODEBG"])

bad = 0
files = sorted(glob.glob(pattern))
if not files:
    sys.exit(f"no files match {pattern}")
for f in files:
    im = Image.open(f).convert("RGB")
    w, h = im.size
    px = im.load()
    corners = [px[2, 2], px[w - 3, 2], px[2, h - 3], px[w - 3, h - 3]]
    edge_ok = max(map(max, corners)) < 80 if theme == "dark" else min(map(min, corners)) > 230
    rows, right = [], 0
    for y in range(h):
        run = best = end = 0
        for x in range(w):
            run = run + 1 if eq(px[x, y], BLOCK, 1) else 0
            if run > best:
                best, end = run, x
        if best > 0.4 * w:
            rows.append(y)
            right = max(right, end)
    spill = 0
    if len(rows) >= 20:
        spill = sum(1 for y in rows for x in range(right + 4, w) if not eq(px[x, y], BG))
    ok = edge_ok and spill == 0
    bad += not ok
    print(f"{f.split('/')[-1]}: edges {'OK' if edge_ok else 'WRONG (dark must bleed / light must be white)'}; "
          f"code blocks {'none' if len(rows) < 20 else f'{len(rows)} rows, spill {spill}'}"
          f"{'' if spill == 0 else ' TEXT ESCAPED THE BLOCK!'}")
print(f"pages {len(files)}, failed {bad}")
sys.exit(1 if bad else 0)
