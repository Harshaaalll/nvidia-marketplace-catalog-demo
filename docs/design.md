# Design (one page)

Decisions are in `docs/decisions.md` (numbers in brackets below). The brief wins any conflict.

## 1. Data model
The pipeline builds one in-memory list of **facts**. Every sheet is written from that list in one run.
A fact is one value from one place in one datasheet:

`product_id, group, attribute_printed, canonical_key, mode, value_raw, value_num, value_min, value_max, unit,
source_file, page, source_type, derivation_rule, context`

- `source_type` is `table`, `summary` or `derived`. A derived fact always has a `derivation_rule`.
- `context` is filled for a value read from the summary: the clause it came from. A `summary_claim_*` value
  means only what its clause says ("30W" in a PoE clause is a PoE budget). The agent never filters, sorts or
  compares on these keys [60].
- `mode` is `base`, `super` or blank. Base and Super values are separate facts with separate keys.
- `value_raw` is the text as printed. It is never changed. Answers quote it.
- A value with no row in the spec table has a blank cell. Blank means "no row in the spec table", never "No".
  The summary may still state it, so the agent returns the summary text with every such answer. It says
  "not stated" only when the summary does not mention it either [53].
- Order is fixed: products sorted by `product_id`, facts by page then row. The run is deterministic.

## 2. Workbook sheets (in this order)
| Sheet | One row per | Columns |
| --- | --- | --- |
| README | line | How to read the workbook, in 10 lines. |
| Products | product (20) | Identity first (`product_id`, `product_name`, `product_type`, `manufacturer`, `platform`, `module_family`, `compute_module`, `lifecycle_status`), then every mapped attribute, core tier first [7]. Units are in the header (`power_max_w`, `power_super_max_w`, `ai_perf_tops`, `ai_perf_basis`, `fp4_tflops`, `op_temp_min_c`, `module_tj_max_c`, `module_ttp_max_c`). A range gives a `_min` and a `_max` column. Then summary columns and the full `summary` text. |
| Sources | product (20) | Same shape as Products. Each cell reads `<file>, p.<n> (table\|summary\|derived)`. |
| Facts | value | The fact fields in section 1. This is the only truth [6]. |
| Attributes | canonical key | `canonical_key`, `printed_names`, `unit`, `type`, `group`, `mode`, `tier` (core \| detail), `why_it_matters`, `products_with_value`, `applies_to`, `comparability_note`. |
| Relationships | link | `from_product_id`, `relation` (`built_on`, `built_on_family`, `same_family_as`, `pin_compatible_with`, `carrier_for`), `target_printed`, `target_product_id`, `target_family`, `target_in_catalog` (yes \| family \| no \| unresolved), source fields, `derivation_rule` [19, 20]. |
| QA_Flags | flag | `flag_type`, `product_id`, `canonical_key`, `message` (neutral, cites the table), `audience` (customer \| sales), source fields [26, 27]. |

Also written: `catalog/products.csv`, `catalog/facts.csv`, and the backup Project CSV.

## 3. Attribute dictionary (`config/attributes.yaml`)
One entry per printed attribute name:

```yaml
"Power Envelope, Super mode":
  key: power_super        # canonical key
  type: range             # number | range | bool | text | list | dimensions
  unit: W
  group: Power
  mode: super
  tier: core
  why: "Decides if the module fits a power budget in Super mode."
```

A printed attribute that is not in the dictionary is kept in Facts with a slug key and flagged
`unmapped_attribute`. A new layout loses no data.

## 4. Normalizer rules (code only)
- Join wrapped cells with a space. Drop table header rows. Keep the page of every row.
- Numbers: remove thousands separators ("1,024" -> 1024). Strip a trailing unit ("600 TOPS" -> 600).
- Ranges: en dash, hyphen and "~" ("7–15 W", "5 ~ 500 Hz") -> `value_min`, `value_max`. A leading minus stays a sign.
- Units: W, V, GB, GB/s, TOPS, TFLOPS, °C (with or without a space), g, mm, Hz, %.
- Booleans: "Yes" -> true. A missing row is never false.
- Lists: split on commas, keep order. Dimensions "a × b × c mm" -> three numbers plus the raw text.
- Text that is a standard ("MIL-STD-810G, Method 516.7") stays text.

## 5. Summary facts [8, 9]
- The full summary paragraph is stored as one fact (`summary_text`, page 1, `source_type = summary`).
- Generic patterns only: `$` amount, `P/N <number>`, `until <year>`, number + unit, "pin-compatible with X",
  "built on X" (X resolved against catalog titles), and a keyword list in config (ECC, functional safety, CPU types).
- No pattern may exist for one product's sentence. The build logs hits and misses per pattern.
- A summary number is compared with the table. The table wins; the difference becomes a QA flag.

## 6. QA flag types
Customer-visible, neutral wording: `summary_vs_table_conflict`, `non_comparable_basis`, `vendor_claim_check`.
Sales-only: `lifecycle_eol`, `variant_not_in_catalog`, `missing_core_spec`, `derived_value`, `unmapped_attribute`,
`summary_only_fact`. The Jetson T4000 `vendor_claim_check` flag sits on the summary claim and `fp4_tflops`,
not on the TOPS row [13].

## 7. Agent rules that live in code (Part II)
- In the demo, the mode is set by which server the client connects to. The customer client connects only to
  the customer server; both servers are never connected in one chat [86].
- Mode comes from `RF_MODE`. Customer mode never offers an EOL product; a lookup by exact name answers with an
  "End of life" label and logs a hand-off [21–25].
- Filters: base-mode power decides; ambient temperature uses device operating temperature only; a missing
  field makes a partial match, never a pass or a fail [14–17].
- Sorting on AI performance follows the comparability rules [10–13].
- Server: `mcp==2.3.0`, `MCPServer` over stdio [46]. Demo clients in order: Claude Desktop, then Claude Code CLI
  on the same server, then a Claude Project with the CSVs (customer mode only) [49].
- Claude Desktop config file. The path depends on how Claude Desktop was installed:
  - Windows Store install (the build machine): `%LOCALAPPDATA%\Claude-Data\<package id>\claude_desktop_config.json`.
    Here `%APPDATA%\Claude\` does not exist.
  - Windows installer from the website: `%APPDATA%\Claude\claude_desktop_config.json`.
  - Safest way to find it: Claude Desktop > Settings > Developer > Edit Config.
  - Server status and logs: Claude Desktop > Settings > Desktop app > Extensions. Each server shows "Running"
    there, and its logs open from the "View logs" button on that screen.
  - Edit the file only when Claude Desktop is fully quit. Back it up first [51].

## 8. Test plan
- `test_extraction.py`: the 44 golden values in `docs/datasheet_notes.md`, value and page. Every table value
  (466) must be found in the text of its cited page of its cited PDF, by one rule for every row.
- `test_catalog.py`: 20 products, unique ids, Products and Sources match cell for cell, ranges and numbers
  parsed, the three EOL products, summary facts, every derived value has a rule, two builds give the same cells in every sheet and the same file bytes
  (workbook dates and zip entry dates are pinned).
- `test_no_llm.py`: no AI library import or AI API call under `src/rf_catalog/`.
- `test_agent_tools.py`: the five demo queries, the two pocket queries, the mode rules, the comparability
  cases, the EOL count line, one JSON line per hand-off.

- `test_demo_docs.py`: the demo documents quote each recorded transcript word for word, and no placeholder
  is left in them. These tests need no PDFs.

## 9. What we will not build
A vector database, a web UI, OCR, any LLM in the pipeline, LLM extraction of free text, or per-vendor layout
profiles. The last two are in the README as "proposed for next customers, not built" [38, 39].
