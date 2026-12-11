"""Write the catalog: one Excel workbook, plus CSV exports. openpyxl and the csv module only."""
from __future__ import annotations

import csv
import datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.writer.excel import ExcelWriter

from .model import FACT_COLUMNS, Catalog

# A fixed date, so two runs give the same workbook properties.
PINNED_DATE = datetime.datetime(2026, 1, 1, 0, 0, 0)
HEADER_FONT = Font(bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor="1F2937")

README_LINES = [
    "NVIDIA Marketplace product catalog. Built from 20 datasheet PDFs by code only (no LLM).",
    "Products: one row per product. Units are in the column names. A range has a _min and a _max column.",
    "A blank cell means the datasheet does not state the value. Blank never means 'No'.",
    "Sources: the same grid as Products. Each cell gives the file, the page and the source type of that value.",
    "Source types: table = a row of the specification table; summary = the paragraph at the top of page 1; "
    "derived = worked out by a rule, and the rule is recorded in Facts.",
    "Facts: one row per value, as printed (value_raw) and as numbers. Products and Sources are built from Facts.",
    "Base mode and Super mode are separate columns (for example power_max_w and power_super_max_w).",
    "AI performance: read ai_perf_basis before comparing TOPS. FP4 TFLOPS and TOPS are different units.",
    "Temperatures: op_temp_* is the whole device (ambient). module_tj_max_c and module_ttp_max_c are module limits.",
    "Attributes: the meaning, unit and tier of every column. Relationships: links between products. "
    "QA_Flags: conflicts, gaps and notes, each with its audience (customer or sales).",
]


def _write_sheet(workbook: Workbook, title: str, header: list[str], rows: list[list], freeze: str = "A2",
                 max_width: int = 60) -> None:
    sheet = workbook.create_sheet(title)
    sheet.append(header)
    for row in rows:
        sheet.append(row)
    for cell in sheet[1]:
        cell.font, cell.fill = HEADER_FONT, HEADER_FILL
        cell.alignment = Alignment(vertical="top", wrap_text=False)
    sheet.freeze_panes = freeze
    if rows:
        sheet.auto_filter.ref = sheet.dimensions
    for index, name in enumerate(header, start=1):
        longest = max([len(str(name))] + [len(str(row[index - 1])) for row in rows if row[index - 1] is not None])
        sheet.column_dimensions[get_column_letter(index)].width = min(max(longest + 2, 8), max_width)


def _dict_rows(rows: list[dict], header: list[str]) -> list[list]:
    return [[row.get(column) for column in header] for row in rows]


def write_workbook(catalog: Catalog, out_path: Path) -> Path:
    workbook = Workbook()
    readme = workbook.active
    readme.title = "README"
    readme.append(["How to read this workbook"])
    readme["A1"].font = Font(bold=True, size=13)
    for line in README_LINES:
        readme.append([line])
    readme.column_dimensions["A"].width = 140

    _write_sheet(workbook, "Products", catalog.product_columns,
                 _dict_rows(catalog.products, catalog.product_columns), freeze="C2", max_width=40)
    _write_sheet(workbook, "Sources", catalog.product_columns,
                 _dict_rows(catalog.sources, catalog.product_columns), freeze="C2", max_width=40)
    _write_sheet(workbook, "Facts", FACT_COLUMNS, [fact.as_row() for fact in catalog.facts])
    for title, rows in (("Attributes", catalog.attributes), ("Relationships", catalog.relationships),
                        ("QA_Flags", catalog.qa_flags)):
        header = list(rows[0]) if rows else ["(no rows)"]
        if title == "QA_Flags":
            header = ["flag_type", "audience", "product_id", "product_name", "canonical_key", "message",
                      "source_file", "page"]
        _write_sheet(workbook, title, header, _dict_rows(rows, header), max_width=90)

    workbook.properties.creator = "rf_catalog"
    workbook.properties.lastModifiedBy = "rf_catalog"
    workbook.properties.created = PINNED_DATE
    workbook.properties.modified = PINNED_DATE

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # openpyxl's save() stamps the current time. Writing through ExcelWriter keeps the pinned dates.
    with ZipFile(out_path, "w", ZIP_DEFLATED, allowZip64=True) as archive:
        ExcelWriter(workbook, archive).write_data()
    return out_path


def _write_csv(path: Path, header: list[str], rows: list[list]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    return path


def write_exports(catalog: Catalog, catalog_dir: Path, backup_dir: Path) -> dict[str, Path]:
    """CSV copies for the agent: products, facts, and a customer file with a source column beside every value."""
    columns = catalog.product_columns
    paths = {
        "products": _write_csv(Path(catalog_dir) / "products.csv", columns, _dict_rows(catalog.products, columns)),
        "facts": _write_csv(Path(catalog_dir) / "facts.csv", FACT_COLUMNS, [fact.as_row() for fact in catalog.facts]),
    }
    header = [name for column in columns for name in (column, f"{column}__source")]
    rows = [
        [cell for column in columns for cell in (product[column], source[column])]
        for product, source in zip(catalog.products, catalog.sources)
        if product["lifecycle_status"] != "EOL"
    ]
    paths["products_customer"] = _write_csv(Path(backup_dir) / "products_customer.csv", header, rows)
    return paths
