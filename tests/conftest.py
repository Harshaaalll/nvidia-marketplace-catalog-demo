"""Shared fixtures. The pipeline tests need the 20 datasheet PDFs, which are not committed."""
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = REPO_ROOT / "data" / "datasheets"


@pytest.fixture(scope="session")
def pdf_dir() -> Path:
    if len(list(PDF_DIR.glob("*.pdf"))) != 20:
        pytest.skip("The 20 datasheet PDFs are not in data/datasheets/ (they are not committed).")
    return PDF_DIR


@pytest.fixture(scope="session")
def catalog(pdf_dir):
    from rf_catalog.pipeline import build_catalog

    return build_catalog(pdf_dir)


@pytest.fixture(scope="session")
def workbook_path(catalog, tmp_path_factory) -> Path:
    from rf_catalog.write_excel import write_workbook

    out = tmp_path_factory.mktemp("catalog") / "catalog.xlsx"
    write_workbook(catalog, out)
    return out


def read_sheet(path: Path, sheet: str) -> list[dict]:
    """Read one sheet into a list of row dicts keyed by the header row."""
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True, data_only=True)
    rows = list(workbook[sheet].iter_rows(values_only=True))
    workbook.close()
    header = list(rows[0])
    return [dict(zip(header, row)) for row in rows[1:]]


def facts_for(catalog, product_name: str, key: str | None = None):
    return [
        f for f in catalog.facts
        if f.product_name == product_name and (key is None or f.canonical_key == key)
    ]
