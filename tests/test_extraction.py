"""Golden values: 44 reference values from the datasheet notes; N checked by hand.

Each value has its file and page (docs/datasheet_notes.md, section 6). N is filled in at Checkpoint 3.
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
