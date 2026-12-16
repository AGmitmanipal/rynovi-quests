"""Day 10 · Invoice detective

Three invoices in quests/day10/invoices/:
  digital.pdf  a normal PDF with real text in it
  table.pdf    line items in a table
  scan.pdf     a photo of a page: no text layer at all

Use pdfplumber (pip install pdfplumber). Run `python quest.py 10` after each TODO.
"""
import re  # noqa: F401
from pathlib import Path

import pdfplumber  # noqa: F401

INVOICES = Path(__file__).parent / "invoices"


def extract_text(path: Path) -> str:
    """TODO 10.1 · Return the text of every page joined with newlines.
    A page with no text gives None from extract_text(); treat that as ""."""
    with pdfplumber.open(path) as pdf:
        texts = []
        for page in pdf.pages:
            text = page.extract_text()
            texts.append(text if text is not None else "")
        return "\n".join(texts)


def find_total(text: str) -> float | None:
    """TODO 10.2 · Find the line "Total: Rs 12,449.00" and return 12449.0.
    Careful: "Subtotal: Rs ..." is NOT the total. Return None if there's no total.
    (hint: a regex like r"^Total: Rs ([\\d,]+\\.\\d\\d)" with re.MULTILINE, then remove the commas)"""
    pattern = r"^Total: Rs ([\\d,]+\\.\\d\\d)"
    match = re.search(pattern, text, re.MULTILINE)
    if match is None:
        return None
    return float(match.group(1).replace(",", ""))


def line_items(path: Path) -> list[dict]:
    """TODO 10.3 · Read the table on the first page and return one dict per row, skipping the header:
    {"item": "GPU hours (A100)", "qty": 12, "amount": 18000.0}"""
    result = []
    with pdfplumber.open(path) as pdf:
        page1 = pdf.pages[0]
        for table in page1.extract_tables():
            for row in table[1:]:
                result.append({
                    "item": row[0],
                    "qty": int(row[1]),
                    "amount": float(row[2].replace(",", ""))
                })
    return result


def is_scan(path: Path) -> bool:
    """TODO 10.4 · True when the PDF has no text layer (so it needs OCR or a vision model), else False."""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages():
            if page.extract_text():
                return False
    return True
