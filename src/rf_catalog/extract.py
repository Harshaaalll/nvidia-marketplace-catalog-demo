"""Read one datasheet PDF: title, summary paragraph and every table row with its page. No LLM, no OCR."""
from __future__ import annotations

from pathlib import Path

import pdfplumber

from .model import Document, RawRow

TABLE_HEADER = ("Spec type", "Attribute", "Value")
TABLE_HEADING = "Specifications"


def _clean(cell: str | None) -> str:
    """A wrapped cell comes back with line breaks inside it. Join the lines with one space."""
    return " ".join((cell or "").split())


def extract_pdf(path: Path) -> Document:
    rows: list[RawRow] = []
    pages_without_table: list[int] = []
    malformed_rows = 0
    with pdfplumber.open(path) as pdf:
        lines = [line.strip() for line in (pdf.pages[0].extract_text() or "").splitlines() if line.strip()]
        title = lines[0] if lines else ""
        summary_lines = []
        for line in lines[1:]:
            if line == TABLE_HEADING or line.startswith(" ".join(TABLE_HEADER)):
                break
            summary_lines.append(line)
        summary = " ".join(summary_lines)

        for page_number, page in enumerate(pdf.pages, start=1):
            tables = page.extract_tables()
            if not tables:
                pages_without_table.append(page_number)
            for table in tables:
                for raw in table:
                    cells = tuple(_clean(cell) for cell in raw)
                    if cells == TABLE_HEADER:
                        continue
                    if len(cells) != 3 or not cells[1] or not cells[2]:
                        malformed_rows += 1
                        continue
                    rows.append(RawRow(page=page_number, group=cells[0], attribute=cells[1], value=cells[2]))
        page_count = len(pdf.pages)

    return Document(
        source_file=path.name, title=title, summary=summary, rows=rows, page_count=page_count,
        pages_without_table=pages_without_table, malformed_rows=malformed_rows,
    )


def extract_all(pdf_dir: Path) -> list[Document]:
    """Read every PDF in a folder, in file-name order, so the run is deterministic."""
    return [extract_pdf(path) for path in sorted(Path(pdf_dir).glob("*.pdf"), key=lambda p: p.name.lower())]
