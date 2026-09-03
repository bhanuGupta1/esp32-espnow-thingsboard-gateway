"""Convert a project Markdown document to .docx.

Not a general Markdown converter - it handles exactly the constructs these
documents use: headings, tables, fenced code, images, bullets, numbered lists,
blockquotes, rules, and inline bold/code.

    python tools/md2docx.py REPORT.md REPORT.docx
"""

import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

SRC = sys.argv[1]
OUT = sys.argv[2]
BASE = os.path.dirname(os.path.abspath(SRC))

# Portrait phone photos need a tighter cap than landscape screenshots, or a
# single figure eats a whole page.
PHOTO_WIDTH = Inches(3.6)
SCREENSHOT_WIDTH = Inches(6.0)


def add_runs(paragraph, text):
    """Emit inline **bold** and `code` as separate runs."""
    for part in re.split(r"(\*\*.+?\*\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
        else:
            paragraph.add_run(part)


def main():
    doc = Document()

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(8)

    with open(SRC, encoding="utf-8") as handle:
        lines = handle.read().split("\n")

    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
