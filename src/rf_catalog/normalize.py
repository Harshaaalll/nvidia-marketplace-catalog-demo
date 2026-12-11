"""Turn printed values into typed values. Code only. The printed text is always kept as value_raw."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from .model import Number

NUMBER = r"\d[\d,]*(?:\.\d+)?"
_NUMBER_WITH_UNIT = re.compile(rf"^(-?{NUMBER})\s*(.*)$")
_RANGE = re.compile(rf"^(-?{NUMBER})\s*[–\-~]\s*({NUMBER})\s*(.*)$")
_DIMENSIONS = re.compile(rf"^({NUMBER})\s*[×x]\s*({NUMBER})\s*[×x]\s*({NUMBER})\s*(.*)$")

DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "attributes.yaml"


def load_config(path: Path | None = None) -> dict:
    with Path(path or DEFAULT_CONFIG).open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def to_number(text: str) -> Number:
    """'1,024' -> 1024, '7.5' -> 7.5. Whole numbers stay integers."""
    cleaned = text.replace(",", "")
    return float(cleaned) if "." in cleaned else int(cleaned)


def _unit_matches(rest: str, unit: str) -> bool:
    """The text after the number must be empty or the expected unit ('°C' with or without a space)."""
    return rest.replace(" ", "") in ("", unit.replace(" ", ""))


def parse_number(value_raw: str, unit: str) -> Number | None:
    match = _NUMBER_WITH_UNIT.match(value_raw.strip())
    if not match or not _unit_matches(match.group(2), unit):
        return None
    return to_number(match.group(1))


def parse_range(value_raw: str, unit: str) -> tuple[Number, Number] | None:
    match = _RANGE.match(value_raw.strip())
    if not match or not _unit_matches(match.group(3), unit):
        return None
    return to_number(match.group(1)), to_number(match.group(2))


def parse_dimensions(value_raw: str, unit: str) -> tuple[Number, Number, Number] | None:
    match = _DIMENSIONS.match(value_raw.strip())
    if not match or not _unit_matches(match.group(4), unit):
        return None
    return to_number(match.group(1)), to_number(match.group(2)), to_number(match.group(3))


def parse_value(value_raw: str, value_type: str, unit: str) -> tuple[Number | None, Number | None, Number | None, bool]:
    """Return (value_num, value_min, value_max, parsed_ok). Text, list and bool values have no number."""
    if value_type == "number":
        number = parse_number(value_raw, unit)
        return number, None, None, number is not None
    if value_type == "range":
        bounds = parse_range(value_raw, unit)
        return (None, bounds[0], bounds[1], True) if bounds else (None, None, None, False)
    if value_type == "dimensions":
        return None, None, None, parse_dimensions(value_raw, unit) is not None
    return None, None, None, True


def columns_for(key: str, value_type: str, unit: str, unit_slugs: dict) -> list[str]:
    """Products-sheet column names for one canonical key. Units go in the header."""
    suffix = f"_{unit_slugs[unit]}" if unit else ""
    if value_type == "range":
        return [f"{key}_min{suffix}", f"{key}_max{suffix}"]
    if value_type == "dimensions":
        return [f"{key}{suffix}", f"{key}_a{suffix}", f"{key}_b{suffix}", f"{key}_c{suffix}"]
    return [f"{key}{suffix}"]


def cells_for(fact, value_type: str) -> list:
    """Products-sheet cell values for one fact, in the same order as columns_for()."""
    if value_type == "number":
        return [fact.value_num if fact.value_num is not None else fact.value_raw]
    if value_type == "range":
        return [fact.value_min, fact.value_max]
    if value_type == "dimensions":
        numbers = parse_dimensions(fact.value_raw, fact.unit) or (None, None, None)
        return [fact.value_raw, *numbers]
    return [fact.value_raw]
