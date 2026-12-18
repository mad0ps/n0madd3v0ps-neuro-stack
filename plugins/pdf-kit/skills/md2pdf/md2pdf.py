#!/usr/bin/env python3
"""
md2pdf.py - markdown -> styled PDF (dark theme by default, light with --light).

Usage:
    python3 md2pdf.py INPUT.md OUTPUT.pdf [--light] [--title "Title"] [--lang en]

Themes:
    Dark (default): Claude Code terminal palette, full-bleed dark background, 14mm inset.
    Light (--light): white A4, Trebuchet, blue accents - ready for print and clients.

Requires: markdown (pip install markdown) and WeasyPrint (pip install WeasyPrint).
Writes: OUTPUT.pdf + OUTPUT.theme.html (sibling, for debugging).
"""
import argparse
import html
import os
import pathlib
import re
import shutil
import subprocess
import sys

# --- Config -------------------------------------------------------------------
PAGE_MARGIN = "14mm"
PAGE_SIZE = "A4"
FONT_SIZE = "14px"
SANS = '"Trebuchet MS","Segoe UI",Tahoma,-apple-system,sans-serif'
MONO = '"SF Mono",Menlo,Consolas,monospace'

# --- Dark theme palette (pixel-sampled from the Claude Code terminal) --------
DARK = {
    "BG":      "#1c2737",
    "FG":      "#a8ce4a",
    "BOLD":    "#f2f3f4",
    "LINK":    "#a6ade0",
    "MUTED":   "#8a8d93",
    "RULE":    "#334150",
    "CODEBG":  "#22303f",
    "QUOTEBG": "#212d3e",
    "QUOTEBR": "#46536a",
    "QUOTEFG": "#c2c7d2",
    "THBG":    "#243141",
    "ZEBRA":   "#1f2b3b",
}

# --- Light theme palette (print / clients) ------------------------------------
LIGHT = {
    "BG":      "#ffffff",
    "FG":      "#1a1a1a",
    "BOLD":    "#111111",
    "LINK":    "#2563eb",
    "MUTED":   "#64748b",
    "RULE":    "#e2e8f0",
    "CODEBG":  "#f1f5f9",
    "QUOTEBG": "#f8fafc",
    "QUOTEBR": "#cbd5e1",
    "QUOTEFG": "#334155",
    "THBG":    "#f1f5f9",
    "ZEBRA":   "#fafbfc",
}


LIST_ITEM = re.compile(r"^ {0,3}(?:[-*+]|(\d+)[.)])\s+\S")
FENCE = re.compile(r"^\s*(?:```|~~~)")


def separate_lists(md):
    """Insert the blank line python-markdown needs before a list that follows a paragraph.

    GitHub renders "Steps:\\n1. ..." as a list; python-markdown glues it into the paragraph.
    Like GitHub, an ordered list interrupts a paragraph only when it starts at 1, so a wrapped
    line such as "2026. And then" stays prose. Fenced code blocks are left untouched.
    """
    out, in_fence, prev = [], False, ""
    for line in md.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence:
            item = LIST_ITEM.match(line)
            prev_is_text = prev.strip() and not LIST_ITEM.match(prev) and not prev.lstrip().startswith(("|", ">", "#"))
            if item and prev_is_text and item.group(1) in (None, "1"):
                out.append("")
        out.append(line)
        prev = line
    return "\n".join(out) + "\n"


def find_weasyprint():
    """Return the WeasyPrint CLI path, or exit with an install hint."""
    for candidate in ("~/.local/bin/weasyprint", "~/local/bin/weasyprint"):
        path = os.path.expanduser(candidate)
        if pathlib.Path(path).is_file():
            return path
    found = shutil.which("weasyprint")
    if found:
        return found
    sys.exit("ERROR: WeasyPrint not found. Install: pip install WeasyPrint")


def css(theme="dark"):
    """Generate CSS for the chosen theme."""
    c = DARK if theme == "dark" else LIGHT
    is_dark = theme == "dark"

    # @page background paints the whole sheet including margins:
    # full-bleed colour AND the same content inset on every page.
    bg_rule = f"@page {{ size: {PAGE_SIZE}; margin: {PAGE_MARGIN}; background: {c['BG']}; }}"

    return f"""
{bg_rule}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; background: {c['BG']}; }}
body {{ color: {c['FG']}; font-family: {SANS}; font-size: {FONT_SIZE}; line-height: 1.55; hyphens: auto; }}

/* Headings - glue to the following block, never orphaned */
h1 {{ font-size: 1.85rem; color: {c['BOLD']}; margin: 0 0 .35em; font-weight: 700;
  border-bottom: 2px solid {c['FG'] if is_dark else c['LINK']}; padding-bottom: .25em;
  page-break-after: avoid; break-after: avoid; }}
h2 {{ font-size: 1.3rem; color: {c['BOLD']}; margin: 1.35em 0 .4em; font-weight: 700;
  border-bottom: 1px solid {c['RULE']}; padding-bottom: .15em;
  page-break-after: avoid; break-after: avoid; }}
h3 {{ font-size: 1.08rem; color: {c['BOLD']}; margin: 1.15em 0 .35em; font-weight: 700;
  page-break-after: avoid; break-after: avoid; }}
h4 {{ font-size: 1rem; color: {c['FG']}; margin: 1em 0 .3em; font-weight: 700;
  page-break-after: avoid; break-after: avoid; }}

/* Keep a heading glued to the block that follows it */
h1+p, h2+p, h3+p, h4+p,
h1+ul, h2+ul, h3+ul, h4+ul,
h1+table, h2+table, h3+table, h4+table {{ page-break-before: avoid; break-before: avoid; }}
h2+p, h3+p, h4+p {{ page-break-after: avoid; break-after: avoid; }}

p, li, td {{ orphans: 2; widows: 2; }}
strong, b {{ color: {c['BOLD']}; font-weight: 700; }}
em, i {{ color: {c['MUTED']}; }}
a {{ color: {c['LINK']}; text-decoration: none; }}
ul, ol {{ margin: .3em 0 .75em; padding-left: 1.35em; }}
li {{ margin: .25em 0; }}
li::marker {{ color: {c['MUTED']}; }}

/* Inline code. No hyphenation inside code: a hyphen added at a line break would corrupt copied commands. */
code {{ font-family: {MONO}; font-size: .85em; color: {c['FG']}; background: {c['CODEBG']};
  padding: .06em .34em; border-radius: 4px; hyphens: manual; }}

/* Code blocks - wrap, never spill. No overflow-x: auto (a PDF has nothing to scroll). */
pre {{ background: {c['CODEBG']}; border: 1px solid {c['RULE']}; border-radius: 6px; padding: .8em 1em;
  white-space: pre-wrap; overflow-wrap: break-word; page-break-inside: avoid; hyphens: manual; }}
pre code {{ background: none; padding: 0; color: {c['FG']};
  white-space: inherit; overflow-wrap: inherit; }}

/* Tables - may split across pages, header repeats, rows don't split */
table {{ border-collapse: collapse; width: 100%; margin: .85em 0; font-size: .86rem; break-inside: auto; }}
thead {{ display: table-header-group; }}
tr {{ break-inside: avoid; page-break-inside: avoid; }}
th, td {{ border: 1px solid {c['RULE']}; padding: .42em .55em; text-align: left; vertical-align: top; break-inside: avoid; }}
th {{ background: {c['THBG']}; color: {c['BOLD']}; font-weight: 700; }}
tr:nth-child(even) td {{ background: {c['ZEBRA']}; }}

/* Horizontal rule */
hr {{ border: none; border-top: 1px solid {c['RULE']}; margin: 1.35em 0; }}

/* Blockquote */
blockquote {{ border-left: 3px solid {c['QUOTEBR']}; margin: .85em 0; padding: .5em 1em;
  background: {c['QUOTEBG']}; border-radius: 0 5px 5px 0; }}
blockquote, blockquote p, blockquote strong {{ color: {c['QUOTEFG']}; }}
""".strip()


def build(md_path, pdf_path, title="Document", theme="dark", lang="en"):
    """Convert a markdown file to a styled PDF."""
    import markdown

    weasy = find_weasyprint()
    md = separate_lists(pathlib.Path(md_path).read_text(encoding="utf-8"))
    bodyhtml = markdown.markdown(md, extensions=["tables", "extra", "sane_lists", "toc"])
    page = (f'<!DOCTYPE html><html lang="{html.escape(lang)}"><head><meta charset="utf-8">'
            f'<title>{html.escape(title)}</title><style>{css(theme)}</style></head>'
            f'<body>{bodyhtml}</body></html>')

    # Intermediate HTML, kept next to the PDF for debugging
    htmlf = pathlib.Path(pdf_path).with_suffix(".theme.html")
    htmlf.write_text(page, encoding="utf-8")

    # WeasyPrint supports @page background + margins together (full-bleed + per-page inset)
    subprocess.run([weasy, str(htmlf), str(pdf_path)], check=True, capture_output=True)
    return pdf_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert markdown to a styled PDF")
    parser.add_argument("input", help="input .md file")
    parser.add_argument("output", help="output .pdf file")
    parser.add_argument("--light", action="store_true", help="light theme (print, clients)")
    parser.add_argument("--title", default=None, help="document title (default: input file name)")
    parser.add_argument("--lang", default="en", help="document language for hyphenation, e.g. en, ru (default: en)")
    args = parser.parse_args()

    title = args.title or pathlib.Path(args.input).stem
    theme = "light" if args.light else "dark"
    print(f"built: {build(args.input, args.output, title, theme, args.lang)}")
