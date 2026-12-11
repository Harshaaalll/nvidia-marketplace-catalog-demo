"""Catalog shape and rules: sources, modes, 'not stated', summary facts, QA flags, determinism."""
import re

from openpyxl import load_workbook

from conftest import facts_for, read_sheet

SOURCE_CELL = re.compile(r"^.+\.pdf, p\.\d+ \((table|summary|derived)\)$")
CUSTOMER_FLAGS = {"summary_vs_table_conflict", "non_comparable_basis", "vendor_claim_check"}
SALES_FLAGS = {
    "lifecycle_eol", "variant_not_in_catalog", "missing_core_spec", "derived_value",
    "unmapped_attribute", "summary_only_fact", "no_table_on_page", "unresolved_reference",
}
NVIDIA_COUNT, PARTNER_COUNT = 15, 5


def product(catalog, name: str) -> dict:
    rows = [p for p in catalog.products if p["product_name"] == name]
    assert len(rows) == 1, f"{name}: {len(rows)} rows"
    return rows[0]


def flags(catalog, flag_type: str, name: str | None = None) -> list[dict]:
    return [
        f for f in catalog.qa_flags
        if f["flag_type"] == flag_type and (name is None or f["product_name"] == name)
    ]


# ---------- shape ----------

def test_twenty_products_one_row_each(catalog):
    assert len(catalog.products) == 20
    assert len({p["product_id"] for p in catalog.products}) == 20
    assert [p["product_id"] for p in catalog.products] == sorted(p["product_id"] for p in catalog.products)


def test_workbook_sheets_in_order(workbook_path):
    workbook = load_workbook(workbook_path, read_only=True)
    assert workbook.sheetnames == [
        "README", "Products", "Sources", "Facts", "Attributes", "Relationships", "QA_Flags",
    ]
    workbook.close()


def test_every_fact_records_its_source(catalog):
    for fact in catalog.facts:
        assert fact.source_file.endswith(".pdf")
        assert fact.page >= 1
        assert fact.source_type in {"table", "summary", "derived"}
        assert fact.value_raw != ""
        if fact.source_type == "derived":
            assert fact.derivation_rule, f"derived fact without a rule: {fact.canonical_key}"
        else:
            assert not fact.derivation_rule


def test_products_and_sources_match_cell_for_cell(workbook_path):
    products = read_sheet(workbook_path, "Products")
    sources = read_sheet(workbook_path, "Sources")
    assert len(products) == len(sources) == 20
    assert list(products[0]) == list(sources[0])
    for product_row, source_row in zip(products, sources):
        for column, value in product_row.items():
            source = source_row[column]
            if value is None:
                assert source is None, f"{column}: a source without a value"
            else:
                assert source and SOURCE_CELL.match(source), f"{column}: value {value!r} has source {source!r}"


def test_facts_sheet_matches_the_fact_list(catalog, workbook_path):
    assert len(read_sheet(workbook_path, "Facts")) == len(catalog.facts)


def test_attributes_sheet_covers_every_printed_attribute(catalog):
    printed = {f.attribute_printed for f in catalog.facts if f.source_type == "table"}
    assert len(printed) == 77
    mapped = {name for a in catalog.attributes for name in a["printed_names"].split(" | ")}
    assert printed <= mapped
    assert {a["tier"] for a in catalog.attributes} <= {"core", "detail"}
    assert catalog.stats["unmapped_attributes"] == 0


# ---------- normalizer ----------

def test_ranges_are_parsed_into_min_and_max(catalog):
    nano = product(catalog, "Jetson Orin Nano 8GB")
    assert (nano["power_min_w"], nano["power_max_w"]) == (7, 15)
    assert (nano["power_super_min_w"], nano["power_super_max_w"]) == (7, 25)
    assert product(catalog, "Jetson TX2")["power_min_w"] == 7.5
    assert (product(catalog, "EAC-2100")["power_input_min_v"], product(catalog, "EAC-2100")["power_input_max_v"]) == (9, 50)


def test_numbers_units_and_signs(catalog):
    assert product(catalog, "Jetson Orin NX 16GB")["gpu_cuda_cores"] == 1024
    assert product(catalog, "NRU-120S")["weight_g"] == 2700
    assert product(catalog, "Jetson AGX Thor T5000")["fp4_tflops"] == 2070
    assert product(catalog, "EAC-2100")["op_temp_min_c"] == -20
    assert product(catalog, "Jetson Nano")["fp32_tflops"] == 0.236
    assert product(catalog, "IGX Thor Developer Kit Mini")["max_ethernet_speed_gbe"] == 25
    assert product(catalog, "Jetson Nano")["tensor_cores"] == 0  # a printed zero is a value, not a blank


def test_dimensions_keep_raw_text_and_three_numbers(catalog):
    blox = product(catalog, "Blox - MX1010-1")
    assert blox["dimensions_mm"] == "115 × 41 × 227.2 mm"
    assert (blox["dimensions_a_mm"], blox["dimensions_b_mm"], blox["dimensions_c_mm"]) == (115, 41, 227.2)


# ---------- hard rules 4 and 6 ----------

def test_base_and_super_mode_are_separate_fields(catalog):
    nano = product(catalog, "Jetson Orin Nano 8GB")
    assert (nano["memory_bw_gbps"], nano["memory_bw_super_gbps"]) == (68, 102)
    assert (nano["ai_perf_tops"], nano["ai_perf_super_tops"]) == (40, 67)
    assert nano["fp32_tflops"] is None and nano["fp32_super_tflops"] == 2.1
    for fact in catalog.facts:
        if fact.source_type == "table":
            assert (fact.mode == "super") == ("Super mode" in fact.attribute_printed)


def test_three_temperature_concepts_stay_separate(catalog):
    t4000 = product(catalog, "Jetson T4000")
    assert (t4000["module_tj_max_c"], t4000["module_ttp_max_c"]) == (115, 75)
    assert t4000["op_temp_max_c"] is None and t4000["op_temp_min_c"] is None
    kit = product(catalog, "Jetson Orin Nano Super Developer Kit")
    assert (kit["op_temp_min_c"], kit["op_temp_max_c"]) == (0, 35)
    assert kit["module_tj_max_c"] is None and kit["module_ttp_max_c"] is None


def test_ai_performance_basis_is_stored(catalog):
    assert product(catalog, "Jetson AGX Orin 32GB")["ai_perf_basis"] == "INT8 TOPS (sparse, Base)"
    assert product(catalog, "NRU-120S")["ai_perf_basis"] == "INT8 TOPS (dense)"
    assert product(catalog, "Jetson AGX Orin 64GB")["ai_perf_basis"] is None


def test_a_missing_row_is_blank_never_no(catalog):
    assert product(catalog, "EAC-2100")["wifi_bluetooth"] is None
    assert product(catalog, "AIB-MN33-S1")["cooling"] is None
    assert product(catalog, "Blox - MX1010-1")["memory_gb"] is None
    assert product(catalog, "IGX Orin 700")["power_max_w"] is None
    for row in catalog.products:
        for column, value in row.items():
            assert value is not False and value != "No", f"{row['product_name']} {column} holds a 'No'"


def test_eac_2100_datasheet_never_mentions_wifi(catalog):
    for fact in facts_for(catalog, "EAC-2100"):
        text = f"{fact.attribute_printed} {fact.value_raw}".lower()
        assert not any(word in text for word in ("wifi", "wi-fi", "bluetooth", "wireless", "wlan"))


def test_eol_products(catalog):
    eol = {p["product_name"] for p in catalog.products if p["lifecycle_status"] == "EOL"}
    assert eol == {"Jetson TX2", "reComputer Industrial J2012", "NRU-120S"}
    assert {f["product_name"] for f in flags(catalog, "lifecycle_eol")} == eol


# ---------- summary facts ----------

def test_summary_text_is_stored_for_every_product(catalog):
    for row in catalog.products:
        facts = facts_for(catalog, row["product_name"], "summary_text")
        assert len(facts) == 1 and facts[0].source_type == "summary" and facts[0].page == 1
        assert row["summary_text"] == facts[0].value_raw


def test_summary_only_facts_are_captured(catalog):
    kit = facts_for(catalog, "Jetson Orin Nano Super Developer Kit", "price_usd_list")
    assert [(f.value_num, f.source_type, f.page) for f in kit] == [(249, "summary", 1)]
    part = facts_for(catalog, "IGX T5000", "part_number")
    assert [(f.value_raw, f.source_type) for f in part] == [("900-23834-0080-000", "summary")]
    until = facts_for(catalog, "IGX Orin 700", "lifecycle_until_year")
    assert [(f.value_num, f.source_type) for f in until] == [(2033, "summary")]
    assert product(catalog, "Jetson AGX Orin 64GB")["cpu_type"] == "12-core Cortex-A78AE"


def test_summary_pattern_statistics_are_reported(catalog):
    patterns = catalog.stats["summary_patterns"]
    assert patterns, "no summary pattern statistics"
    for name, counts in patterns.items():
        assert counts["matched"] == counts["used"] + counts["missed"], name
    assert catalog.stats["summary_clauses_total"] >= catalog.stats["summary_clauses_uncovered"] >= 0


# ---------- classification ----------

def test_product_type_and_manufacturer(catalog):
    partners = [p for p in catalog.products if p["product_type"] == "Edge System"]
    assert len(partners) == PARTNER_COUNT
    for row in partners:
        assert facts_for(catalog, row["product_name"], "product_type")[0].source_type == "derived"
        assert facts_for(catalog, row["product_name"], "manufacturer")[0].source_type == "table"
    nvidia = [p for p in catalog.products if p["manufacturer"] == "NVIDIA"]
    assert len(nvidia) == NVIDIA_COUNT
    for row in nvidia:
        fact = facts_for(catalog, row["product_name"], "manufacturer")[0]
        assert fact.source_type == "derived" and "Compute Platforms" in fact.derivation_rule
    assert product(catalog, "IGX Orin 700")["product_type"] == "Board Kit"
    assert product(catalog, "IGX T5000")["platform"] == "IGX"


# ---------- relationships ----------

def test_relationships(catalog):
    def links(name, relation):
        return [r for r in catalog.relationships if r["from_product_name"] == name and r["relation"] == relation]

    aetina = links("AIB-MN33-S1", "built_on")
    assert [(r["target_printed"], r["target_in_catalog"], r["source_type"]) for r in aetina] == [
        ("Jetson Orin NX 8GB", "no", "table")
    ]
    seeed = links("reComputer Industrial J2012", "built_on")
    assert [(r["target_product_id"], r["target_in_catalog"]) for r in seeed] == [("jetson-xavier-nx-16gb", "yes")]
    vecow = links("EAC-2100", "same_family_as")
    assert [(r["target_product_id"], r["source_type"]) for r in vecow] == [("jetson-xavier-nx-16gb", "derived")]
    assert vecow[0]["derivation_rule"]
    kit = links("IGX Thor Developer Kit Mini", "built_on")
    assert [(r["target_product_id"], r["source_type"]) for r in kit] == [("igx-t5000", "summary")]
    for relation in catalog.relationships:
        assert relation["source_file"].endswith(".pdf") and relation["page"] >= 1
        assert relation["target_in_catalog"] in {"yes", "family", "no", "unresolved"}


def test_a_pronoun_target_is_kept_unresolved_and_flagged(catalog):
    # IGX T5000: "... a separate SKU from Jetson T5000 (P/N ...) but form-factor and pin-compatible with it."
    rows = [r for r in catalog.relationships
            if r["from_product_name"] == "IGX T5000" and r["relation"] == "pin_compatible_with"]
    assert len(rows) == 1
    row = rows[0]
    assert row["target_in_catalog"] == "unresolved"
    assert row["target_product_id"] == "" and row["target_family"] == ""  # nothing is resolved by hand
    assert "Jetson T5000" in row["target_printed"] and row["target_printed"].endswith("pin-compatible with it")
    assert not any(r["target_printed"] == "it" for r in catalog.relationships)
    flagged = flags(catalog, "unresolved_reference")
    assert [(f["product_name"], f["audience"]) for f in flagged] == [("IGX T5000", "sales")]
    assert catalog.stats["summary_patterns"]["pin_compatible"]["missed"] == 1


# ---------- QA flags ----------

def test_flag_types_and_audiences(catalog):
    for flag in catalog.qa_flags:
        assert flag["flag_type"] in CUSTOMER_FLAGS | SALES_FLAGS, flag["flag_type"]
        expected = "customer" if flag["flag_type"] in CUSTOMER_FLAGS else "sales"
        assert flag["audience"] == expected
        assert flag["message"] and flag["source_file"].endswith(".pdf")


def test_summary_vs_table_conflicts(catalog):
    nano = {f["canonical_key"] for f in flags(catalog, "summary_vs_table_conflict", "Jetson Orin Nano 8GB")}
    assert {"power", "memory_bw"} <= nano
    nx = {f["canonical_key"] for f in flags(catalog, "summary_vs_table_conflict", "Jetson Orin NX 16GB")}
    assert "power" in nx
    # A summary figure that is labelled "Super mode" and matches the Super row is not a conflict.
    assert "ai_perf" not in nano and "ai_perf" not in nx


def test_vendor_claim_flag_sits_on_the_claim_and_fp4_not_on_tops(catalog):
    keys = {f["canonical_key"] for f in flags(catalog, "vendor_claim_check", "Jetson T4000")}
    assert keys == {"vendor_claim", "fp4"}
    for flag in flags(catalog, "vendor_claim_check"):
        assert "wrong" not in flag["message"].lower() and "misleading" not in flag["message"].lower()
        assert "table" in flag["message"].lower()


def test_variants_not_in_catalog(catalog):
    assert {f["product_name"] for f in flags(catalog, "variant_not_in_catalog")} == {"EAC-2100", "AIB-MN33-S1"}


def test_basis_flags(catalog):
    flagged = {f["product_name"] for f in flags(catalog, "non_comparable_basis")}
    assert {"Jetson AGX Orin 32GB", "NRU-120S", "IGX T5000", "IGX Thor Developer Kit Mini"} <= flagged


def test_a_basis_is_compared_by_its_parts_never_as_text():
    from rf_catalog.basis import basis_conflict, describe_basis, parse_basis

    table = parse_basis("INT8 TOPS (sparse, Base)")
    assert table == {"precision": "INT8", "sparsity": "sparse"}
    assert basis_conflict(table, parse_basis("INT8 TOPS (sparse)")) is None  # same basis, different words
    assert basis_conflict(table, parse_basis("INT8 TOPS (dense)")) == "sparsity"
    assert basis_conflict(table, parse_basis("INT8 TOPS")) is None  # one side does not state sparsity
    assert basis_conflict(table, parse_basis(None)) is None  # one side states nothing
    assert basis_conflict(table, parse_basis("FP4 TFLOPS (sparse)")) == "precision"
    assert describe_basis(parse_basis("INT8 TOPS")) == "INT8, sparsity not stated"
    assert describe_basis(parse_basis("")) == "basis not stated"


def test_every_product_without_a_lifecycle_row_is_flagged(catalog):
    without_row = {p["product_name"] for p in catalog.products if p["lifecycle_status"] is None}
    flagged = [f for f in flags(catalog, "missing_core_spec") if f["canonical_key"] == "lifecycle_status"]
    assert len(without_row) == 15
    assert sorted(f["product_name"] for f in flagged) == sorted(without_row)
    assert all("treated as available" in f["message"] and f["audience"] == "sales" for f in flagged)


def test_summary_values_carry_the_clause_they_came_from(catalog):
    aetina = facts_for(catalog, "AIB-MN33-S1", "summary_claim_w")
    assert [f.value_raw for f in aetina] == ["30W"]
    assert "PoE" in aetina[0].context  # a PoE budget, not the product's power draw
    igx = facts_for(catalog, "IGX Orin 700", "summary_claim_w")
    assert "without dGPU" in igx[0].context
    for fact in catalog.facts:
        if fact.source_type != "summary" or fact.canonical_key == "summary_text":
            assert fact.context == ""
            continue
        assert fact.context, f"{fact.product_name} {fact.canonical_key} has no context"
        summary = facts_for(catalog, fact.product_name, "summary_text")[0].value_raw
        assert fact.context in summary  # the context is copied from the summary, word for word
    assert not any(c.startswith(("summary_claim_", "summary_kw_")) for c in catalog.product_columns)


def test_readme_sheet_says_what_a_blank_cell_means(workbook_path):
    lines = " ".join(str(row[0]) for row in load_workbook(workbook_path)["README"].iter_rows(values_only=True))
    assert "A blank cell means the spec table has no row" in lines
    assert "does not state the value" not in lines


def test_core_tier_is_short(catalog):
    core = [a["canonical_key"] for a in catalog.attributes if a["tier"] == "core"]
    assert 15 <= len(core) <= 25, core
    assert {"cooling", "op_temp_min", "poe", "cellular", "power", "ai_perf", "wifi_bluetooth", "lifecycle_status"} <= set(core)


# ---------- determinism and exports ----------

def _all_cells(path) -> dict:
    workbook = load_workbook(path, read_only=True, data_only=True)
    cells = {name: [tuple(row) for row in workbook[name].iter_rows(values_only=True)] for name in workbook.sheetnames}
    workbook.close()
    return cells


def test_two_builds_give_the_same_cells_in_every_sheet(pdf_dir, tmp_path):
    from rf_catalog.pipeline import build_catalog
    from rf_catalog.write_excel import write_workbook

    first, second = tmp_path / "first.xlsx", tmp_path / "second.xlsx"
    write_workbook(build_catalog(pdf_dir), first)
    write_workbook(build_catalog(pdf_dir), second)
    cells_first, cells_second = _all_cells(first), _all_cells(second)
    assert list(cells_first) == list(cells_second)
    for sheet in cells_first:
        assert cells_first[sheet] == cells_second[sheet], f"sheet {sheet} differs between two builds"
    props_first, props_second = load_workbook(first).properties, load_workbook(second).properties
    assert props_first.created == props_second.created
    assert props_first.modified == props_second.modified
    # The zip entries carry a pinned date too, so the two files are the same byte for byte.
    assert first.read_bytes() == second.read_bytes()


def test_csv_exports(catalog, tmp_path):
    import csv

    from rf_catalog.write_excel import write_exports

    paths = write_exports(catalog, tmp_path / "catalog", tmp_path / "backup")
    with paths["products"].open(encoding="utf-8-sig", newline="") as handle:
        assert len(list(csv.DictReader(handle))) == 20
    with paths["facts"].open(encoding="utf-8-sig", newline="") as handle:
        assert len(list(csv.DictReader(handle))) == len(catalog.facts)
    with paths["products_customer"].open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 17 and not any(r["lifecycle_status"] == "EOL" for r in rows)
    assert "power_max_w__source" in rows[0]
