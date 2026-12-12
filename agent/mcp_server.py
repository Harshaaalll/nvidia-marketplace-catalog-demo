"""MCP stdio server that exposes the catalog API as tools. Built on mcp 2.x (MCPServer).

The mode (customer | sales) comes from the RF_MODE environment variable when the server starts.
It is not a tool argument, so the model cannot change it.
Never print to stdout here: on stdio the protocol owns stdout. Logs go to stderr.
"""
from __future__ import annotations

import inspect
import logging
import os
import sys
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from agent.catalog_api import MODES, CatalogAPI, CatalogError

REPO_ROOT = Path(__file__).resolve().parents[1]
logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("nvidia-marketplace-catalog")

MODE = os.environ.get("RF_MODE", "customer").strip().lower()
if MODE not in MODES:  # fail at start, not at the first tool call
    log.error("RF_MODE must be one of %s, got %r. The server did not start.", MODES, MODE)
    raise SystemExit(2)
CATALOG_DIR = Path(os.environ.get("RF_CATALOG_DIR", REPO_ROOT / "catalog"))
LOG_DIR = Path(os.environ.get("RF_LOG_DIR", REPO_ROOT / "logs"))

# Two servers (customer and sales) expose the same tool names. The mode is written into the server
# instructions and into every tool description, so a client that shows both can tell them apart.
MODE_LINE = f"Mode: {MODE}."
MODE_RULE = {
    "customer": "End-of-life products are never listed by this server. Only a count is returned.",
    "sales": "End-of-life products are listed by this server, labelled EOL. For internal Sales use only.",
}[MODE]

mcp = MCPServer(
    "nvidia-marketplace-catalog",
    version="0.1.0",
    instructions=(
        f"{MODE_LINE} NVIDIA Marketplace product catalog. {MODE_RULE} Every product fact must come from these "
        "tools. Each value carries its datasheet file, page and source type. A blank value is 'not in the spec "
        "table', never 'No'."
    ),
)
_api: CatalogAPI | None = None


def _tool(function):
    """Register a tool. Its description is the docstring with the mode on the first line."""
    return mcp.tool(description=f"{MODE_LINE} {MODE_RULE}\n\n{inspect.cleandoc(function.__doc__)}")(function)


def api() -> CatalogAPI:
    global _api
    if _api is None:
        _api = CatalogAPI(CATALOG_DIR, mode=MODE, log_dir=LOG_DIR)
        log.info("catalog loaded from %s in %s mode: %d products", CATALOG_DIR, MODE, len(_api.products))
    return _api


def _run(function, *args, **kwargs) -> dict:
    try:
        return function(*args, **kwargs)
    except CatalogError as error:
        raise ToolError(str(error)) from error


@_tool
def list_attributes(tier: str = "core") -> dict:
    """List the catalog fields you can filter, sort and compare on, with meaning, unit and coverage.

    Call this first to map words such as "fanless", "-20 °C", "PoE" or "5G" to field names.
    tier: "core" (fields used to select products) or "all".
    Units are in the field names (power_max_w, op_temp_min_c, ai_perf_tops). Booleans are printed as "Yes".
    """
    return _run(api().list_attributes, tier)


@_tool
def search_products(requirements: list[dict], product_type: str | None = None,
                    sort_by: str | list[str] | None = None, limit: int = 5,
                    sort_order: str = "desc") -> dict:
    """Filter products by exact requirements. Returns matches, partial matches and excluded products.

    requirements: a list of {"field": <field name>, "op": <operator>, "value": <value>}.
      Operators: eq, ne, lt, lte, gt, gte, contains, in, stated.
      Example: [{"field": "cooling", "op": "eq", "value": "Fanless"},
                {"field": "op_temp_min_c", "op": "lte", "value": -20},
                {"field": "poe", "op": "eq", "value": "Yes"}]
    product_type: "System-on-Module", "Developer Kit", "Board Kit" or "Edge System" (optional).
    sort_by: one number field. The result says if the ranking is comparable and gives caveats.
    sort_order: "desc" = highest first (default). "asc" = lowest first, for "least power" or "lightest".
      The rows shown are cut by `limit` after sorting, so pick the order the question asks for.
      If you pass two fields on different units (TOPS and FP4 TFLOPS), no ranking is made.
      A basis is compared by its parts: precision (INT8, FP4) and sparsity (sparse, dense). The ranking is
      refused only when both sides state a part and it differs.

    Rules the tool applies:
    - A field that is not in the spec table never passes or fails. The product becomes a partial match.
    - A figure that only the summary states (summary_claim_*) is never a filter, a sort key or a compare field.
    - A power budget is tested on base mode. The Super mode value is returned next to it and flagged.
    - Ambient temperature uses op_temp_min_c / op_temp_max_c only. Module junction and TTP limits are other fields.
    - In customer mode, end-of-life products are never listed. Only a count is returned.
    - Each excluded product has failed_checks: the value that failed, with its page and source type. Cite it.
    - A value with source_type "derived" carries the rule that produced it. Say it is derived.
    - A yes/no field (poe) takes "Yes" or true. A text field (cellular) takes its printed value, e.g. "5G".
      The operator "in" takes a list. A wrong type returns an error, never an empty result.
    """
    return _run(api().search_products, requirements, product_type, sort_by, limit, None, sort_order)


@_tool
def get_product(name: str, fields: list[str] | None = None) -> dict:
    """Get one product's values, each with its page and source type (table, summary or derived).

    name: the product name, for example "Jetson Orin Nano 8GB" or "EAC-2100".
    fields: optional list of field names. Use it to check one thing, for example ["wifi_bluetooth"].
    A field without a table row comes back under not_in_spec_table, with status:
      "not_in_spec_table" = the summary line mentions it (quoted, source: summary, p.1);
      "not_stated"        = not in the table and not in the summary. Never report this as "No".
    The product's summary paragraph is always included with its source.
    """
    return _run(api().get_product, name, fields)


@_tool
def compare_products(names: list[str], fields: list[str] | None = None) -> dict:
    """Compare two or more products field by field, with a page and source type for every value.

    Returns the fields that are the same, the fields that differ, and a comparability note for AI performance.
    A field with a blank side is listed under not_compared: it is not a difference and it never means "No".
    A value with source_type "derived" carries the rule that produced it. Say it is derived.
    """
    return _run(api().compare_products, names, fields)


@_tool
def request_followup(question: str, requirements: dict | None = None, reason: str = "not_in_datasheet",
                     contact: str | None = None) -> dict:
    """Add one line to a local log file (logs/followups.jsonl) on this machine. Nothing is sent anywhere.

    This tool only appends one JSON line to that file. It makes no network call and sends no email or message.
    The Sales team reads the file later.
    Use it when the user asks for price, stock, lead time, roadmap, or anything the catalog does not state.

    question: the user's question, in one sentence.
    reason: pricing_availability | replacement_wanted | eol_request | not_in_datasheet | out_of_scope.
    requirements: what the user needs, as a short dict (product, quantity, constraints).
    contact: text the user typed in this chat for a reply, stored in the same local line. Leave it out if
      they gave none.
    The result has a "say" line. Use it: "I have logged this for Sales to follow up."
    """
    return _run(api().request_followup, question, requirements, reason, contact)


if __name__ == "__main__":
    log.info("starting in %s mode", MODE)
    mcp.run(transport="stdio")
