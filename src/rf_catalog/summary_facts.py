"""Facts from the summary paragraph on page 1. Generic regex patterns and a keyword list only.

Rule: no pattern here may exist for one product's sentence. Whatever the patterns miss stays readable,
because the full paragraph is stored as its own fact (`summary_text`). Hits and misses are counted.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .model import Fact
from .normalize import slugify, to_number
from .relationships import Resolver, make_link

NUM = r"\d+(?:,\d{3})*(?:\.\d+)?"
PRICE = re.compile(rf"\$\s?({NUM})")
PART_NUMBER = re.compile(r"P/N\s+([0-9A-Z]+(?:-[0-9A-Z]+)+)")
UNTIL_YEAR = re.compile(r"\buntil\s+((?:19|20)\d{2})\b")
CPU_TYPE = re.compile(r"((?:dual-[A-Z]\w+ \+ )?\d+-core [A-Z][\w-]*)(?![\w-])(?! GPU)")
COMPARATIVE = re.compile(r"((?:over |up to |about )?(\d+(?:\.\d+)?)x\s+([A-Z][A-Za-z0-9 ]*?)\s+AI compute)")
PIN_COMPATIBLE = re.compile(r"pin-compatible with ([^.;,]+)")
BUILT_ON = re.compile(r"built on (?:the )?([^.;,]+?)(?: module)?(?=[.;,]|$)")
CARRIER_FOR = re.compile(r"(?<!pin-)compatible with (?:all )?([^.;,]+?) modules")
CLAUSE_SEPARATOR = re.compile(r"[;,]\s+|\s+—\s+|\.\s+|\.$")
BRACKETS = re.compile(r"\([^()]*\)")
BASIS_QUALIFIERS = {"sparse", "dense"}
# A relationship target that is only a pronoun cannot be resolved by a pattern.
PRONOUNS = {"it", "them", "this", "that", "these", "those", "the same"}


@dataclass
class SummaryResult:
    facts: list[Fact] = field(default_factory=list)
    flags: list[dict] = field(default_factory=list)
    links: list[dict] = field(default_factory=list)
    spans: list[tuple[int, int]] = field(default_factory=list)  # parts of the summary a pattern used
    clauses_total: int = 0
    clauses_uncovered: int = 0


def new_stats(config: dict) -> dict:
    names = ["price", "part_number", "until_year", "cpu_type", "numeric_claim", "comparative_claim",
             "pin_compatible", "built_on", "carrier_for", "keyword"]
    return {name: {"matched": 0, "used": 0, "missed": 0} for name in names}


def _count(stats: dict, pattern: str, used: bool) -> None:
    stats[pattern]["matched"] += 1
    stats[pattern]["used" if used else "missed"] += 1


def clause_spans(text: str) -> list[tuple[int, int]]:
    spans, start = [], 0
    for separator in CLAUSE_SEPARATOR.finditer(text):
        if separator.start() > start:
            spans.append((start, separator.start()))
        start = separator.end()
    if start < len(text):
        spans.append((start, len(text)))
    return spans


def context_clauses(text: str) -> list[tuple[int, int]]:
    """Clauses for the `context` column. Brackets stay whole, so "(802.3af, 30W total)" is not cut in two.

    `clause_spans` above is kept as it is for the coverage count in the build log.
    """
    masked = BRACKETS.sub(lambda match: "_" * len(match.group()), text)
    return clause_spans(masked)


def clause_at(text: str, position: int) -> str:
    """The clause that holds one position of the summary."""
    for start, end in context_clauses(text):
        if start <= position < end:
            return text[start:end].strip()
    return ""


def _with_unit(fact: Fact) -> str:
    return fact.value_raw if not fact.unit or fact.unit in fact.value_raw else f"{fact.value_raw} {fact.unit}"


def extract_summary_facts(product: dict, products: list[dict], config: dict, resolver: Resolver,
                          stats: dict) -> SummaryResult:
    doc, product_id, name, by_key = product["doc"], product["product_id"], product["product_name"], product["by_key"]
    text, result = doc.summary, SummaryResult()
    if not text:
        return result

    def fact(key: str, raw: str, num=None, low=None, high=None, unit: str = "", at: int | None = None) -> Fact:
        made = Fact(product_id=product_id, product_name=name, group="Summary", attribute_printed="",
                    canonical_key=key, mode="", value_raw=raw, value_num=num, value_min=low, value_max=high,
                    unit=unit, source_file=doc.source_file, page=1, source_type="summary",
                    context="" if at is None else clause_at(text, at))
        result.facts.append(made)
        return made

    def flag(flag_type: str, key: str, message: str) -> None:
        result.flags.append({"flag_type": flag_type, "product_id": product_id, "product_name": name,
                             "canonical_key": key, "message": message, "source_file": doc.source_file, "page": 1})

    def summary_only(key: str, raw: str) -> None:
        flag("summary_only_fact", key, f"Stated only in the summary line: \"{raw}\". No table row states it.")

    summary_fact = fact("summary_text", text)

    # ---- price, part number, lifecycle year, CPU type
    for match in PRICE.finditer(text):
        fact("price_usd_list", match.group(0), num=to_number(match.group(1)), unit="USD", at=match.start())
        summary_only("price_usd_list", match.group(0))
        result.spans.append(match.span())
        _count(stats, "price", used=True)

    for index, match in enumerate(PART_NUMBER.finditer(text)):
        result.spans.append(match.span())
        if index == 0:  # positional rule: the first part number in a summary is the product's own
            fact("part_number", match.group(1), at=match.start())
            summary_only("part_number", match.group(0))
            _count(stats, "part_number", used=True)
        else:  # a later part number belongs to another product that the pattern cannot name
            fact("part_number_mentioned", match.group(1), at=match.start())
            _count(stats, "part_number", used=False)

    for match in UNTIL_YEAR.finditer(text):
        fact("lifecycle_until_year", match.group(0), num=int(match.group(1)), at=match.start())
        summary_only("lifecycle_until_year", match.group(0))
        result.spans.append(match.span())
        _count(stats, "until_year", used=True)

    for index, match in enumerate(CPU_TYPE.finditer(text)):
        result.spans.append(match.span())
        if index == 0:
            fact("cpu_type", match.group(1), at=match.start())
            summary_only("cpu_type", match.group(1))
        _count(stats, "cpu_type", used=index == 0)

    # ---- numeric claims, checked against the table (the table wins)
    claim_units = config["summary"]["claim_units"]
    unit_pattern = "|".join(re.escape(unit) for unit in sorted(claim_units, key=len, reverse=True))
    claim_pattern = re.compile(rf"(?<![\w.$-])({NUM})(?:\s?[–-]\s?({NUM}))?\s?({unit_pattern})(?![\w/])")
    for match in claim_pattern.finditer(text):
        low_text, high_text, unit = match.groups()
        end = match.end()
        qualifier_match = re.match(r"\s?\(([^)]*)\)", text[end:])
        qualifier = qualifier_match.group(1) if qualifier_match else ""
        if not qualifier and text[end:end + 11].lower() == " super mode":
            qualifier = "Super mode"
        raw = text[match.start():end + (qualifier_match.end() if qualifier_match else 0)]
        result.spans.append((match.start(), match.start() + len(raw)))
        is_range = high_text is not None
        low = to_number(low_text)
        high = to_number(high_text) if is_range else None
        key = f"summary_claim_{slugify(unit).replace('-', '_')}"
        # A summary claim is kept with its clause. "30W" may be a PoE budget and "125 W" may be "without dGPU".
        if is_range:
            fact(key, raw, low=low, high=high, unit=unit, at=match.start())
        else:
            fact(key, raw, num=low, unit=unit, at=match.start())

        spec = claim_units[unit]

        def same(table_fact: Fact | None) -> bool:
            if table_fact is None:
                return False
            if is_range:
                return (table_fact.value_min, table_fact.value_max) == (low, high)
            return table_fact.value_num == low

        base_fact = by_key.get(spec.get("base", ""))
        super_fact = by_key.get(spec.get("super", ""))

        # A basis in the summary ("INT8 TOPS (sparse)") is attached only to the table row whose number the
        # summary quotes: the base row or the Super mode row. No matching number: not attached, and flagged.
        if spec.get("states_basis"):
            basis = unit + (f" ({qualifier})" if qualifier.lower() in BASIS_QUALIFIERS else "")
            if "super" in qualifier.lower() and same(super_fact):
                quoted_row = super_fact
            elif same(base_fact):
                quoted_row = base_fact
            elif same(super_fact):
                quoted_row = super_fact
            else:
                quoted_row = None
            if quoted_row is not None:
                fact(f"{quoted_row.canonical_key}_basis_summary", basis, at=match.start())
            else:
                flag("summary_only_fact", f"{spec['base']}_basis_summary",
                     f"The summary line states the basis \"{basis}\" for the figure \"{raw}\". That figure matches "
                     "no row in the table, so the basis is not attached to any row.")
        comparable = bool(spec) and not (spec.get("range_only") and not is_range)
        if not comparable or (base_fact is None and super_fact is None):
            summary_only(key, raw)
            _count(stats, "numeric_claim", used=False)  # no table row to check it against
            continue
        _count(stats, "numeric_claim", used=True)
        says_super = "super" in qualifier.lower()
        if (says_super and same(super_fact)) or (not says_super and same(base_fact)):
            continue  # the summary agrees with the table
        target = (super_fact or base_fact) if says_super else (base_fact or super_fact)
        if not says_super and base_fact and same(super_fact):
            message = (f"The summary line says \"{raw}\". The table lists {_with_unit(base_fact)} in base mode and "
                       f"{_with_unit(super_fact)} in Super mode (p.{base_fact.page}). The summary figure matches the "
                       "Super mode row. The table values are used, each with its mode.")
        else:
            message = (f"The summary line says \"{raw}\". The table lists {_with_unit(target)} "
                       f"(p.{target.page}). The table value is used.")
        flag("summary_vs_table_conflict", target.canonical_key, message)

    # ---- a comparative claim such as "over 4x <product> AI compute"
    for match in COMPARATIVE.finditer(text):
        claim, multiplier, reference = match.group(1), float(match.group(2)), match.group(3)
        result.spans.append(match.span())
        _, family, in_catalog = resolver.resolve(reference)
        own = by_key.get("ai_perf")
        peers = [p for p in products if family and p["by_key"].get("module_family")
                 and p["by_key"]["module_family"].value_raw == family and p["by_key"].get("ai_perf")]
        fact("vendor_claim", claim, at=match.start())
        if in_catalog != "family" or not own or not peers:
            summary_only("vendor_claim", claim)
            _count(stats, "comparative_claim", used=False)
            continue
        _count(stats, "comparative_claim", used=True)
        ratios = [own.value_num / p["by_key"]["ai_perf"].value_num for p in peers]
        if multiplier <= min(ratios):
            continue  # the table supports the claim on the same unit
        listed = "; ".join(f"{p['by_key']['ai_perf'].value_raw} for {p['product_name']}" for p in peers)
        message = (f"The summary line says \"{claim}\". The table lists {own.value_raw} for {name} (p.{own.page}). "
                   f"The {family} tables list {listed}. On the same unit that is {min(ratios):.1f}x to {max(ratios):.1f}x.")
        fp4 = by_key.get("fp4")
        if fp4:
            message += (f" The table also lists an FP4 figure of {fp4.value_raw} for {name}. FP4 TFLOPS and TOPS are different "
                        "units, so the headline figure and the TOPS rows are not on the same unit.")
        flag("vendor_claim_check", "vendor_claim", message)
        if fp4:
            flag("vendor_claim_check", "fp4", message)

    # ---- relationships stated in the summary
    for pattern, relation, stat in ((PIN_COMPATIBLE, "pin_compatible_with", "pin_compatible"),
                                    (BUILT_ON, "built_on", "built_on"), (CARRIER_FOR, "carrier_for", "carrier_for")):
        for match in pattern.finditer(text):
            result.spans.append(match.span())
            for target in [part.strip() for part in match.group(1).split("/")]:
                if target.casefold() in PRONOUNS:
                    # "pin-compatible with it": only the sentence says what "it" is. Keep the whole clause,
                    # mark the link unresolved and flag it. Nothing is resolved by hand.
                    clause = clause_at(text, match.start())
                    result.links.append(make_link(product_id, name, relation, clause, ("", "", "unresolved"), summary_fact))
                    flag("unresolved_reference", relation,
                         f"The summary line says \"{clause}\". The pattern cannot tell which product \"{target}\" "
                         "refers to. The link is kept with no target.")
                    _count(stats, stat, used=False)
                    continue
                resolved = resolver.resolve(target)
                result.links.append(make_link(product_id, name, relation, target, resolved, summary_fact))
                _count(stats, stat, used=resolved[2] != "no")  # a target the catalog cannot name is a miss

    # ---- keywords: keep the whole clause, so "no dGPU support" stays a "no"
    spans = clause_spans(text)
    for key, keyword in config["summary"]["keywords"].items():
        for start, end in spans:
            position = text.find(keyword, start, end)
            if position >= 0:
                clause = text[start:end].strip()
                fact(f"summary_kw_{key}", clause, at=position)
                summary_only(f"summary_kw_{key}", clause)
                result.spans.append((position, position + len(keyword)))
                _count(stats, "keyword", used=True)

    # ---- coverage: a clause that no pattern touched is a miss for the whole approach
    result.clauses_total = len(spans)
    result.clauses_uncovered = sum(
        1 for start, end in spans if not any(s < end and e > start for s, e in result.spans)
    )
    return result
