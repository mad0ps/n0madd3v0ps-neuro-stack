# pdf-kit

Markdown to a styled PDF, rendered with WeasyPrint.

| # | Skill | What it does |
|---|---|---|
| 1 | [`md2pdf`](skills/md2pdf/SKILL.md) | Dark full-bleed theme for screens and tablets (default) or a light A4 theme for print (`--light`), then pixel checks for broken pages: wrong edges, text escaping code blocks |

## Install

Claude Code:

```sh
claude plugin marketplace add mad0ps/n0madd3v0ps-neuro-stack
claude plugin install pdf-kit@neuro-stack
```

OpenCode: planned.

## Requirements

- Python 3 with `markdown` and WeasyPrint: `pip install markdown WeasyPrint` (WeasyPrint also needs Pango, see its [installation guide](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html)).
- For the checks: `pdftoppm` (poppler) and Pillow.

## Use

Ask your agent for a PDF of a markdown file ("make a PDF of notes.md", "a printable version, light theme"), or run the script yourself:

```sh
python3 skills/md2pdf/md2pdf.py notes.md notes.pdf            # dark
python3 skills/md2pdf/md2pdf.py notes.md notes.pdf --light    # light
```

## License

MIT
