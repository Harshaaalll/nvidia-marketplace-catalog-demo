"""Links between products: a system and its module, a kit and its module family. Every link has a source."""
from __future__ import annotations

import re

from .model import Fact

MODULE_TYPE = "System-on-Module"


class Resolver:
    """Match a printed product or family name against the products in this catalog."""

    def __init__(self, titles: dict[str, str], families: set[str]):
        self.titles = titles  # product_name -> product_id
        self.families = sorted(families)

    def resolve(self, text: str, exact_only: bool = False) -> tuple[str, str, str]:
        """Return (target_product_id, target_family, target_in_catalog: yes | family | no)."""
        wanted = text.strip().casefold()
        for name, product_id in self.titles.items():
            if name.casefold() == wanted:
                return product_id, "", "yes"
        if exact_only or not wanted:
            return "", "", "no"
        for family in self.families:
            if family.casefold() == wanted or family.casefold().endswith(" " + wanted):
                return "", family, "family"
        pattern = re.compile(rf"\b{re.escape(wanted)}\b")
        containing = [pid for name, pid in self.titles.items() if pattern.search(name.casefold())]
        if len(containing) == 1:
            return containing[0], "", "yes"
        return "", "", "no"


def make_link(product_id: str, product_name: str, relation: str, target_printed: str,
              resolved: tuple[str, str, str], source: Fact, source_type: str | None = None,
              derivation_rule: str = "") -> dict:
    target_product_id, target_family, in_catalog = resolved
    return {
        "from_product_id": product_id,
        "from_product_name": product_name,
        "relation": relation,
        "target_printed": target_printed,
        "target_product_id": target_product_id,
        "target_family": target_family,
        "target_in_catalog": in_catalog,
        "source_file": source.source_file,
        "page": source.page,
        "source_type": source_type or source.source_type,
        "derivation_rule": derivation_rule,
    }


def table_links(product: dict, products: list[dict], resolver: Resolver) -> list[dict]:
    """Links from the Compatibility rows of one product, plus derived same-family links."""
    links = []
    by_key, product_id, name = product["by_key"], product["product_id"], product["product_name"]
    is_module = product["product_type"] == MODULE_TYPE

    module_fact = by_key.get("compute_module")
    if module_fact:
        resolved = resolver.resolve(module_fact.value_raw, exact_only=True)
        links.append(make_link(product_id, name, "built_on", module_fact.value_raw, resolved, module_fact))

    family_fact = by_key.get("module_family")
    if family_fact and not is_module:
        links.append(make_link(product_id, name, "built_on_family", family_fact.value_raw,
                               ("", family_fact.value_raw, "family"), family_fact))
        for sibling in same_family_modules(product, products):
            links.append(make_link(
                product_id, name, "same_family_as", sibling["product_name"],
                (sibling["product_id"], family_fact.value_raw, "yes"), family_fact, source_type="derived",
                derivation_rule=(
                    f"Both list '{family_fact.value_raw}' in the Compute Module Families row. "
                    "Same family only: the module variant may differ, so its specs are not this product's specs."
                ),
            ))
    return links


def same_family_modules(product: dict, products: list[dict]) -> list[dict]:
    family_fact = product["by_key"].get("module_family")
    if not family_fact:
        return []
    return [
        other for other in products
        if other["product_id"] != product["product_id"]
        and other["product_type"] == MODULE_TYPE
        and other["by_key"].get("module_family")
        and other["by_key"]["module_family"].value_raw == family_fact.value_raw
    ]
