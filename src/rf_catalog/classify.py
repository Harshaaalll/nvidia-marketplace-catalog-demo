"""Derived identity values: product id, name, type, manufacturer, platform. Each one records its rule."""
from __future__ import annotations

from .model import Document, Fact

EDGE_SYSTEM = "Edge System"


def _derived(product_id: str, name: str, key: str, value: str, source_file: str, page: int, rule: str) -> Fact:
    return Fact(
        product_id=product_id, product_name=name, group="Identity", attribute_printed="", canonical_key=key,
        mode="", value_raw=value, value_num=None, value_min=None, value_max=None, unit="",
        source_file=source_file, page=page, source_type="derived", derivation_rule=rule,
    )


def derive_identity(doc: Document, product_id: str, by_key: dict[str, Fact]) -> list[Fact]:
    name, file = doc.title, doc.source_file
    facts = [
        _derived(product_id, name, "product_id", product_id, file, 1, "Slug of the title line on page 1."),
        _derived(product_id, name, "product_name", name, file, 1, "The title line at the top of page 1, as printed."),
    ]

    device_type, manufacturer, platform = by_key.get("device_type"), by_key.get("manufacturer"), by_key.get("compute_platform")
    if device_type:
        facts.append(_derived(product_id, name, "product_type", device_type.value_raw, file, device_type.page,
                              "Copied from the Device Type row."))
    elif manufacturer:
        facts.append(_derived(
            product_id, name, "product_type", EDGE_SYSTEM, file, manufacturer.page,
            "The table has no Device Type row and has a Manufacturer row, so the product is a partner edge system.",
        ))

    if not manufacturer and platform and platform.value_raw.startswith("NVIDIA"):
        facts.append(_derived(
            product_id, name, "manufacturer", "NVIDIA", file, platform.page,
            f"The table has no Manufacturer row. The Compute Platforms row reads '{platform.value_raw}', so the maker is NVIDIA.",
        ))

    if platform:
        facts.append(_derived(
            product_id, name, "platform", platform.value_raw.removeprefix("NVIDIA ").strip(), file, platform.page,
            "The Compute Platforms row without the 'NVIDIA ' prefix.",
        ))
    return facts
