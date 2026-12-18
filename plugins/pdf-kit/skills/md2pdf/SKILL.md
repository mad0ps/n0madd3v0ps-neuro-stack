---
name: md2pdf
description: Use when turning a markdown file into a PDF - a dark full-bleed theme for reading on screens and tablets, or a light A4 theme for print, clients and legal documents. Also when asked for a PDF "in the terminal colours", a printable PDF, or a check that a generated PDF has no broken pages.
---

# md2pdf: markdown to a styled PDF

Converts a markdown file to a PDF with WeasyPrint. Two themes:

- **Dark** (default): the Claude Code terminal palette, green prose, white bold, background to every edge with a 14 mm inset for text. For screens and tablets.
- **Light** (`--light`): white A4, Trebuchet, blue accents. For print, clients and legal documents.

Pipeline: markdown (Python `markdown`) → HTML → WeasyPrint → PDF.

## Requirements

- Python 3 with the `markdown` package and WeasyPrint: `pip install markdown WeasyPrint`. WeasyPrint also needs system libraries (Pango); see its [installation guide](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html).
- For the check step: `pdftoppm` (from poppler) and Pillow (`pip install Pillow`).
- If `import markdown` fails, the default `python3` may simply be a different interpreter than the one the packages went into. Find one that has them before installing anything: try `python3.13`, `python3.12`, `python3.11` with `-c "import markdown, PIL"`. Don't run it with `-I`: that hides the user site-packages where pip `--user` installs go.

## Build

Run this skill's `python3 md2pdf.py INPUT.md OUTPUT.pdf` by its absolute path (the script sits next to this SKILL.md).

| # | Option | Effect |
|---|---|---|
| 1 | `--light` | Light theme instead of dark |
| 2 | `--title "Text"` | Document title (default: the input file name) |
| 3 | `--lang ru` | Document language, used for hyphenation (default: `en`) |

It writes `OUTPUT.pdf` and a sibling `OUTPUT.theme.html` (the intermediate HTML, for debugging).

## Check before you call it done

Pixel checks catch what eyeballing misses, and a page-by-page read catches what pixel checks miss. Do both.

1. Rasterize every page into a temporary folder: `pdftoppm -png -r 100 OUTPUT.pdf <tmpdir>/page`
2. Run this skill's `python3 pdf_check.py dark '<tmpdir>/page*.png'` (or `light`) by its absolute path. Exit code 0 means every page passed: corners are dark (dark theme, full bleed) or white (light theme), and no text escaped a fenced code block. Exit code 1 lists the failing pages.
3. Look at every rasterized page, not just the first, and confirm:
   - nested lists really nest instead of collapsing into one run-on line;
   - tables fit the page width;
   - non-Latin scripts (Cyrillic, Thai, …) show real glyphs, not empty boxes;
   - no heading or caption is left at the bottom of a page with its text or table on the next one;
   - no half-empty pages, and nothing overlaps.

## What the script already guarantees

- **WeasyPrint, not Chrome.** Only WeasyPrint supports `@page { background }` and `@page { margin }` together: full-bleed colour and a per-page inset. Chrome's print-to-PDF clips the background to the margin box.
- **Headings stay with their content.** Headings glue to the next block; tables may split across pages with a repeating header row, but a row never splits.
- **Code blocks wrap, never spill.** `pre` uses `white-space: pre-wrap` and `overflow-wrap: break-word`. Don't add `overflow-x: auto`: a PDF has nothing to scroll, so long lines would run off the block into the margin.
- **A4 on every page.**

## Writing markdown that renders well

- A list right after a paragraph ("Steps:" followed by "1. …") is fine: GitHub renders it as a list, python-markdown would glue it into the paragraph, so the script inserts the missing blank line first. As on GitHub, an ordered list interrupts a paragraph only when it starts at 1.
- Indent nested list items by **4 spaces**. Python-markdown needs 4; with 3 the sub-items collapse into the parent line. Both pixel checks still pass in that case, which is why step 3 above exists.
- Wide tables (8+ columns) don't fit A4 portrait: the right columns get cut off. Turn each row into a short section (a heading plus a list of fields) instead.

## Palettes

| # | Token | Dark | Light | Used for |
|---|---|---|---|---|
| 1 | BG | `#1c2737` | `#ffffff` | page background |
| 2 | FG | `#a8ce4a` | `#1a1a1a` | body text |
| 3 | BOLD | `#f2f3f4` | `#111111` | headings, bold |
| 4 | LINK | `#a6ade0` | `#2563eb` | links |
| 5 | MUTED | `#8a8d93` | `#64748b` | italics, secondary text |
| 6 | RULE | `#334150` | `#e2e8f0` | borders, rules |
| 7 | CODEBG | `#22303f` | `#f1f5f9` | code background |
| 8 | THBG | `#243141` | `#f1f5f9` | table header |
| 9 | ZEBRA | `#1f2b3b` | `#fafbfc` | table row stripe |

## Tuning

`PAGE_MARGIN` (inset, default `14mm`), `PAGE_SIZE` (default `A4`), `FONT_SIZE` (default `14px`) and the colour constants sit at the top of `md2pdf.py`. Change colours only on request: `pdf_check.py` reads them from the same file, so a change there is picked up by the check too.
