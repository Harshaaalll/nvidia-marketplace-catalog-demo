"""The agent's tools: the five demo queries, the two pocket queries, and the rules enforced in code."""
import json

import pytest

from agent.catalog_api import CatalogAPI, CatalogError

EOL_NAMES = ("Jetson TX2", "reComputer Industrial J2012", "NRU-120S")
QUERY_3 = [
    {"field": "cooling", "op": "eq", "value": "Fanless"},
    {"field": "op_temp_min_c", "op": "lte", "value": -20},
    {"field": "poe", "op": "eq", "value": "Yes"},
    {"field": "cellular", "op": "eq", "value": "5G"},
]


@pytest.fixture()
def customer(workbook_path, tmp_path) -> CatalogAPI:
    return CatalogAPI(workbook_path, mode="customer", log_dir=tmp_path / "logs")


@pytest.fixture()
def sales(workbook_path, tmp_path) -> CatalogAPI:
    return CatalogAPI(workbook_path, mode="sales", log_dir=tmp_path / "logs")


def names(entries) -> list[str]:
    return [entry["product"] for entry in entries]


def value_of(result: dict, field: str) -> dict:
    return next(v for v in result["values"] if v["field"] == field)


def log_lines(api: CatalogAPI) -> list[dict]:
    path = api.log_dir / "followups.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


# ---------- Q1: spec lookup with citation ----------

def test_q1_power_of_orin_nano_with_modes_and_page(customer):
    result = customer.get_product("Jetson Orin Nano 8GB",
                                  fields=["power_min_w", "power_max_w", "power_super_min_w", "power_super_max_w"])
    assert result["source_file"] == "NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf"
    got = {v["field"]: (v["value"], v["page"], v["source_type"]) for v in result["values"]}
    assert got == {"power_min_w": (7, 1, "table"), "power_max_w": (15, 1, "table"),
                   "power_super_min_w": (7, 1, "table"), "power_super_max_w": (25, 1, "table")}
    conflict = [n for n in result["notes"] if n["type"] == "summary_vs_table_conflict"]
    assert conflict and "7–25W" in conflict[0]["note"] and "Super mode" in conflict[0]["note"]


# ---------- Q2: compare two products ----------

def test_q2_compare_agx_orin_64gb_with_industrial(customer):
    result = customer.compare_products(["Jetson AGX Orin 64GB", "Jetson AGX Orin Industrial"])
    for field in ("memory_gb", "memory_type", "memory_bw_gbps", "cpu_cores", "gpu_cuda_cores", "tensor_cores",
                  "nvdla_engines", "form_factor", "gpu_architecture"):
        assert field in result["same"], field
    rows = {row["field"]: row["values"] for row in result["rows"]}
    expected = {"ai_perf_tops": (275, 248), "fp32_tflops": (5.3, 4.8), "power_max_w": (60, 75), "module_ttp_max_c": (80, 85)}
    for field, (first, second) in expected.items():
        assert field in result["different"], field
        assert rows[field]["Jetson AGX Orin 64GB"] == {"value": first, "page": 1, "source_type": "table"}
        assert rows[field]["Jetson AGX Orin Industrial"]["value"] == second
    # 64GB states INT8 sparse, Industrial states INT8 only. No stated part differs: rankable, with a caveat.
    comparability = result["comparability"]["ai_perf_tops"]
    assert comparability["comparable"] is True
    caveat = " ".join(comparability["caveats"])
    assert "Jetson AGX Orin 64GB: INT8, sparse (from the summary, p.1)" in caveat
    assert "Jetson AGX Orin Industrial: INT8, sparsity not stated (from the summary, p.1)" in caveat


# ---------- Q3: filter by requirements, customer mode then Sales mode ----------

def test_q3_customer_mode(customer):
    result = customer.search_products(QUERY_3, product_type="Edge System")
    assert names(result["matches"]) == ["EAC-2100"]
    assert result["matches"][0]["match_type"] == "match"
    assert result["matches"][0]["conditions"][0]["value"] == "Depends on power mode"
    assert names(result["partial_matches"]) == ["AIB-MN33-S1"]
    partial = result["partial_matches"][0]
    assert [(m["field"], m["status"]) for m in partial["not_in_spec_table"]] == [("cooling", "not_stated")]
    assert partial["recommend"] is False
    assert partial["conditions"][0]["value"] == "Depends on power mode"
    assert names(result["excluded"]) == ["Blox - MX1010-1"]
    assert "cellular is 4G/LTE" in result["excluded"][0]["reasons"][0]
    # Only the reComputer J2012 would otherwise match. NRU-120S fails on cellular, so it is not counted.
    assert result["end_of_life_not_shown"]["count"] == 1
    assert result["end_of_life_not_shown"]["say"] == "1 end-of-life product not shown."
    assert not any(name in json.dumps(result) for name in EOL_NAMES)
    assert "AIB-MN33-S1" in result["summaries"]  # the summary text travels with a partial match


def test_q3_sales_mode(sales):
    result = sales.search_products(QUERY_3, product_type="Edge System")
    assert names(result["matches"]) == ["EAC-2100", "reComputer Industrial J2012"]
    seeed = result["matches"][1]
    assert seeed["match_type"] == "conditional match"
    assert seeed["condition_note"] == "Fanless, requires airflow (datasheet)"
    assert seeed["lifecycle_status"] == "EOL (end of life)"
    assert seeed["conditions"][0]["value"] == "Requires airflow"
    excluded = {entry["product"]: entry for entry in result["excluded"]}
    assert excluded["NRU-120S"]["lifecycle_status"] == "EOL (end of life)"
    assert "end_of_life_not_shown" not in result


# ---------- Q4: recommend for a use case ----------

def test_q4_most_ai_compute_within_75_w(customer):
    result = customer.search_products([{"field": "power_max_w", "op": "lte", "value": 75}], sort_by="ai_perf_tops")
    ranking = result["ranking"]
    assert ranking["comparable"] is True
    assert ranking["order"][:3] == ["Jetson T4000", "Jetson AGX Orin 64GB", "Jetson AGX Orin Industrial"]
    caveat = " ".join(ranking["caveats"])
    assert "Jetson T4000: basis not stated" in caveat
    assert "Jetson AGX Orin 64GB: INT8, sparse (from the summary, p.1)" in caveat
    assert "Jetson AGX Orin 32GB: INT8, sparse (from the table, p.1)" in caveat
    top = result["matches"][0]
    assert top["product"] == "Jetson T4000"
    assert any(n["type"] == "vendor_claim_check" and "table lists 600 TOPS" in n["note"] for n in top["notes"])
    # IGX Orin 700 has the highest TOPS and no Power Envelope row: a partial match with the summary quoted.
    igx = result["partial_matches"][0]
    assert igx["product"] == "IGX Orin 700" and igx["recommend"] is False
    missing = igx["not_in_spec_table"][0]
    assert missing["status"] == "not_in_spec_table"
    assert any("125 W" in m["text"] for m in missing["summary_mentions"])
    assert "Jetson AGX Thor T5000" not in names(result["matches"])
    # A PoE budget in the summary ("30W total") is not quoted as the product's power.
    aetina = next(entry for entry in result["partial_matches"] if entry["product"] == "AIB-MN33-S1")
    assert aetina["not_in_spec_table"][0]["status"] == "not_stated"
    # Its table has no Power Envelope row, but it lists 78 W Max Power Consumption. That value travels with the gap.
    related = aetina["not_in_spec_table"][0]["related_table_value"]
    assert (related["field"], related["value"], related["source_type"]) == ("max_power_consumption_w", 78, "table")
    assert not any(name in json.dumps(result) for name in EOL_NAMES)


# ---------- Q5: one the catalog cannot answer ----------

def test_q5_price_is_not_stated_and_a_followup_writes_one_line(customer):
    result = customer.get_product("Jetson AGX Orin 64GB", fields=["price_usd_list"])
    assert result["values"] == []
    assert result["not_in_spec_table"][0]["status"] == "not_stated"
    reply = customer.request_followup(
        question="Price and lead time for 1,000 Jetson AGX Orin 64GB modules",
        requirements={"product": "Jetson AGX Orin 64GB", "quantity": 1000}, reason="pricing_availability")
    assert reply["logged"] and reply["suggested_owner"] == "Sales"
    assert reply["say"] == "I have logged this for Sales to follow up."
    assert "Nothing was sent" in reply["what_happened"]
    lines = log_lines(customer)
    assert len(lines) == 1
    assert lines[0]["reason"] == "pricing_availability" and lines[0]["mode"] == "customer"
    with pytest.raises(CatalogError):
        customer.request_followup("x", reason="made_up_reason")


# ---------- pocket queries ----------

def test_pocket_a_tx2_in_customer_mode(customer):
    result = customer.get_product("Jetson TX2")
    assert result["end_of_life"]["lifecycle_label"] == "End of life"
    assert value_of(result, "power_max_w")["value"] == 15  # the specs are still answered
    assert result["end_of_life"]["handoff_logged"]["logged"] is True
    assert result["end_of_life"]["handoff_logged"]["say"] == "I have logged this for Sales to follow up."
    lines = log_lines(customer)
    assert len(lines) == 1 and lines[0]["reason"] == "replacement_wanted" and lines[0]["suggested_owner"] == "Sales"
    text = json.dumps(result).lower()
    assert "replacement for" not in text and "successor" not in text
    assert "not an official migration path" in text


def test_pocket_b_wifi_not_stated_versus_summary_only(customer):
    vecow = customer.get_product("EAC-2100", fields=["wifi_bluetooth"])
    missing = vecow["not_in_spec_table"][0]
    assert missing["status"] == "not_stated" and missing["in_spec_table"] is False
    assert "summary_mentions" not in missing
    assert vecow["summary"]["source"] == "Vecow_EAC_2100_datasheet.pdf, p.1 (summary)"
    assert vecow["summary"]["text"].startswith("Vecow EAC-2100 fanless edge AI system")

    kit = customer.get_product("IGX Thor Developer Kit Mini", fields=["wifi_bluetooth"])
    missing = kit["not_in_spec_table"][0]
    assert missing["status"] == "not_in_spec_table" and missing["in_spec_table"] is False
    assert missing["summary_mentions"] == [{"text": "Wi-Fi 6E", "page": 1, "source_type": "summary"}]
    assert kit["summary"]["source"] == "NVIDIA_IGX_Thor_Developer_Kit_Mini_datasheet.pdf, p.1 (summary)"


@pytest.mark.parametrize("name, field, quoted", [
    ("IGX Thor Developer Kit Mini", "wifi_bluetooth", "Wi-Fi 6E"),
    ("IGX Thor Developer Kit Mini", "ethernet_ports", "5GbE RJ45"),
    ("IGX T5000", "max_ethernet_speed_gbe", "4x 25GbE"),
    ("Jetson AGX Thor T5000", "max_ethernet_speed_gbe", "25GbE"),
])
def test_a_blank_cell_that_the_summary_covers_is_not_reported_as_not_stated(customer, name, field, quoted):
    result = customer.get_product(name, fields=[field])
    assert result["values"] == []  # nothing is hand-mapped into Products
    missing = result["not_in_spec_table"][0]
    assert missing["in_spec_table"] is False and missing["status"] == "not_in_spec_table"
    assert {"text": quoted, "page": 1, "source_type": "summary"} in missing["summary_mentions"]
    assert result["summary"]["source"].endswith("p.1 (summary)") and quoted in result["summary"]["text"]


def test_summary_claims_are_never_used_to_filter_sort_or_compare(customer):
    for call in (
        lambda: customer.search_products([{"field": "summary_claim_w", "op": "lte", "value": 75}]),
        lambda: customer.search_products([], sort_by="summary_claim_tops"),
        lambda: customer.compare_products(["EAC-2100", "AIB-MN33-S1"], fields=["summary_claim_w"]),
        lambda: customer.get_product("AIB-MN33-S1", fields=["summary_kw_wifi"]),
    ):
        with pytest.raises(CatalogError, match="summary claim"):
            call()
    assert not any(column.startswith(("summary_claim_", "summary_kw_")) for column in customer.columns)


def test_igx_t5000_shows_only_its_own_part_number(sales):
    result = sales.get_product("IGX T5000")
    assert value_of(result, "part_number")["value"] == "900-23834-0080-000"
    assert value_of(result, "part_number")["source_type"] == "summary"
    # The summary also prints the Jetson T5000 part number. It is never returned as a value of this product.
    assert "900-13834-0080-001" not in [v["value"] for v in result["values"]]
    assert "part_number_mentioned" not in sales.columns


# ---------- comparability of AI performance ----------

def test_tops_against_tops_is_rankable_with_a_caveat(customer):
    ranking = customer.search_products(names=["Jetson T4000", "Jetson AGX Orin 64GB"], sort_by="ai_perf_tops")["ranking"]
    assert ranking["comparable"] is True and ranking["order"] == ["Jetson T4000", "Jetson AGX Orin 64GB"]
    caveat = " ".join(ranking["caveats"])
    assert "Jetson T4000: basis not stated" in caveat  # the basis is nowhere in the T4000 datasheet
    assert "Jetson AGX Orin 64GB: INT8, sparse (from the summary, p.1)" in caveat


def test_fp4_mixed_with_tops_is_never_ranked(customer):
    ranking = customer.search_products(names=["Jetson T4000", "Jetson AGX Orin 64GB"],
                                       sort_by=["ai_perf_tops", "fp4_tflops"])["ranking"]
    assert ranking["comparable"] is False and "order" not in ranking


def test_sparse_from_the_summary_against_dense_is_not_comparable(sales):
    ranking = sales.search_products(names=["Jetson AGX Orin 64GB", "NRU-120S"], sort_by="ai_perf_tops")["ranking"]
    assert ranking["comparable"] is False and "order" not in ranking
    assert "differ on sparsity" in ranking["reason"]
    assert "Jetson AGX Orin 64GB: INT8, sparse (from the summary, p.1)" in ranking["reason"]
    assert "NRU-120S: INT8, dense (from the table, p." in ranking["reason"]


def test_a_table_basis_beats_a_summary_basis(sales):
    # The AGX Orin 32GB states a basis in the table and in the summary. The table one is used.
    ranking = sales.search_products(names=["Jetson AGX Orin 32GB", "Jetson Xavier NX 16GB"], sort_by="ai_perf_tops")["ranking"]
    assert ranking["comparable"] is True
    caveat = " ".join(ranking["caveats"])
    assert "Jetson AGX Orin 32GB: INT8, sparse (from the table, p.1)" in caveat
    assert "Jetson Xavier NX 16GB: INT8, sparsity not stated (from the summary, p.1)" in caveat
    # The 32GB table and summary bases are worded differently ("sparse, Base" and "sparse"). Same parts: no conflict.
    same = sales.search_products(names=["Jetson AGX Orin 32GB", "Jetson AGX Orin 64GB"], sort_by="ai_perf_tops")["ranking"]
    assert same["comparable"] is True and "Every side states the same basis" in same["caveats"][0]
    # A summary basis is always labelled, with its file and page.
    by_product = {entry["product"]: entry for entry in same["basis"]}
    assert by_product["Jetson AGX Orin 32GB"]["stated_in"] == "the table"
    assert by_product["Jetson AGX Orin 64GB"] == {
        "product": "Jetson AGX Orin 64GB", "precision": "INT8", "sparsity": "sparse", "printed": "INT8 TOPS (sparse)",
        "stated_in": "the summary", "source_file": "NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf", "page": 1,
        "source_type": "summary"}


def test_a_flagged_headline_figure_is_not_ranked(customer):
    # The T4000 vendor_claim_check flag sits on fp4, so an FP4 ranking that includes it is not comparable.
    ranking = customer.search_products(names=["Jetson T4000", "Jetson AGX Thor T5000"], sort_by="fp4_tflops")["ranking"]
    assert ranking["comparable"] is False


def test_summary_basis_is_attached_only_to_the_row_it_quotes(catalog):
    by_name = {p["product_name"]: p for p in catalog.products}
    nano = by_name["Jetson Orin Nano 8GB"]  # the summary says "67 INT8 TOPS (Super mode)"
    assert nano["ai_perf_basis_summary"] is None and nano["ai_perf_super_basis_summary"] == "INT8 TOPS"
    assert by_name["Jetson AGX Orin 64GB"]["ai_perf_basis_summary"] == "INT8 TOPS (sparse)"
    assert by_name["Jetson AGX Orin 64GB"]["ai_perf_super_basis_summary"] is None
    tops = [p for p in catalog.products if p["ai_perf_tops"] is not None]
    in_table = [p["product_name"] for p in tops if p["ai_perf_basis"]]
    summary_only = [p["product_name"] for p in tops if not p["ai_perf_basis"] and p["ai_perf_basis_summary"]]
    nowhere = [p for p in tops if not p["ai_perf_basis"] and not p["ai_perf_basis_summary"]]
    assert (len(tops), len(in_table), len(summary_only), len(nowhere)) == (15, 2, 4, 9)


# ---------- modes, temperatures, Super mode, unknowns ----------

def test_customer_mode_never_lists_an_eol_product_in_any_search(customer):
    searches = [
        customer.search_products([]),
        customer.search_products([{"field": "poe_standard", "op": "eq", "value": "802.3at"}]),
        customer.search_products([{"field": "lifecycle_status", "op": "eq", "value": "EOL"}]),
        customer.search_products([{"field": "power_max_w", "op": "lte", "value": 15}], sort_by="power_max_w", limit=20),
    ]
    for result in searches:
        assert not any(name in json.dumps(result) for name in EOL_NAMES)
    with pytest.raises(CatalogError) as error:
        customer.get_product("Jetson TX3")
    assert not any(name in str(error.value) for name in EOL_NAMES)  # no EOL name in a "did you mean" either


def test_eol_count_covers_only_the_rows_that_would_have_been_shown(customer, sales):
    # Decision 24. All three EOL products match this filter. Only the ones inside `limit` are counted.
    only_eol = [{"field": "lifecycle_status", "op": "eq", "value": "EOL"}]
    for limit, expected in ((1, 1), (2, 2), (5, 3)):
        result = customer.search_products(only_eol, limit=limit)
        assert result["end_of_life_not_shown"]["count"] == expected, limit
        assert result["matches"] == [] and result["matches_total"] == 0
    # Query 4: three EOL products fit a 75 W budget. Only one would have been in the rows shown: Sales mode
    # shows NRU-120S as its third partial match. So the customer line says 1, not 3.
    budget = [{"field": "power_max_w", "op": "lte", "value": 75}]
    shown_in_sales = sales.search_products(budget, sort_by="ai_perf_tops", limit=4)
    would_show = [e["product"] for e in shown_in_sales["matches"] + shown_in_sales["partial_matches"]
                  if "EOL" in (e.get("lifecycle_status") or "")]
    assert would_show == ["NRU-120S"]
    result = customer.search_products(budget, sort_by="ai_perf_tops", limit=4)
    assert result["end_of_life_not_shown"]["count"] == 1
    # An EOL product that fails the request is never counted.
    failing = customer.search_products([{"field": "cellular", "op": "eq", "value": "5G"},
                                        {"field": "cooling", "op": "eq", "value": "Fan/Fanless"}], limit=20)
    assert failing["end_of_life_not_shown"]["count"] == 0


def test_ranking_block_covers_only_the_matches_shown(customer):
    result = customer.search_products([{"field": "power_max_w", "op": "lte", "value": 75}],
                                      sort_by="ai_perf_tops", limit=2)
    ranking = result["ranking"]
    shown = names(result["matches"])
    assert shown == ["Jetson T4000", "Jetson AGX Orin 64GB"] == ranking["order"]
    assert [entry["product"] for entry in ranking["basis"]] and {e["product"] for e in ranking["basis"]} == set(shown)
    caveats = " ".join(ranking["caveats"])
    assert "Jetson T4000" in caveats and "Jetson AGX Orin 64GB" in caveats
    for other in ("Jetson AGX Orin 32GB", "Jetson AGX Orin Industrial", "Jetson Xavier NX 16GB", "Jetson Nano"):
        assert other not in json.dumps(ranking), other
    assert ranking["covers"] == "the 2 matches shown, out of 10" and result["matches_total"] == 10


def test_a_ranking_that_is_not_comparable_puts_rows_in_name_order(sales):
    result = sales.search_products(names=["NRU-120S", "Jetson AGX Orin 64GB", "Jetson AGX Orin 32GB"], sort_by="ai_perf_tops")
    assert result["ranking"]["comparable"] is False and "order" not in result["ranking"]
    assert names(result["matches"]) == sorted(names(result["matches"]))
    # NRU-120S (dense) outside the rows shown does not block a ranking of the rows shown.
    top = sales.search_products([{"field": "ai_perf_tops", "op": "stated"}], sort_by="ai_perf_tops", limit=3)
    assert "NRU-120S" not in names(top["matches"]) and top["ranking"]["comparable"] is True


def test_replacement_handoff_is_logged_once_per_product_per_run(customer):
    first = customer.get_product("Jetson TX2")
    again = customer.get_product("Jetson TX2", fields=["power_max_w"])
    compared = customer.compare_products(["Jetson TX2", "Jetson Nano"])
    assert first["end_of_life"]["handoff_logged"]["logged"] is True
    assert again["end_of_life"]["handoff_logged"]["new_log_line"] is False
    assert again["end_of_life"]["handoff_logged"]["say"] == "This was already logged for Sales earlier in this session."
    assert compared["products"][0]["end_of_life"]["handoff_logged"]["new_log_line"] is False
    assert [line["requirements"]["product"] for line in log_lines(customer)] == ["Jetson TX2"]
    customer.get_product("NRU-120S")  # another product gets its own line
    assert [line["requirements"]["product"] for line in log_lines(customer)] == ["Jetson TX2", "NRU-120S"]


def test_customer_mode_names_no_eol_product_when_it_was_not_asked_for(customer):
    current = [row["product_name"] for row in customer.products if not customer._is_eol(row)]
    for name in current:
        assert not any(eol in json.dumps(customer.get_product(name)) for eol in EOL_NAMES), name
    compared = customer.compare_products(["Jetson AGX Orin 32GB", "Jetson AGX Orin 64GB"])
    assert not any(eol in json.dumps(compared) for eol in EOL_NAMES)
    assert not log_lines(customer)  # no hand-off is logged for a current product


def test_sales_mode_lists_eol_products_with_a_label(sales):
    result = sales.search_products([{"field": "lifecycle_status", "op": "eq", "value": "EOL"}])
    assert sorted(names(result["matches"])) == sorted(EOL_NAMES)
    assert all(entry["lifecycle_status"] == "EOL (end of life)" for entry in result["matches"])
    assert not log_lines(sales)  # Sales mode logs no hand-off for looking at an EOL product
    assert "handoff_logged" not in sales.get_product("Jetson TX2")["end_of_life"]


def test_customer_sees_only_customer_notes(customer, sales):
    customer_types = {n["type"] for n in customer.get_product("EAC-2100").get("notes", [])}
    assert customer_types <= {"summary_vs_table_conflict", "non_comparable_basis", "vendor_claim_check"}
    assert "variant_not_in_catalog" in {n["type"] for n in sales.get_product("EAC-2100")["notes"]}


def test_ambient_temperature_never_uses_module_temperatures(customer):
    result = customer.search_products([{"field": "op_temp_min_c", "op": "lte", "value": -20}], limit=20)
    assert all(entry["product_type"] != "System-on-Module" for entry in result["matches"])
    partial_fields = {m["field"] for entry in result["partial_matches"] for m in entry["not_in_spec_table"]}
    assert partial_fields == {"op_temp_min_c"}


def test_power_budget_uses_base_mode_and_flags_super_mode(customer):
    result = customer.search_products([{"field": "power_max_w", "op": "lte", "value": 20}],
                                      product_type="System-on-Module", limit=20)
    nano = next(entry for entry in result["matches"] if entry["product"] == "Jetson Orin Nano 8GB")
    check = nano["checks"][0]
    assert (check["value"], check["result"]) == (15, "pass")
    assert check["super_mode"]["value"] == 25 and check["super_mode"]["meets_requirement"] is False
    assert "Super mode does not" in check["super_mode"]["flag"]


def test_partial_matches_are_capped_and_never_fail_a_stated_field(customer):
    result = customer.search_products([{"field": "cooling", "op": "eq", "value": "Fanless"}])
    assert len(result["partial_matches"]) <= 3
    assert result["partial_matches_more"] >= 0
    for entry in result["partial_matches"]:
        assert all(check["result"] != "fail" for check in entry["checks"])


def test_unknown_field_and_unknown_product_are_clear_errors(customer):
    with pytest.raises(CatalogError, match="Unknown field"):
        customer.search_products([{"field": "wifi", "op": "eq", "value": "Yes"}])
    with pytest.raises(CatalogError, match="Did you mean"):
        customer.get_product("Jetson Orin Nano 4GB")


def test_mode_must_be_valid(workbook_path):
    with pytest.raises(CatalogError):
        CatalogAPI(workbook_path, mode="admin")


def test_list_attributes_names_the_fields(customer):
    listing = customer.list_attributes()
    fields = {entry["field"] for entry in listing["fields"]}
    assert {"cooling", "op_temp_min_c", "poe", "cellular", "power_max_w", "ai_perf_tops", "wifi_bluetooth"} <= fields
    assert listing["mode"] == "customer"


def test_mcp_server_exposes_the_five_tools():
    import asyncio

    from agent import mcp_server

    tools = asyncio.run(mcp_server.mcp.list_tools())
    assert sorted(tool.name for tool in tools) == [
        "compare_products", "get_product", "list_attributes", "request_followup", "search_products"]
    # Both servers expose the same tool names, so every description starts with the mode it runs in.
    assert mcp_server.MODE in ("customer", "sales")
    for tool in tools:
        assert tool.description.startswith(f"Mode: {mcp_server.MODE}."), tool.name
    assert mcp_server.mcp.instructions.startswith(f"Mode: {mcp_server.MODE}.")


@pytest.mark.parametrize("mode", ["customer", "sales"])
def test_mode_is_read_from_rf_mode_at_start(mode, workbook_path, tmp_path):
    import os
    import subprocess
    import sys
    from pathlib import Path

    repo = Path(__file__).resolve().parents[1]
    code = ("import asyncio; from agent import mcp_server as s; tools = asyncio.run(s.mcp.list_tools()); "
            "print(s.mcp.instructions.split('.')[0]); print(sorted({t.description.splitlines()[0].split('.')[0] for t in tools}))")
    env = dict(os.environ, RF_MODE=mode, RF_CATALOG_DIR=str(workbook_path.parent), RF_LOG_DIR=str(tmp_path), PYTHONPATH=str(repo))
    # Run from a folder outside the repo, with only the repo root on PYTHONPATH, as Claude Desktop does.
    done = subprocess.run([sys.executable, "-c", code], env=env, cwd=tmp_path, capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr
    assert done.stdout.split("\n")[:2] == [f"Mode: {mode}", f"['Mode: {mode}']"]


def test_a_wrong_rf_mode_stops_the_server_at_start(tmp_path):
    import os
    import subprocess
    import sys
    from pathlib import Path

    repo = Path(__file__).resolve().parents[1]
    env = dict(os.environ, RF_MODE="admin", PYTHONPATH=str(repo))
    done = subprocess.run([sys.executable, "-m", "agent.mcp_server"], env=env, cwd=tmp_path, capture_output=True,
                          text=True, timeout=120, stdin=subprocess.DEVNULL)
    assert done.returncode == 2 and "RF_MODE must be one of" in done.stderr and done.stdout == ""


# ---------- fixes from the independent code review ----------

def test_excluded_row_carries_the_source_of_the_value_that_failed(customer):
    """Hard rule 2: a reason is never a value without a file, a page and a source type."""
    blox = customer.search_products(QUERY_3)["excluded"][0]
    assert blox["product"] == "Blox - MX1010-1" and blox["source_file"].endswith(".pdf")
    failed = blox["failed_checks"]
    assert [check["field"] for check in failed] == ["cellular"]
    assert failed[0]["value"] == "4G/LTE" and failed[0]["page"] >= 1 and failed[0]["source_type"] == "table"


def test_excluded_row_keeps_the_super_mode_value(customer):
    result = customer.search_products([{"field": "ai_perf_tops", "op": "gte", "value": 60}], limit=20)
    nano = next(entry for entry in result["excluded"] if entry["product"] == "Jetson Orin Nano 8GB")
    super_mode = nano["failed_checks"][0]["super_mode"]
    assert nano["failed_checks"][0]["value"] == 40
    assert super_mode["value"] == 67 and super_mode["meets_requirement"] is True and super_mode["page"] >= 1


def test_a_derived_value_always_travels_with_its_rule(customer):
    """Hard rule 2: customer mode does not see the derived_value flag, so the rule sits on the value."""
    result = customer.get_product("EAC-2100")
    derived = [value for value in result["values"] if value["source_type"] == "derived"]
    assert derived and all(value["rule"] for value in derived)
    assert result["identity_sources"]["product_type"]["source_type"] == "derived"
    assert result["identity_sources"]["product_type"]["rule"]
    entry = customer.search_products(QUERY_3)["matches"][0]
    assert all(source["page"] >= 1 and source["source_type"] for source in entry["identity_sources"].values())


def test_a_blank_side_is_not_a_difference(customer):
    result = customer.compare_products(["Jetson AGX Orin 64GB", "Jetson Orin NX 16GB"],
                                       ["wifi_bluetooth", "poe", "cellular", "power_max_w"])
    assert result["different"] == ["power_max_w"] and result["same"] == []
    assert result["not_compared"]["fields"] == ["wifi_bluetooth", "poe", "cellular"]
    assert "never means 'No'" in result["not_compared"]["why"]


def test_compare_on_temperature_brings_the_printed_condition(customer):
    result = customer.compare_products(["EAC-2100", "AIB-MN33-S1"], ["op_temp_min_c", "op_temp_max_c"])
    condition = next(row for row in result["rows"] if row["field"] == "op_temp_condition")
    assert all(side["value"] and side["page"] >= 1 for side in condition["values"].values())


def test_sort_on_temperature_brings_the_printed_condition(customer):
    result = customer.search_products([], product_type="Edge System", sort_by="op_temp_min_c", sort_order="asc")
    assert any("conditions" in entry for entry in result["matches"])


def test_sort_order_asc_shows_the_lowest_first(customer):
    stated = [{"field": "power_max_w", "op": "stated"}]
    high = customer.search_products(stated, product_type="System-on-Module", sort_by="power_max_w", limit=3)
    low = customer.search_products(stated, product_type="System-on-Module", sort_by="power_max_w", limit=3,
                                   sort_order="asc")
    watts = lambda result: [entry["checks"][0]["value"] for entry in result["matches"]]
    assert watts(high) == sorted(watts(high), reverse=True) and high["ranking"]["sort_order"] == "highest first"
    assert watts(low) == sorted(watts(low)) and low["ranking"]["sort_order"] == "lowest first"
    assert max(watts(low)) <= min(watts(high))
    assert low["ranking"]["order"] == names(low["matches"])
    with pytest.raises(CatalogError, match="sort_order"):
        customer.search_products(stated, sort_by="power_max_w", sort_order="up")


@pytest.mark.parametrize("requirement, message", [
    ({"field": "cellular", "op": "eq", "value": True}, "not a yes/no field"),
    ({"field": "cellular", "op": "in", "value": "5G,4G/LTE"}, "needs a list"),
    ({"field": "cellular", "op": "eq"}, "needs a value"),
    ({"field": "cellular", "op": "eq", "value": ["5G"]}, "needs one value"),
])
def test_a_loosely_typed_filter_is_an_error_not_an_empty_result(customer, requirement, message):
    with pytest.raises(CatalogError, match=message):
        customer.search_products([requirement])


def test_text_true_and_yes_mean_the_printed_yes(customer):
    by_text = customer.search_products([{"field": "poe", "op": "eq", "value": "true"}], limit=20)
    by_bool = customer.search_products([{"field": "poe", "op": "eq", "value": True}], limit=20)
    printed = customer.search_products([{"field": "poe", "op": "eq", "value": "Yes"}], limit=20)
    assert names(by_text["matches"]) == names(by_bool["matches"]) == names(printed["matches"]) != []


def test_contains_ignores_spaces(customer):
    result = customer.search_products([{"field": "certifications", "op": "contains", "value": "EN 50155"}], limit=20)
    assert "EAC-2100" in names(result["matches"])


def test_unknown_product_type_is_an_error_not_an_empty_result(customer):
    with pytest.raises(CatalogError, match="Unknown product_type 'SOM'.*System-on-Module"):
        customer.search_products([], product_type="SOM")
    assert customer.search_products([], product_type="system-on-module")["matches_total"] > 0


def test_sort_needs_one_number_field(customer):
    with pytest.raises(CatalogError, match="needs a number field"):
        customer.search_products([{"field": "cellular", "op": "stated"}], sort_by="cellular")
    two = customer.search_products([], sort_by=["power_min_w", "power_max_w"], limit=3)["ranking"]
    assert two["comparable"] is False and "order" not in two and "Several sort fields" in two["reason"]


def test_limit_is_never_below_one(customer):
    result = customer.search_products([{"field": "cellular", "op": "eq", "value": "5G"}], limit=-1)
    assert len(result["matches"]) == 1 and result["matches_total"] == 2


def test_fp4_ranking_reason_does_not_claim_a_different_unit(customer):
    ranking = customer.search_products([{"field": "fp4_tflops", "op": "stated"}], sort_by="fp4_tflops")["ranking"]
    assert ranking["comparable"] is False and "order" not in ranking
    assert "by rule it is not ranked" in ranking["reason"] and "on a different unit" not in ranking["reason"]


# ---------- a partial name and end-of-life products (decision 22) ----------

def test_a_name_that_identifies_one_product_resolves_to_an_eol_product(customer):
    result = customer.get_product("TX2")
    assert result["product"] == "Jetson TX2"
    assert result["end_of_life"]["lifecycle_label"] == "End of life"
    assert result["end_of_life"]["handoff_logged"]["reason"] == "replacement_wanted"
    assert len(log_lines(customer)) == 1


@pytest.mark.parametrize("partial", ["Industrial", "Jetson T", "Jetson"])
def test_an_ambiguous_partial_name_lists_no_eol_name(customer, partial):
    # Each of these is part of more than one product name, and at least one of those products is end of life.
    containing = [row["product_name"] for row in customer.products if partial.casefold() in row["product_name"].casefold()]
    assert len(containing) > 1 and any(name in EOL_NAMES for name in containing)
    with pytest.raises(CatalogError) as error:
        customer.get_product(partial)
    assert "Did you mean" in str(error.value)
    assert not any(name in str(error.value) for name in EOL_NAMES)
    assert not log_lines(customer)  # nothing was resolved, so no hand-off is logged


# ---------- wording fixes from the Claude Desktop transcripts (12 December 2026) ----------

def test_followup_tool_says_it_only_writes_a_local_file():
    """Claude Desktop blocked the tool when its description read like contacting a person."""
    import asyncio

    from agent import mcp_server

    tools = {tool.name: tool for tool in asyncio.run(mcp_server.mcp.list_tools())}
    description = tools["request_followup"].description
    assert "Add one line to a local log file (logs/followups.jsonl) on this machine" in description
    assert "Nothing is sent anywhere" in description and "no network call" in description
    for wording in ("hand-off", "for a person", "passed", "notify", "contact details"):
        assert wording not in description, wording


def test_no_tool_result_says_passed_to_sales(customer):
    replies = [customer.request_followup("Price for 10 units", reason="pricing_availability"),
               customer.request_followup("Is a 4 GB version planned?", reason="not_in_datasheet"),
               customer.get_product("Jetson TX2"), customer.get_product("Jetson TX2")]
    for reply in replies:
        assert "passed" not in json.dumps(reply).lower()
    assert replies[1]["say"] == "I have logged this for an applications engineer to follow up."


def test_system_prompt_has_the_voice_and_length_rules():
    from pathlib import Path

    prompt = (Path(__file__).resolve().parents[1] / "agent" / "system_prompt.md").read_text(encoding="utf-8")
    for line in ("Never criticise the user's question or requirement.",
                 "Never give design or engineering advice that is not in a tool result.",
                 "Never use the user's name.",
                 "Check before you choose",
                 "I could not log this request.",
                 "I have logged this for Sales to follow up.",
                 "6 lines at most", "about 200 words", "3 lines", "at most 2 questions"):
        assert line in prompt, line
    assert "passed this to" not in prompt
