"""Tests for md2pdf.separate_lists. Run: python3 plugins/pdf-kit/tests/test_separate_lists.py (exit 1 on failure)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "md2pdf"))
from md2pdf import separate_lists as s

cases = [
    ("ordered after paragraph", "Steps:\n1. a\n2. b", "Steps:\n\n1. a\n2. b\n"),
    ("bullets after paragraph", "text\n- a\n- b", "text\n\n- a\n- b\n"),
    ("wrapped number stays prose", "wrapped in\n2026. And then", "wrapped in\n2026. And then\n"),
    ("inside fence untouched", "```\ntext\n- a\n```", "```\ntext\n- a\n```\n"),
    ("after table untouched", "| a |\n- x", "| a |\n- x\n"),
    ("plain list untouched", "- a\n- b", "- a\n- b\n"),
    ("already separated", "para\n\n- a", "para\n\n- a\n"),
    ("nested untouched", "- a\n    - b", "- a\n    - b\n"),
    ("after heading untouched", "### H\n- a", "### H\n- a\n"),
]
fail = 0
for name, src, want in cases:
    got = s(src)
    ok = got == want
    fail += not ok
    print(("ok  " if ok else "FAIL") + f" {name}" + ("" if ok else f"\n   got={got!r}\n  want={want!r}"))
print(f"{len(cases) - fail}/{len(cases)} passed")
sys.exit(1 if fail else 0)
