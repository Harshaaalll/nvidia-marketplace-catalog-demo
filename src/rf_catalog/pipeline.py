"""The whole run: PDFs -> facts -> products, sources, attributes, relationships, QA flags. No LLM."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from .classify import derive_identity
from .extract import extract_all
from .model import Catalog, Fact
from .normalize import cells_for, columns_for, load_config, parse_value, slugify
from .qa import build_flags, finish_flags
from .relationships import Resolver, table_links
from .summary_facts import extract_summary_facts, new_stats


def _table_facts(doc, product_id: str, config: dict, problems: dict) -> list[Fact]:
    facts = []
    for row in doc.rows:
        spec = config["attributes"].get(row.attribute)
        if spec is None:
            spec = {"key": f"unmapped_{slugify(row.attribute).replace('-', '_')}", "type": "text"}
            problems["unmapped"].add(row.attribute)
        unit = spec.get("unit", "")
        value_num, value_min, value_max, parsed = parse_value(row.value, spec["type"], unit)
        if not parsed:
            problems["unparsed"].append(f"{doc.source_file} p.{row.page}: {row.attribute} = {row.value}")
        facts.append(Fact(
            product_id=product_id, product_name=doc.title, group=row.group, attribute_printed=row.attribute,
            canonical_key=spec["key"], mode=spec.get("mode", ""), value_raw=row.value, value_num=value_num,
            value_min=value_min, value_max=value_max, unit=unit, source_file=doc.source_file, page=row.page,
            source_type="table",
        ))
    return facts


def _column_specs(config: dict) -> list[tuple[str, str, str]]:
    """(canonical key, type, unit) for every Products column group, in sheet order."""
    by_key = {spec["key"]: spec for spec in config["attributes"].values()} | config["other_keys"]
    identity = config["identity_columns"]
    ordered = list(identity)
    for tier in ("core", "detail"):
        ordered += [spec["key"] for spec in config["attributes"].values()
                    if spec["tier"] == tier and spec["key"] not in identity]
    ordered += config["summary_columns"]
    return [(key, by_key[key]["type"], by_key[key].get("unit", "")) for key in ordered]


def _attribute_rows(config: dict, products: list[dict], facts: list[Fact]) -> list[dict]:
    type_of = {p["product_id"]: p["product_type"] for p in products}
    rows = []
    entries = [(printed, spec["key"], spec) for printed, spec in config["attributes"].items()]
    entries += [("", key, spec) for key, spec in config["other_keys"].items()]
    for printed, key, spec in entries:
        having = [f for f in facts if f.canonical_key == key]
        groups = Counter(f.group for f in having)
        rows.append({
            "canonical_key": key,
            "printed_names": printed,
            "unit": spec.get("unit", ""),
            "type": spec["type"],
            "group": groups.most_common(1)[0][0] if groups else "",
            "mode": spec.get("mode", ""),
            "tier": spec["tier"],
            "why_it_matters": spec["why"],
            "products_with_value": len({f.product_id for f in having}),
            "applies_to": ", ".join(sorted({type_of[f.product_id] for f in having if type_of[f.product_id]})),
            "comparability_note": spec.get("note", ""),
        })
    return rows


def build_catalog(pdf_dir: Path, config_path: Path | None = None) -> Catalog:
    config = load_config(config_path)
    docs = extract_all(Path(pdf_dir))
    if not docs:
        raise FileNotFoundError(f"No PDF files found in {pdf_dir}")

    problems = {"unmapped": set(), "unparsed": [], "duplicates": []}
    products = []
    for doc in docs:
        product_id = slugify(doc.title)
        table_facts = _table_facts(doc, product_id, config, problems)
        by_key: dict[str, Fact] = {}
        for fact in table_facts:
            if fact.canonical_key in by_key:
                problems["duplicates"].append(f"{doc.source_file}: {fact.attribute_printed}")
            by_key.setdefault(fact.canonical_key, fact)
        derived_facts = derive_identity(doc, product_id, by_key)
        product_type = next((f.value_raw for f in derived_facts if f.canonical_key == "product_type"), "")
        products.append({
            "doc": doc, "product_id": product_id, "product_name": doc.title, "product_type": product_type,
            "table_facts": table_facts, "by_key": by_key, "derived_facts": derived_facts,
        })
    products.sort(key=lambda p: p["product_id"])
    ids = [p["product_id"] for p in products]
    if len(set(ids)) != len(ids):
        raise ValueError(f"Two datasheets give the same product id: {sorted(i for i in ids if ids.count(i) > 1)}")

    families = {p["by_key"]["module_family"].value_raw for p in products if "module_family" in p["by_key"]}
    resolver = Resolver({p["product_name"]: p["product_id"] for p in products}, families)

    facts: list[Fact] = []
    relationships: list[dict] = []
    flags = build_flags(products, config, resolver)
    pattern_stats = new_stats(config)
    clauses_total = clauses_uncovered = 0
    for product in products:
        summary = extract_summary_facts(product, products, config, resolver, pattern_stats)
        product["summary_facts"] = summary.facts
        facts += product["table_facts"] + product["derived_facts"] + summary.facts
        relationships += table_links(product, products, resolver) + summary.links
        flags += summary.flags
        clauses_total += summary.clauses_total
        clauses_uncovered += summary.clauses_uncovered

    # ---- Products and Sources: two pivots of the same fact list
    column_specs = _column_specs(config)
    unit_slugs = config["unit_slugs"]
    product_columns = [c for key, value_type, unit in column_specs for c in columns_for(key, value_type, unit, unit_slugs)]
    product_rows, source_rows = [], []
    for product in products:
        first_by_key: dict[str, Fact] = {}
        for fact in product["table_facts"] + product["derived_facts"] + product["summary_facts"]:
            first_by_key.setdefault(fact.canonical_key, fact)
        row = dict.fromkeys(product_columns)
        source_row = dict.fromkeys(product_columns)
        for key, value_type, unit in column_specs:
            fact = first_by_key.get(key)
            if fact is None:
                continue  # not stated: the cell stays blank
            for column, value in zip(columns_for(key, value_type, unit, unit_slugs), cells_for(fact, value_type)):
                if value is not None:
                    row[column] = value
                    source_row[column] = fact.source_label
        product_rows.append(row)
        source_rows.append(source_row)

    stats = {
        "pdfs": len(docs),
        "pages": sum(doc.page_count for doc in docs),
        "products": len(products),
        "facts": len(facts),
        "facts_by_source_type": dict(sorted(Counter(f.source_type for f in facts).items())),
        "printed_attributes": len({f.attribute_printed for f in facts if f.source_type == "table"}),
        "unmapped_attributes": len(problems["unmapped"]),
        "unmapped_attribute_names": sorted(problems["unmapped"]),
        "unparsed_values": problems["unparsed"],
        "duplicate_rows": problems["duplicates"],
        "malformed_rows": sum(doc.malformed_rows for doc in docs),
        "summary_patterns": pattern_stats,
        "summary_clauses_total": clauses_total,
        "summary_clauses_uncovered": clauses_uncovered,
    }
    flags = finish_flags(flags)
    stats["qa_flags_by_type"] = dict(sorted(Counter(f["flag_type"] for f in flags).items()))

    return Catalog(
        facts=facts, product_columns=product_columns, products=product_rows, sources=source_rows,
        attributes=_attribute_rows(config, products, facts), relationships=relationships, qa_flags=flags, stats=stats,
    )
