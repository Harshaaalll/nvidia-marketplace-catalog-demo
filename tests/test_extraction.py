"""Golden values: 44 reference values from the datasheet notes, plus a check of every table value.

Each reference value has its file and page (docs/datasheet_notes.md, section 6). The last test checks that
every table value is in the text of its cited PDF page. Both checks are automatic.
"""
import csv
from pathlib import Path

import pytest

GOLDEN_PATH = Path(__file__).parent / "golden_values.csv"
with GOLDEN_PATH.open(encoding="utf-8", newline="") as handle:
    GOLDEN = list(csv.DictReader(handle))


def test_there_are_44_golden_values():
    assert len(GOLDEN) == 44


@pytest.mark.parametrize("row", GOLDEN, ids=[f"{g['product']} | {g['attribute_printed']}" for g in GOLDEN])
def test_golden_value(catalog, row):
    matches = [
        f for f in catalog.facts
        if f.product_name == row["product"]
        and f.attribute_printed == row["attribute_printed"]
        and f.source_type == "table"
    ]
    assert len(matches) == 1, f"expected one table fact, found {len(matches)}"
    fact = matches[0]
    assert fact.value_raw == row["value_raw"]
    assert fact.source_file == row["source_file"]
    assert fact.page == int(row["page"])


def test_wrapped_attribute_name_is_joined(catalog):
    names = {f.attribute_printed for f in catalog.facts}
    assert "Max AI Performance, Super mode (TOPS)" in names
    assert not any("\n" in f.attribute_printed or "\n" in f.value_raw for f in catalog.facts)


def test_no_header_rows_in_facts(catalog):
    assert not any(f.attribute_printed == "Attribute" or f.value_raw == "Value" for f in catalog.facts)


def test_table_row_count(catalog):
    assert sum(1 for f in catalog.facts if f.source_type == "table") == 466


# ---------- every table value is on its cited page ----------

def _flat(text: str) -> str:
    """Join wrapped lines and collapse spaces. Nothing else is changed."""
    return " ".join((text or "").split())


def test_every_table_value_is_found_on_its_cited_page(catalog, pdf_dir):
    """Hard rule 2, checked against the PDFs: value_raw must be in the text of the cited page of the cited file.

    One rule for every row. No row has a special case.
    """
    import pdfplumber

    table_facts = [f for f in catalog.facts if f.source_type == "table"]
    pages: dict[tuple[str, int], str] = {}
    for source_file in sorted({f.source_file for f in table_facts}):
        with pdfplumber.open(pdf_dir / source_file) as pdf:
            for number, page in enumerate(pdf.pages, start=1):
                pages[(source_file, number)] = _flat(page.extract_text())
    missing = [f"{f.source_file} p.{f.page} | {f.attribute_printed} | {f.value_raw}"
               for f in table_facts if _flat(f.value_raw) not in pages.get((f.source_file, f.page), "")]
    assert len(table_facts) == 466
    assert not missing, f"{len(missing)} of {len(table_facts)} table values are not on their cited page:\n" + "\n".join(missing)
