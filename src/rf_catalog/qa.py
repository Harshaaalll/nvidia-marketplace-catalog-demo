"""QA flags: what a reviewer should know about the catalog. Each flag has a product, a field and a source.

Audience (docs/decisions.md, 26 and 27): customers see three flag types, in neutral words that cite the
table. Everything else is for Sales and the data team.
"""
from __future__ import annotations

from .basis import basis_conflict, parse_basis
from .classify import EDGE_SYSTEM
from .model import Fact
from .relationships import MODULE_TYPE, Resolver, same_family_modules

CUSTOMER_FLAG_TYPES = {"summary_vs_table_conflict", "non_comparable_basis", "vendor_claim_check"}
DERIVED_KEYS_WORTH_A_FLAG = {"manufacturer"}  # plus product_type when it is not a copy of a table row


def _flag(flag_type: str, product: dict, key: str, message: str, source: Fact | None = None, page: int = 1) -> dict:
    return {
        "flag_type": flag_type, "product_id": product["product_id"], "product_name": product["product_name"],
        "canonical_key": key, "message": message,
        "source_file": source.source_file if source else product["doc"].source_file,
        "page": source.page if source else page,
    }


def build_flags(products: list[dict], config: dict, resolver: Resolver) -> list[dict]:
    flags: list[dict] = []
    printed_name = {spec["key"]: printed for printed, spec in config["attributes"].items()}
    stated_bases = {p["product_name"]: p["by_key"]["ai_perf_basis"] for p in products if "ai_perf_basis" in p["by_key"]}

    for product in products:
        by_key, doc = product["by_key"], product["doc"]

        for page in doc.pages_without_table:
            flags.append(_flag("no_table_on_page", product, "", f"Page {page} has no specification table.", page=page))

        for fact in product["table_facts"]:
            if fact.canonical_key.startswith("unmapped_"):
                flags.append(_flag("unmapped_attribute", product, fact.canonical_key,
                                   f"The attribute '{fact.attribute_printed}' is not in the dictionary. "
                                   "The value is kept in Facts as text.", fact))

        lifecycle = by_key.get("lifecycle_status")
        if lifecycle and lifecycle.value_raw.strip().upper() == "EOL":
            flags.append(_flag("lifecycle_eol", product, "lifecycle_status",
                               f"The table lists Lifecycle Status: EOL (p.{lifecycle.page}).", lifecycle))

        if lifecycle is None:  # every product, whatever its type
            flags.append(_flag("missing_core_spec", product, "lifecycle_status",
                               "The datasheet table has no 'Lifecycle Status' row. The product is treated as available. "
                               "Confirm its status before quoting."))

        for key in config["core_specs_by_type"].get(product["product_type"], []):
            if key not in by_key:
                flags.append(_flag("missing_core_spec", product, key,
                                   f"The datasheet table has no '{printed_name[key]}' row. The value is not stated."))

        for fact in product["derived_facts"]:
            is_judgment = fact.canonical_key in DERIVED_KEYS_WORTH_A_FLAG or (
                fact.canonical_key == "product_type" and fact.value_raw == EDGE_SYSTEM)
            if is_judgment:
                flags.append(_flag("derived_value", product, fact.canonical_key,
                                   f"'{fact.value_raw}' is derived, not printed. Rule: {fact.derivation_rule}", fact))

        # ---- comparability of AI performance
        # A basis is compared by its parts (precision, sparsity), never as text. A part counts only when both
        # products state it.
        basis = by_key.get("ai_perf_basis")
        differing = [] if basis is None else [
            f"{name}: {fact.value_raw}" for name, fact in stated_bases.items()
            if name != product["product_name"] and basis_conflict(parse_basis(basis.value_raw), parse_basis(fact.value_raw))
        ]
        if differing:
            flags.append(_flag(
                "non_comparable_basis", product, "ai_perf_basis",
                f"The table states the basis \"{basis.value_raw}\" (p.{basis.page}). Another product states a "
                f"different basis ({'; '.join(differing)}). TOPS figures on different bases are not like for like.", basis))
        fp4 = by_key.get("fp4")
        if fp4 and "ai_perf" not in by_key:
            flags.append(_flag(
                "non_comparable_basis", product, "fp4",
                f"The table lists an FP4 figure of {fp4.value_raw} (p.{fp4.page}) and no TOPS row. FP4 TFLOPS and TOPS are "
                "different units, so this product is not ranked against TOPS figures.", fp4))

        # ---- systems and kits built on a module variant that has no datasheet here
        if product["product_type"] != MODULE_TYPE:
            siblings = same_family_modules(product, products)
            sibling_names = ", ".join(s["product_name"] for s in siblings) or "none"
            module, memory = by_key.get("compute_module"), by_key.get("memory")
            if module and resolver.resolve(module.value_raw, exact_only=True)[2] == "no":
                flags.append(_flag(
                    "variant_not_in_catalog", product, "compute_module",
                    f"The table names the module '{module.value_raw}' (p.{module.page}). That variant has no datasheet "
                    f"in this catalog. Same-family module in the catalog: {sibling_names}. Its specs are not this "
                    "product's specs.", module))
            elif not module and memory and siblings and all(
                    s["by_key"].get("memory") and s["by_key"]["memory"].value_num != memory.value_num for s in siblings):
                family = by_key["module_family"].value_raw
                sibling_memory = ", ".join(f"{s['product_name']}: {s['by_key']['memory'].value_raw}" for s in siblings)
                flags.append(_flag(
                    "variant_not_in_catalog", product, "memory",
                    f"The table lists {memory.value_raw} of memory (p.{memory.page}) and the module family '{family}'. "
                    f"The catalog's {family} module has a different memory size ({sibling_memory}). The product uses a "
                    "variant that has no datasheet in this catalog.", memory))
    return flags


def finish_flags(flags: list[dict]) -> list[dict]:
    """Add the audience and put the flags in a stable order."""
    for flag in flags:
        flag["audience"] = "customer" if flag["flag_type"] in CUSTOMER_FLAG_TYPES else "sales"
    return sorted(flags, key=lambda f: (f["product_id"], f["flag_type"], f["canonical_key"], f["message"]))
