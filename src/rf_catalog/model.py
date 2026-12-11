"""Data classes shared by the pipeline stages."""
from __future__ import annotations

from dataclasses import dataclass, field

Number = int | float

FACT_COLUMNS = [
    "product_id", "product_name", "group", "attribute_printed", "canonical_key", "mode", "value_raw",
    "value_num", "value_min", "value_max", "unit", "source_file", "page", "source_type", "derivation_rule",
    "context",
]


@dataclass(frozen=True)
class RawRow:
    """One table row exactly as printed, with the page it is on."""
    page: int
    group: str
    attribute: str
    value: str


@dataclass
class Document:
    """Everything read from one datasheet PDF."""
    source_file: str
    title: str
    summary: str
    rows: list[RawRow]
    page_count: int
    pages_without_table: list[int] = field(default_factory=list)
    malformed_rows: int = 0


@dataclass
class Fact:
    """One value from one place in one datasheet. Facts are the only truth in the catalog."""
    product_id: str
    product_name: str
    group: str
    attribute_printed: str
    canonical_key: str
    mode: str
    value_raw: str
    value_num: Number | None
    value_min: Number | None
    value_max: Number | None
    unit: str
    source_file: str
    page: int
    source_type: str  # table | summary | derived
    derivation_rule: str = ""
    context: str = ""  # summary values only: the clause the value was read from

    @property
    def source_label(self) -> str:
        return f"{self.source_file}, p.{self.page} ({self.source_type})"

    def as_row(self) -> list:
        return [getattr(self, column) for column in FACT_COLUMNS]


@dataclass
class Catalog:
    facts: list[Fact]
    product_columns: list[str]
    products: list[dict]
    sources: list[dict]
    attributes: list[dict]
    relationships: list[dict]
    qa_flags: list[dict]
    stats: dict
