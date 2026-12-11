"""Command line: python -m rf_catalog build --pdf-dir data/datasheets --out catalog/nvidia_marketplace_catalog.xlsx"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .pipeline import build_catalog
from .write_excel import write_exports, write_workbook


def _print_summary(stats: dict, out_path: Path, exports: dict[str, Path]) -> None:
    print(f"PDFs read            : {stats['pdfs']} ({stats['pages']} pages)")
    print(f"Products             : {stats['products']}")
    by_type = ", ".join(f"{name} {count}" for name, count in stats["facts_by_source_type"].items())
    print(f"Facts rows           : {stats['facts']} ({by_type})")
    print(f"Printed attributes   : {stats['printed_attributes']}")
    print(f"Unmapped attributes  : {stats['unmapped_attributes']} {stats['unmapped_attribute_names'] or ''}".rstrip())
    print(f"Unparsed values      : {len(stats['unparsed_values'])}")
    for line in stats["unparsed_values"]:
        print(f"    {line}")
    print(f"Duplicate table rows : {len(stats['duplicate_rows'])}")
    print(f"Malformed table rows : {stats['malformed_rows']}")
    print("Summary patterns     : matched = found in a summary; used = resolved or checked against the table;")
    print("                       missed = found, but could not be resolved or checked")
    for name, counts in stats["summary_patterns"].items():
        print(f"    {name:<18} matched {counts['matched']:>3}   used {counts['used']:>3}   missed {counts['missed']:>3}")
    print(f"Summary clauses      : {stats['summary_clauses_total']} in total, "
          f"{stats['summary_clauses_uncovered']} not touched by any pattern")
    print(f"QA flags             : {sum(stats['qa_flags_by_type'].values())}")
    for name, count in stats["qa_flags_by_type"].items():
        print(f"    {name:<28} {count:>3}")
    print(f"Wrote                : {out_path}")
    for path in exports.values():
        print(f"                       {path}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rf_catalog", description="Datasheet PDFs in, one Excel catalog out. No LLM.")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="Build the Excel catalog and the CSV exports in one run.")
    build.add_argument("--pdf-dir", type=Path, required=True, help="Folder that holds the datasheet PDFs.")
    build.add_argument("--out", type=Path, required=True, help="Path of the Excel catalog to write.")
    build.add_argument("--config", type=Path, default=None, help="Attribute dictionary (default: config/attributes.yaml).")
    build.add_argument("--backup-dir", type=Path, default=Path("agent") / "backup_project",
                       help="Folder for the customer CSV used by the backup Claude Project.")
    args = parser.parse_args(argv)

    try:
        catalog = build_catalog(args.pdf_dir, args.config)
        out_path = write_workbook(catalog, args.out)
        exports = write_exports(catalog, args.out.parent, args.backup_dir)
    except PermissionError as error:
        print(f"ERROR: cannot write {error.filename}. Close the file in Excel (or wait for OneDrive) and run again.",
              file=sys.stderr)
        return 1
    except (FileNotFoundError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    _print_summary(catalog.stats, out_path, exports)
    return 0


if __name__ == "__main__":
    sys.exit(main())
