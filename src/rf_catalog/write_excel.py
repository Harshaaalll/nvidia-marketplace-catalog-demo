"""Write the catalog: one Excel workbook, plus CSV exports. openpyxl and the csv module only."""
from __future__ import annotations

import csv
import datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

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
    "A blank cell means the spec table has no row for that value. The summary may still state it: check "
    "summary_text and the Facts sheet. Blank never means 'No'.",
    "Sources: the same grid as Products. Each cell gives the file, the page and the source type of that value.",
    "Source types: table = a row of the specification table; summary = the paragraph at the top of page 1; "
    "derived = worked out by a rule, and the rule is recorded in Facts.",
    "Facts: one row per value, as printed (value_raw) and as numbers. Products and Sources are built from Facts.",
    "Facts, context column: for a value read from the summary, the clause it came from. A summary_claim_* value "
    "is only what that clause says. For example '30W' in a PoE clause is a PoE budget, not the product's power.",
    "Base mode and Super mode are separate columns (for example power_max_w and power_super_max_w).",
    "AI performance: a basis has two parts, precision (INT8, FP4) and sparsity (sparse, dense). Read ai_perf_basis, "
    "then ai_perf_basis_summary, before comparing TOPS. FP4 TFLOPS and TOPS are different units.",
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
    with _PinnedZip(out_path, "w", ZIP_DEFLATED, allowZip64=True) as archive:
        ExcelWriter(workbook, archive).write_data()
    return out_path


class _PinnedZip(ZipFile):
    """A zip whose entries all carry the pinned date, so two builds give the same file bytes."""

    def writestr(self, zinfo_or_arcname, data, compress_type=None, compresslevel=None):
        if not isinstance(zinfo_or_arcname, ZipInfo):
            info = ZipInfo(zinfo_or_arcname, date_time=PINNED_DATE.timetuple()[:6])
            info.compress_type = self.compression
            info.external_attr = 0o600 << 16
            zinfo_or_arcname = info
        super().writestr(zinfo_or_arcname, data, compress_type, compresslevel)

    def write(self, filename, arcname=None, compress_type=None, compresslevel=None):
        # openpyxl adds each worksheet from a temp file. Its file time would end up in the zip.
        self.writestr(arcname or str(filename), Path(filename).read_bytes())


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
