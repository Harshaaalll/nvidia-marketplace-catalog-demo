"""Pure functions over the catalog workbook: search, get, compare, attributes, follow-up log.

No MCP import here, so the same code serves the MCP server and the tests.
The rules that must never depend on a prompt live in this file:
- customer mode never offers an end-of-life (EOL) product;
- a missing value never passes or fails a filter;
- base mode and Super mode, and the three temperature types, are never mixed;
- AI performance is ranked only when the figures are comparable.
"""
from __future__ import annotations

import datetime
import difflib
import json
import re
from pathlib import Path

from itertools import combinations

from openpyxl import load_workbook

from rf_catalog.basis import basis_conflict, describe_basis, parse_basis
from rf_catalog.summary_facts import context_clauses

WORKBOOK_NAME = "nvidia_marketplace_catalog.xlsx"
MODES = ("customer", "sales")
OPS = ("eq", "ne", "lt", "lte", "gt", "gte", "contains", "in", "stated")
CUSTOMER_FLAG_TYPES = {"summary_vs_table_conflict", "non_comparable_basis", "vendor_claim_check"}
SALES_SEARCH_FLAG_TYPES = CUSTOMER_FLAG_TYPES | {"lifecycle_eol", "variant_not_in_catalog"}
FOLLOWUP_OWNERS = {
    "pricing_availability": "Sales", "replacement_wanted": "Sales", "eol_request": "Sales",
    "not_in_datasheet": "AE", "out_of_scope": "AE",
}
SOURCE_CELL = re.compile(r"^(?P<file>.+\.pdf), p\.(?P<page>\d+) \((?P<type>table|summary|derived)\)$")
MAX_PARTIALS = 3
# Facts keys that are only what one summary clause says. They are never used to filter, sort or compare.
SUMMARY_ONLY_PREFIXES = ("summary_claim_", "summary_kw_")
# When a field has no table row, a different table row may still bear on the question. It is shown next to
# the gap, labelled as a different attribute. It never passes or fails the filter.
RELATED_TABLE_FIELDS = {
    "power_max_w": ("max_power_consumption_w", "A different attribute: the whole system's Max Power Consumption, "
                                               "not a module Power Envelope. Shown for context, not tested."),
    "max_power_consumption_w": ("power_max_w", "A different attribute: the module Power Envelope (base mode), not "
                                               "the whole system's Max Power Consumption. Shown for context, not tested."),
}
# A summary clause with one of these words is about another field, so it is not quoted for this field.
SUMMARY_NOT_ABOUT = {
    "power": r"PoE|PSE", "power_super": r"PoE|PSE", "max_power_consumption": r"PoE|PSE",
    "memory": r"NVMe|SSD|eMMC|storage",
}

# A base-mode column and its Super-mode twin. The base value decides a filter; the Super value is shown next to it.
SUPER_TWIN = {
    "power_min_w": "power_super_min_w", "power_max_w": "power_super_max_w", "ai_perf_tops": "ai_perf_super_tops",
    "memory_bw_gbps": "memory_bw_super_gbps", "fp32_tflops": "fp32_super_tflops",
}
AMBIENT_FIELDS = {"op_temp_min_c", "op_temp_max_c"}
# Where the basis of a performance column is stored: (table column, summary column, precision the unit implies).
BASIS_COLUMNS = {"ai_perf_tops": ("ai_perf_basis", "ai_perf_basis_summary", None),
                 "ai_perf_super_tops": (None, "ai_perf_super_basis_summary", None),
                 "fp4_tflops": (None, "fp4_basis_summary", "FP4")}
# A match becomes a "conditional match" when a printed condition qualifies a requirement that passed.
CONDITIONAL_RULES = [
    {"field": "cooling", "value": re.compile(r"fanless", re.I), "condition": re.compile(r"airflow", re.I),
     "note": "Fanless, requires airflow (datasheet)"},
]
# Words that show a summary paragraph talks about a field. Used only when the spec table has no row for it.
SUMMARY_TERMS = {
    "wifi_bluetooth": [r"wi-?fi", r"bluetooth", r"wireless", r"wlan"],
    "cooling": [r"fanless", r"cooling", r"\bfan\b", r"airflow"],
    "cellular": [r"\b[45]G\b", r"\bLTE\b", r"cellular"],
    "poe": [r"\bPoE"], "poe_ports": [r"\bPoE"], "poe_standard": [r"802\.3"],
    "power": [r"\d\s?W\b"], "power_super": [r"\d\s?W\b"], "max_power_consumption": [r"\d\s?W\b"],
    "power_input": [r"\d\s?V(DC)?\b"],
    "memory": [r"\d\s?GB\b(?!/)"], "memory_bw": [r"GB/s"], "memory_type": [r"LPDDR"],
    "ai_perf": [r"TOPS"], "ai_perf_super": [r"TOPS"], "fp4": [r"FP4"], "ai_perf_basis": [r"INT8|sparse|dense"],
    "lifecycle_status": [r"lifecycle", r"\bEOL\b", r"end.of.life"],
    "op_temp_min": [r"°\s?C", r"\d\s?C\b", r"\btemp"], "op_temp_max": [r"°\s?C", r"\d\s?C\b", r"\btemp"],
    "ip_rating": [r"\bIP\d\d"], "form_factor": [r"-pin\b", r"form.factor"], "can_bus": [r"\bCAN\b"],
    "gmsl_camera_inputs": [r"GMSL"], "mipi_camera_inputs": [r"MIPI"], "ethernet_ports": [r"GbE|RJ45|LAN"],
    "max_ethernet_speed": [r"GbE|Gb/s"], "price_usd_list": [r"\$\s?\d"], "certifications": [r"\bCE\b|FCC|EN ?\d{4,5}"],
    "storage": [r"NVMe|eMMC|SSD"], "sdk_support": [r"JetPack"],
}


class CatalogError(ValueError):
    """A request the catalog cannot serve as asked. The message is safe to show to the model."""


def _number(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return value
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return None


def _same_text(left, right) -> bool:
    return str(left).strip().casefold() == str(right).strip().casefold()


def _test(value, op: str, target) -> bool:
    if op == "stated":
        return True
    if op in ("lt", "lte", "gt", "gte"):
        left, right = _number(value), _number(target)
        if left is None or right is None:
            raise CatalogError(f"The operator '{op}' needs numbers, got {value!r} and {target!r}.")
        return {"lt": left < right, "lte": left <= right, "gt": left > right, "gte": left >= right}[op]
    if op == "contains":
        return str(target).strip().casefold() in str(value).casefold()
    if op == "in":
        options = target if isinstance(target, (list, tuple)) else [target]
        return any(_test(value, "eq", option) for option in options)
    if isinstance(target, bool):  # the catalog prints booleans as "Yes"
        target = "Yes" if target else "No"
    left, right = _number(value), _number(target)
    equal = left == right if left is not None and right is not None else _same_text(value, target)
    return equal if op == "eq" else not equal


class CatalogAPI:
    def __init__(self, catalog_dir: Path, mode: str = "customer", log_dir: Path | None = None):
        if mode not in MODES:
            raise CatalogError(f"RF_MODE must be one of {MODES}, got {mode!r}.")
        self.mode = mode
        self.log_dir = Path(log_dir) if log_dir else None
        path = Path(catalog_dir)
        path = path if path.suffix == ".xlsx" else path / WORKBOOK_NAME
        workbook = load_workbook(path, read_only=True, data_only=True)
        sheets = {}
        for name in ("Products", "Sources", "Attributes", "Relationships", "QA_Flags"):
            rows = list(workbook[name].iter_rows(values_only=True))
            sheets[name] = [dict(zip(rows[0], row)) for row in rows[1:]]
        workbook.close()
        self.products, self.sources = sheets["Products"], sheets["Sources"]
        self.columns = list(self.products[0])
        self.attributes = {row["canonical_key"]: row for row in sheets["Attributes"]}
        self.links, self.flags = sheets["Relationships"], sheets["QA_Flags"]
        keys = sorted(self.attributes, key=len, reverse=True)
        self.column_key = {
            column: next(key for key in keys if column == key or column.startswith(key + "_"))
            for column in self.columns
        }
        self.index = {row["product_name"].casefold(): i for i, row in enumerate(self.products)}
        self.index.update({row["product_id"].casefold(): i for i, row in enumerate(self.products)})

    # ------------------------------------------------------------------ small helpers

    def _is_eol(self, row: dict) -> bool:
        return str(row.get("lifecycle_status") or "").strip().upper() == "EOL"

    def _source(self, index: int, column: str) -> dict:
        match = SOURCE_CELL.match(self.sources[index][column] or "")
        return {"page": int(match["page"]), "source_type": match["type"]} if match else {}

    def _file(self, index: int) -> str:
        return SOURCE_CELL.match(self.sources[index]["product_name"])["file"]

    def _value(self, index: int, column: str) -> dict:
        return {"field": column, "value": self.products[index][column], **self._source(index, column)}

    def _check_field(self, column: str) -> None:
        if str(column).startswith(SUMMARY_ONLY_PREFIXES):
            raise CatalogError(
                f"'{column}' is a summary claim. It is kept in Facts with the clause it came from, and it is never "
                "used to filter, sort or compare. Read the product's summary text instead.")
        if column not in self.column_key:
            close = difflib.get_close_matches(column, self.columns, n=3, cutoff=0.5)
            raise CatalogError(f"Unknown field '{column}'. Did you mean: {close}? Call list_attributes for all fields.")

    def _find(self, name: str) -> int:
        wanted = str(name).strip().casefold()
        if wanted in self.index:
            return self.index[wanted]
        containing = [i for i, row in enumerate(self.products) if wanted and wanted in row["product_name"].casefold()]
        if len(containing) == 1:
            return containing[0]
        names = [row["product_name"] for row in self.products
                 if self.mode == "sales" or not self._is_eol(row)]
        close = difflib.get_close_matches(str(name), names, n=3, cutoff=0.4)
        raise CatalogError(f"No product named '{name}' in the catalog. Did you mean: {close}?")

    def _summary(self, index: int) -> dict:
        return {"text": self.products[index]["summary_text"],
                "source": f"{self._file(index)}, p.1 (summary)"}

    def _summary_mentions(self, index: int, column: str) -> list[str]:
        key = self.column_key[column]
        terms = SUMMARY_TERMS.get(key)
        if terms is None:
            printed = self.attributes[key].get("printed_names") or key.replace("_", " ")
            terms = [re.escape(printed.split(" (")[0])]
        pattern = re.compile("|".join(terms), re.I)
        not_about = re.compile(SUMMARY_NOT_ABOUT[key], re.I) if key in SUMMARY_NOT_ABOUT else None
        text = self.products[index]["summary_text"] or ""
        # The same clauses as the Facts `context` column: brackets stay whole ("(802.3af, 30W total)").
        clauses = [text[start:end].strip() for start, end in context_clauses(text)]
        return [clause for clause in clauses
                if pattern.search(clause) and not (not_about and not_about.search(clause))]

    def _missing(self, index: int, column: str) -> dict:
        """'Not stated' means: not in the spec table AND not mentioned in the summary."""
        mentions = self._summary_mentions(index, column)
        entry = {"field": column, "value": None, "in_spec_table": False}
        related, note = RELATED_TABLE_FIELDS.get(column, (None, None))
        if related and self.products[index].get(related) is not None:
            entry["related_table_value"] = {**self._value(index, related), "note": note}
        if mentions:
            entry["status"] = "not_in_spec_table"
            entry["detail"] = ("Not in the spec table. These summary clauses were matched by keyword. Read them, "
                               "then quote them as the vendor's summary line, not as a table value.")
            entry["summary_mentions"] = [{"text": clause, "page": 1, "source_type": "summary"} for clause in mentions]
        else:
            entry["status"] = "not_stated"
            entry["detail"] = "Not in the spec table. Not mentioned in the summary. Never read this as 'No'."
        return entry

    def _notes(self, index: int, keys: set[str] | None, allowed: set[str] | None = None) -> list[dict]:
        """QA notes this mode may see. `keys` limits them to the fields in play."""
        product_id = self.products[index]["product_id"]
        other_eol = [row["product_name"] for row in self.products
                     if self._is_eol(row) and row["product_id"] != product_id]
        notes = []
        for flag in self.flags:
            if flag["product_id"] != product_id:
                continue
            if flag["flag_type"] == "non_comparable_basis":
                continue  # catalog-wide note. The tools work comparability out per comparison set (decision 12).
            if self.mode == "customer" and flag["audience"] != "customer":
                continue
            if self.mode == "customer" and any(name in flag["message"] for name in other_eol):
                continue  # customer mode never names another end-of-life product
            if allowed is not None and flag["flag_type"] not in allowed:
                continue
            if keys is not None and flag["canonical_key"] not in keys:
                continue
            if any(note["note"] == flag["message"] for note in notes):
                continue  # the same note can sit on two fields; show it once
            notes.append({"type": flag["flag_type"], "field": flag["canonical_key"], "note": flag["message"]})
        return notes

    def _identity(self, index: int) -> dict:
        row = self.products[index]
        entry = {"product": row["product_name"], "product_type": row["product_type"],
                 "manufacturer": row["manufacturer"], "source_file": self._file(index)}
        if row.get("lifecycle_status"):
            entry["lifecycle_status"] = "EOL (end of life)" if self._is_eol(row) else row["lifecycle_status"]
        return entry

    def _eol_notice(self, index: int, question: str) -> dict:
        """Customer mode, EOL product asked for by name: label it and log a hand-off (decisions 22 and 25)."""
        notice = {
            "lifecycle_label": "End of life",
            **self._source(index, "lifecycle_status"),
            "note": ("This product is end of life. It is shown because it was asked for by name. No datasheet states "
                     "a migration path, so do not name an official substitute. Current products may be listed only "
                     "with the label 'spec-similar, not an official migration path'. Offer a follow-up from Sales."),
        }
        if self.mode == "customer":
            notice["handoff_logged"] = self.request_followup(
                question=question, requirements={"product": self.products[index]["product_name"]},
                reason="replacement_wanted")
        return notice

    # ------------------------------------------------------------------ comparability of a ranking

    def _basis(self, index: int, column: str) -> dict | None:
        table_column, summary_column, _ = BASIS_COLUMNS[column]
        row = self.products[index]
        if table_column and row.get(table_column):  # the table basis wins
            return {"basis": row[table_column], "from": "the table", **self._source(index, table_column)}
        if row.get(summary_column):
            return {"basis": row[summary_column], "from": "the summary", **self._source(index, summary_column)}
        return None

    def _ranking(self, indexes: list[int], sort_by: list[str]) -> dict:
        ranking = {"sort_by": sort_by if len(sort_by) > 1 else sort_by[0], "comparable": True, "caveats": []}
        keys = {self.column_key[column] for column in sort_by}
        if len(keys) > 1:
            units = sorted({f"{column} ({self.attributes[self.column_key[column]].get('unit') or 'no unit'})" for column in sort_by})
            ranking.update(comparable=False, reason=(
                f"These fields are not on the same unit or mode: {', '.join(units)}. Values are shown side by side, "
                "with no ranking. FP4 TFLOPS, TOPS and FP32 TFLOPS are different units; base and Super mode differ too."))
            return ranking
        column, key = sort_by[0], next(iter(keys))
        ranked = [i for i in indexes if self.products[i][column] is not None]
        claims = [f for f in self.flags if f["flag_type"] == "vendor_claim_check" and f["canonical_key"] == key
                  and f["product_id"] in {self.products[i]["product_id"] for i in ranked}]
        if claims:
            ranking.update(comparable=False, reason=(
                f"{claims[0]['product_name']}: a headline claim in the datasheet summary uses this figure on a "
                f"different unit. {claims[0]['message']}"))
            return ranking
        if column in BASIS_COLUMNS:
            # A basis has two parts: precision and sparsity. Two figures are not comparable only when both
            # sides state a part and it differs. A part that one side does not state gives a caveat, not a "no".
            implied_precision = BASIS_COLUMNS[column][2]
            sides = []
            for i in ranked:
                basis = self._basis(i, column)
                parts = parse_basis(basis["basis"] if basis else None)
                parts["precision"] = parts["precision"] or implied_precision
                where = f" (from {basis['from']}, p.{basis['page']})" if basis else ""
                sides.append({"name": self.products[i]["product_name"], "parts": parts,
                              "text": f"{self.products[i]['product_name']}: {describe_basis(parts)}{where}"})
                stated = {"product": self.products[i]["product_name"], "precision": parts["precision"] or "not stated",
                          "sparsity": parts["sparsity"] or "not stated"}
                if basis:  # a basis is always shown with where it was read: the table or the summary
                    stated.update(printed=basis["basis"], stated_in=basis["from"], source_file=self._file(i),
                                  page=basis["page"], source_type=basis["source_type"])
                ranking.setdefault("basis", []).append(stated)
            for first, second in combinations(sides, 2):
                part = basis_conflict(first["parts"], second["parts"])
                if part:
                    ranking.update(comparable=False, reason=(
                        f"The stated bases differ on {part}, so these figures are not like for like: "
                        f"{first['text']}; {second['text']}. Values are shown side by side, with no ranking."))
                    return ranking
            fully_stated = all(side["parts"]["precision"] and side["parts"]["sparsity"] for side in sides)
            if sides:
                ranking["caveats"].append(
                    "What each datasheet states for this figure: " + "; ".join(side["text"] for side in sides)
                    + (". Every side states the same basis." if fully_stated else
                       ". Some sides do not state a part of the basis. No stated part differs, so the figures are "
                       "ranked as printed."))
        not_ranked = [self.products[i]["product_name"] for i in indexes if self.products[i][column] is None]
        if not_ranked:
            ranking["not_ranked"] = {"products": not_ranked, "why": f"No '{column}' row in the spec table."}
        descending = True
        ranking["order"] = [self.products[i]["product_name"] for i in
                            sorted(ranked, key=lambda i: self.products[i][column], reverse=descending)]
        return ranking

    # ------------------------------------------------------------------ tools

    def list_attributes(self, tier: str = "core") -> dict:
        """Every field that can be used in a filter, with its meaning, unit and coverage."""
        fields = []
        for column in self.columns:
            attribute = self.attributes[self.column_key[column]]
            if tier != "all" and attribute["tier"] != tier:
                continue
            entry = {"field": column, "meaning": attribute["why_it_matters"], "type": attribute["type"],
                     "products_with_value": attribute["products_with_value"], "applies_to": attribute["applies_to"]}
            if attribute.get("unit"):
                entry["unit"] = attribute["unit"]
            if attribute.get("comparability_note"):
                entry["note"] = attribute["comparability_note"]
            fields.append(entry)
        types = sorted({row["product_type"] for row in self.products if row["product_type"]})
        return {"mode": self.mode, "tier": tier, "operators": list(OPS), "product_types": types,
                "boolean_fields_print": "Yes", "blank_means": "not in the spec table (never 'No')", "fields": fields}

    def search_products(self, requirements: list[dict] | None = None, product_type: str | None = None,
                        sort_by: str | list[str] | None = None, limit: int = 5,
                        names: list[str] | None = None) -> dict:
        requirements = requirements or []
        sort_columns = [sort_by] if isinstance(sort_by, str) else list(sort_by or [])
        for requirement in requirements:
            self._check_field(requirement.get("field", ""))
            if requirement.get("op") not in OPS:
                raise CatalogError(f"Unknown operator {requirement.get('op')!r}. Use one of {list(OPS)}.")
        for column in sort_columns:
            self._check_field(column)
        scope = [self._find(name) for name in names] if names else list(range(len(self.products)))
        if product_type:
            scope = [i for i in scope if _same_text(self.products[i]["product_type"], product_type)]

        involved = [r["field"] for r in requirements] + sort_columns
        note_keys = {self.column_key[c] for c in involved}
        if note_keys & {"ai_perf", "ai_perf_super", "fp4"}:
            note_keys |= {"vendor_claim", "ai_perf_basis", "fp4"}
        matches, partials, excluded, eol_hidden, needs_summary = [], [], [], 0, set()

        for i in scope:
            row = self.products[i]
            entry = self._identity(i)
            checks, unknown, failed, conditions = [], [], [], []
            for requirement in requirements:
                column, op, target = requirement["field"], requirement["op"], requirement.get("value")
                if row[column] is None:
                    missing = self._missing(i, column)
                    missing["needed"] = f"{op} {target}" if op != "stated" else "stated"
                    unknown.append(missing)
                    continue
                passed = _test(row[column], op, target)
                check = {**self._value(i, column), "needed": f"{op} {target}", "result": "pass" if passed else "fail"}
                twin = SUPER_TWIN.get(column)
                if twin and row.get(twin) is not None and op != "stated":
                    within = _test(row[twin], op, target)
                    check["super_mode"] = {**self._value(i, twin), "meets_requirement": within}
                    if passed and not within:
                        check["super_mode"]["flag"] = "Base mode meets the requirement. Super mode does not."
                checks.append(check)
                if not passed:
                    failed.append(f"{column} is {row[column]} (needed {op} {target})")
                for rule in CONDITIONAL_RULES:
                    condition = row.get("op_temp_condition")
                    if (passed and column == rule["field"] and rule["value"].search(str(row[column]))
                            and condition and rule["condition"].search(condition)):
                        entry["match_type"] = "conditional match"
                        entry["condition_note"] = rule["note"]
            if AMBIENT_FIELDS & set(r["field"] for r in requirements) and row.get("op_temp_condition"):
                conditions.append({**self._value(i, "op_temp_condition"),
                                   "note": "Always show this condition next to the operating temperature."})
            for column in sort_columns:
                if column not in [c["field"] for c in checks] and row[column] is not None:
                    checks.append({**self._value(i, column), "result": "sort field"})
            entry["checks"] = checks
            if conditions:
                entry["conditions"] = conditions
            allowed = CUSTOMER_FLAG_TYPES if self.mode == "customer" else SALES_SEARCH_FLAG_TYPES
            notes = self._notes(i, note_keys | {"lifecycle_status", "compute_module", "memory"}, allowed)
            if notes:
                entry["notes"] = notes

            if failed:
                bucket, entry["reasons"] = excluded, failed
            elif unknown:
                bucket, entry["not_in_spec_table"] = partials, unknown
                entry["recommend"] = False
                entry["why_partial"] = "A required field is not in the spec table. Say so and offer to confirm."
            else:
                bucket = matches
                entry.setdefault("match_type", "match")

            if self._is_eol(row) and self.mode == "customer":
                eol_hidden += bucket is not excluded  # count only products that would otherwise be shown
                continue
            if unknown:
                needs_summary.add(i)
            bucket.append((i, entry))

        ranking = None
        if sort_columns:
            ranking = self._ranking([i for i, _ in matches], sort_columns)
            order = ranking.get("order", [])
            matches.sort(key=lambda pair: order.index(pair[1]["product"]) if pair[1]["product"] in order else len(order))
            first = sort_columns[0]
            partials.sort(key=lambda pair: (len(pair[1]["not_in_spec_table"]),
                                            -(self.products[pair[0]][first] or 0), pair[1]["product"]))
        else:
            partials.sort(key=lambda pair: (len(pair[1]["not_in_spec_table"]), pair[1]["product"]))
        excluded.sort(key=lambda pair: (len(pair[1]["reasons"]), pair[1]["product"]))

        shown_partials = partials[:MAX_PARTIALS]
        result = {
            "mode": self.mode,
            "matches": [entry for _, entry in matches[:limit]],
            "matches_total": len(matches),
            "partial_matches": [entry for _, entry in shown_partials],
            "partial_matches_more": max(len(partials) - MAX_PARTIALS, 0),
            "excluded": [{"product": e["product"], "product_type": e["product_type"], "reasons": e["reasons"],
                          **({"lifecycle_status": e["lifecycle_status"]} if "lifecycle_status" in e else {})}
                         for _, e in excluded[:limit]],
            "excluded_more": max(len(excluded) - limit, 0),
        }
        if ranking:
            result["ranking"] = ranking
        if self.mode == "customer":
            plural = "product" if eol_hidden == 1 else "products"
            result["end_of_life_not_shown"] = {"count": eol_hidden, "say": f"{eol_hidden} end-of-life {plural} not shown."}
        shown = {i for i, _ in shown_partials} & needs_summary
        if shown:
            result["summaries"] = {self.products[i]["product_name"]: self._summary(i) for i in sorted(shown)}
        return result

    def get_product(self, name: str, fields: list[str] | None = None) -> dict:
        index = self._find(name)
        row = self.products[index]
        for column in fields or []:
            self._check_field(column)
        result = {"mode": self.mode, **self._identity(index)}
        if self._is_eol(row):
            result["end_of_life"] = self._eol_notice(index, f"Customer asked about {row['product_name']} (EOL).")
        product_type = row["product_type"] or ""
        if fields:
            wanted, missing_candidates = fields, fields
        else:
            wanted = [c for c in self.columns if c not in ("summary_text", "product_id", "product_name")]
            missing_candidates = [
                c for c in self.columns
                if self.attributes[self.column_key[c]]["tier"] == "core"
                and product_type in (self.attributes[self.column_key[c]]["applies_to"] or "")
                and not c.endswith(("_min_w", "_min_v", "_summary")) and "_super" not in c
            ]
        result["values"] = [self._value(index, c) for c in wanted if row[c] is not None]
        result["not_in_spec_table"] = [self._missing(index, c) for c in missing_candidates if row[c] is None]
        if AMBIENT_FIELDS & set(wanted) and row.get("op_temp_condition") and "op_temp_condition" not in wanted:
            result["values"].append(self._value(index, "op_temp_condition"))
        keys = {self.column_key[c] for c in fields} if fields else None
        notes = self._notes(index, keys)
        if notes:
            result["notes"] = notes
        if not fields:
            hidden = {p["product_id"] for p in self.products if self._is_eol(p)} if self.mode == "customer" else set()
            links = [{k: link[k] for k in ("relation", "target_printed", "target_in_catalog", "page", "source_type")}
                     | ({"rule": link["derivation_rule"]} if link["derivation_rule"] else {})
                     for link in self.links
                     if link["from_product_id"] == row["product_id"] and link["target_product_id"] not in hidden]
            if links:
                result["relationships"] = links
        result["summary"] = self._summary(index)
        return result

    def compare_products(self, names: list[str], fields: list[str] | None = None) -> dict:
        if len(names) < 2:
            raise CatalogError("Give at least two product names to compare.")
        indexes = [self._find(name) for name in names]
        for column in fields or []:
            self._check_field(column)
        skip = {"product_id", "product_name", "summary_text", "manufacturer", "product_type"}
        columns = fields or [c for c in self.columns if c not in skip
                             and any(self.products[i][c] is not None for i in indexes)]
        products = []
        for i in indexes:
            entry = self._identity(i)
            if self._is_eol(self.products[i]):
                entry["end_of_life"] = self._eol_notice(i, f"Customer compared {self.products[i]['product_name']} (EOL).")
            products.append(entry)
        rows, any_missing = [], False
        for column in columns:
            values, raw = {}, []
            for i in indexes:
                name, value = self.products[i]["product_name"], self.products[i][column]
                raw.append(value)
                if value is None:
                    missing = self._missing(i, column)
                    values[name] = {k: missing[k] for k in ("value", "status", "summary_mentions") if k in missing}
                    any_missing = True
                else:
                    values[name] = {"value": value, **self._source(i, column)}
            unit = self.attributes[self.column_key[column]].get("unit")
            stated = [v for v in raw if v is not None]
            same = len(stated) == len(raw) and all(_test(v, "eq", stated[0]) for v in stated)
            rows.append({"field": column, **({"unit": unit} if unit else {}), "same": same, "values": values})
        result = {"mode": self.mode, "products": products,
                  "same": [r["field"] for r in rows if r["same"]],
                  "different": [r["field"] for r in rows if not r["same"]], "rows": rows}
        for column in BASIS_COLUMNS:
            if column in columns and sum(self.products[i][column] is not None for i in indexes) > 1:
                ranking = self._ranking(indexes, [column])
                result.setdefault("comparability", {})[column] = {"comparable": ranking["comparable"]} | {
                    k: ranking[k] for k in ("reason", "caveats", "basis") if ranking.get(k)}
        keys = {self.column_key[c] for c in columns} | {"vendor_claim"}
        notes = {self.products[i]["product_name"]: self._notes(i, keys) for i in indexes}
        if any(notes.values()):
            result["notes"] = {name: items for name, items in notes.items() if items}
        if any_missing:
            result["summaries"] = {self.products[i]["product_name"]: self._summary(i) for i in indexes}
        return result

    def request_followup(self, question: str, requirements: dict | None = None,
                         reason: str = "not_in_datasheet", contact: str | None = None) -> dict:
        """Log a question the catalog cannot answer as a hand-off for a person."""
        if reason not in FOLLOWUP_OWNERS:
            raise CatalogError(f"Unknown reason {reason!r}. Use one of {sorted(FOLLOWUP_OWNERS)}.")
        if self.log_dir is None:
            raise CatalogError("No follow-up log folder is configured (RF_LOG_DIR).")
        self.log_dir.mkdir(parents=True, exist_ok=True)
        path = self.log_dir / "followups.jsonl"
        record = {
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "mode": self.mode, "question": question, "requirements": requirements or {},
            "reason": reason, "suggested_owner": FOLLOWUP_OWNERS[reason], "contact": contact,
        }
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        return {"logged": True, "reason": reason, "suggested_owner": record["suggested_owner"],
                "say": f"I have passed this to {record['suggested_owner']} for a follow-up."}
