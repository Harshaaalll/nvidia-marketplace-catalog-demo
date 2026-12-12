"""The demo documents quote the recorded Claude Desktop answers word for word.

The transcripts in demo/transcripts/ are the record, kept as copied (tabs between table columns). The
documents show the same answers as Markdown quotes, with the tab-separated rows as Markdown tables. These
tests compare the text of every line and every table cell. They need no PDFs.
"""
import re
from pathlib import Path

import pytest

DEMO = Path(__file__).resolve().parents[1] / "demo"
ALL = ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q3_sales"]
FIVE = ["Q1", "Q2", "Q3", "Q4", "Q5"]
SEPARATOR_ROW = re.compile(r"^\|( --- \|)+$")


def _text(path: Path) -> str:
    """The file's text with one kind of line ending. Nothing else is changed."""
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def recorded_cells(name: str) -> list[list[str]]:
    """The transcript as rows of cells: one row per line, one cell per tab-separated part."""
    lines = _text(DEMO / "transcripts" / f"{name}.txt").split("\n")
    return [[cell.strip() for cell in line.split("\t")] for line in lines if line.strip()]


def quoted_cells(document: str, name: str) -> list[list[str]]:
    """The quote that follows the line naming the transcript file, as rows of cells."""
    lines = _text(DEMO / document).split("\n")
    anchors = [i for i, line in enumerate(lines) if f"`demo/transcripts/{name}.txt`" in line]
    assert len(anchors) == 1, f"{document} must name {name}.txt exactly once"
    start = next(i for i in range(anchors[0] + 1, len(lines)) if lines[i].startswith(">"))
    assert not any(line.strip() for line in lines[anchors[0] + 1:start]), "nothing may sit between the two"
    rows = []
    for line in lines[start:]:
        if not line.startswith(">"):
            break
        content = line[1:].strip()
        if not content or SEPARATOR_ROW.match(content):
            continue
        if content.startswith("|") and content.endswith("|"):
            rows.append([cell.strip() for cell in content[1:-1].split("|")])
        else:
            rows.append([content])
    return rows


@pytest.mark.parametrize("name", ALL)
def test_demo_queries_quotes_each_transcript_word_for_word(name):
    assert quoted_cells("demo_queries.md", name) == recorded_cells(name)


@pytest.mark.parametrize("name", FIVE)
def test_demo_pack_quotes_the_five_recorded_answers_word_for_word(name):
    assert quoted_cells("demo_pack.md", name) == recorded_cells(name)


@pytest.mark.parametrize("name, columns, rows", [("Q2", 4, 14), ("Q3", 3, 5), ("Q4", 6, 4)])
def test_tables_keep_every_row_and_column(name, columns, rows):
    table = [row for row in recorded_cells(name) if len(row) > 1]
    assert len(table) == rows and all(len(row) == columns for row in table)
    for document in ("demo_queries.md", "demo_pack.md"):
        assert [row for row in quoted_cells(document, name) if len(row) > 1] == table


def test_a_changed_word_would_fail_the_comparison():
    changed = [list(row) for row in quoted_cells("demo_queries.md", "Q5")]
    changed[1][0] = changed[1][0].replace("logged", "passed")
    assert changed != recorded_cells("Q5")


@pytest.mark.parametrize("document", ["demo_queries.md", "demo_pack.md", "loom_scripts.md"])
def test_no_placeholder_is_left_in_a_demo_document(document):
    assert "@@" not in _text(DEMO / document)


def test_demo_pack_does_not_claim_a_website_deployment():
    pack = _text(DEMO / "demo_pack.md")
    assert "It is not on their website" in pack
    assert "Nothing is sent" in pack  # follow-ups are a local log file today
