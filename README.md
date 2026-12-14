# NVIDIA Marketplace catalog and demo agent

A pre-sales demo built on 20 product datasheets: a pipeline that makes a sourced catalog, and an agent that
answers from it.

- **Part I:** a Python pipeline turns 20 datasheet PDFs into one Excel catalog, in one run, with **no LLM**.
  Every value records its datasheet file, its page and how it was read.
- **Part II:** a demo agent answers product questions from that catalog. Code filters, compares and ranks.
  The model only explains. Customer mode and Sales mode are enforced in code.

The catalog is here: [`catalog/nvidia_marketplace_catalog.xlsx`](catalog/nvidia_marketplace_catalog.xlsx).

## Demo

- [`demo/demo_pack.md`](demo/demo_pack.md): the Demo Pack for the Sales rep, to read before the call.
- [`demo/demo_queries.md`](demo/demo_queries.md): the 5 demo queries, 2 pocket queries and the Sales run of
  query 3, each with its recorded answer.
- [`demo/transcripts/`](demo/transcripts/): the answers as recorded in Claude Desktop on 12 December 2026.

All numbers in this README come from the build log, the tests or the recorded transcripts. Nothing is
estimated.

| Measured on the committed build | |
| --- | --- |
| PDFs read | 20 (25 pages) |
| Products | 20: 12 system-on-modules, 5 edge systems, 2 developer kits, 1 board kit |
| Facts (one row per value) | 652: 466 from tables, 91 from summaries, 95 derived |
| Printed attribute names | 77, all mapped. 0 unmapped, 0 unparsed values, 0 duplicate rows, 0 malformed rows |
| Products sheet | 20 rows, 95 columns. 645 of 1,900 cells are filled |
| QA flags | 89: 10 for customers, 79 for Sales |
| Tests | 169 pass |

---

## 1. How to run it

You need Python 3.11 or newer (built and tested on 3.12.10) and the 20 PDFs in `data/datasheets/`.
The PDFs are not in the repo.

PowerShell (Windows):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .

# Build the whole catalog in one run
.\.venv\Scripts\python.exe -m rf_catalog build --pdf-dir data/datasheets --out catalog/nvidia_marketplace_catalog.xlsx

# Run the tests
.\.venv\Scripts\python.exe -m pytest -q
```

bash (macOS, Linux):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install --no-deps -e .
.venv/bin/python -m rf_catalog build --pdf-dir data/datasheets --out catalog/nvidia_marketplace_catalog.xlsx
.venv/bin/python -m pytest -q
```

The build writes four files and prints a summary (counts, pattern hits and misses, QA flags by type):

- `catalog/nvidia_marketplace_catalog.xlsx`: the catalog
- `catalog/products.csv` and `catalog/facts.csv`: the same data as CSV
- `agent/backup_project/products_customer.csv`: a customer-safe copy for the backup agent

The run is deterministic. Two builds give the same cells in every sheet and the same file bytes.
The workbook dates and the zip entry dates are pinned, and a test checks both.

Dependencies are pinned in `requirements.txt`: `pdfplumber`, `openpyxl`, `PyYAML`, `mcp`, `pytest`.
The pipeline itself uses only the first three. There is no pandas.

---

## 2. End-to-end workflow

The diagram shows the path from the 20 PDFs through the pipeline to the Excel catalog, and from the catalog to the demo agent.

```mermaid
flowchart TD
    A["20 datasheet PDFs<br/>25 pages"]:::input
    subgraph P["Part I - Pipeline: code and config only, no LLM"]
        direction LR
        B["Extract<br/>title, summary,<br/>table rows + page"]:::code
        C["Normalize<br/>77 attribute names to<br/>keys, units, types"]:::code
        D["Summary patterns<br/>each value keeps<br/>its clause"]:::code
        E["Fact list<br/>652 values, each with<br/>file + page"]:::data
        G["QA checks<br/>89 flags"]:::flag
        B --> C --> E
        B --> D --> E
        E --> G
    end
    H["Excel catalog<br/>7 sheets + CSV exports"]:::output
    subgraph Q["Part II - Demo agent: code decides, the model explains"]
        direction LR
        J["Catalog API<br/>filter, compare, rank<br/>mode rules in code"]:::code
        K["MCP server<br/>5 tools"]:::code
        L["Claude Desktop<br/>customer or Sales server"]:::agent
        M["Follow-up log<br/>local file"]:::data
        J --> K --> L
        J --> M
    end
    A --> P
    P --> H
    H --> Q
    classDef input fill:#dbeafe,stroke:#1d4ed8,color:#0f172a
    classDef code fill:#f1f5f9,stroke:#475569,color:#0f172a
    classDef data fill:#fef3c7,stroke:#b45309,color:#0f172a
    classDef flag fill:#fee2e2,stroke:#b91c1c,color:#0f172a
    classDef output fill:#dcfce7,stroke:#15803d,color:#0f172a
    classDef agent fill:#ede9fe,stroke:#6d28d9,color:#0f172a
```

A test (`tests/test_no_llm.py`) scans every import under `src/rf_catalog/`. It fails if an AI library or an AI
API host appears.

---

## 3. Which information matters, and why

The catalog keeps every printed attribute (77). It marks 22 keys as **core**: the ones the demo queries
filter, rank or recommend on. The Attributes sheet gives the reason for each. The main ones:

| Field | Why it matters to a buyer or an applications engineer |
| --- | --- |
| Product type, module family, compute module | A customer must not buy a kit when they need a module. A system's specs are not its module's specs. |
| Lifecycle status | An end-of-life product must not be recommended to a customer. |
| Power envelope (base and Super mode) | Decides if a module fits a power budget. The two modes differ. |
| AI performance (TOPS), its basis, FP4 TFLOPS | The headline number. It is comparable only on the same basis and unit. |
| Memory | Decides which models fit. It also shows which module variant a system uses. |
| Cooling, operating temperature and its condition | "Fanless at -20 °C" is a common hard requirement. The condition changes the answer. |
| Cellular, Wi-Fi/Bluetooth, PoE | Common yes/no filters for remote sites and cameras. |
| Form factor | Decides which carrier boards a module fits. |

---

## 4. The catalog format, and why

The diagram shows six sheets of the workbook and how they relate.

```mermaid
flowchart TD
    F["Facts<br/>652 values, one per row<br/>file, page, source type"]:::data
    P["Products<br/>20 rows x 95 columns<br/>for filtering and comparing"]:::output
    S["Sources<br/>same grid as Products<br/>file and page in every cell"]:::output
    Q["QA_Flags<br/>89 notes<br/>10 for customers, 79 for Sales"]:::flag
    A["Attributes<br/>meaning, unit and tier<br/>of every key"]:::code
    R["Relationships<br/>23 links<br/>system to module"]:::code
    F --> P
    F --> S
    F --> Q
    F --> R
    A -.-> P
    P -. "same cell, same place" .- S
    classDef code fill:#f1f5f9,stroke:#475569,color:#0f172a
    classDef data fill:#fef3c7,stroke:#b45309,color:#0f172a
    classDef flag fill:#fee2e2,stroke:#b91c1c,color:#0f172a
    classDef output fill:#dcfce7,stroke:#15803d,color:#0f172a
```

One workbook, seven sheets.

| Sheet | One row per | What it holds |
| --- | --- | --- |
| README | line | How to read the workbook. |
| Products | product (20) | The wide table for filtering and comparing. 95 columns. |
| Sources | product (20) | The same grid as Products. Each cell reads `<file>, p.<page> (table / summary / derived)`. |
| Facts | value (652) | Every value as printed and as numbers, with file, page, source type, rule and context. |
| Attributes | key (89) | Meaning, unit, type, mode, tier, coverage and a comparability note for every key. |
| Relationships | link (23) | System to module, kit to family, with a source for each link. |
| QA_Flags | flag (89) | Conflicts, gaps and notes, each with an audience: customer or sales. |

The choices behind it:

1. **Facts are the only truth.** The pipeline builds one list of facts. Products and Sources are two pivots of
   that list, so they cannot drift apart. A test checks them cell for cell.
2. **A source on every value.** Each fact has `source_file`, `page` and `source_type`. A derived value also
   records the rule that produced it. The Sources sheet lets a person check any Products cell in seconds.
3. **Units are in the column names** (`power_max_w`, `op_temp_min_c`, `ai_perf_tops`). A range becomes a `_min`
   and a `_max` column. The text as printed stays in Facts (`value_raw`) and is never changed.
4. **Base mode and Super mode are separate columns** (`power_max_w` and `power_super_max_w`). A filter on a
   power budget tests base mode. The Super mode value is shown next to it.
5. **The basis of an AI performance figure is stored**, from the table (`ai_perf_basis`) or from the summary
   (`ai_perf_basis_summary`, only when the summary quotes the same number as the table row). A basis has two
   parts: precision (INT8, FP4) and sparsity (sparse, dense). Of the 15 products with a TOPS row, 2 state the
   basis in the table, 4 only in the summary and 9 nowhere.
6. **Three temperatures stay separate:** device operating temperature, module junction temperature and module
   TTP temperature.
7. **A blank cell means "no row in the spec table".** It never means "No". The summary may still state the
   value, so the summary text is a column and the agent returns it with every such answer.
8. **A value read from a summary keeps its clause** (`context` in Facts). "30W" in the Aetina summary sits in the
   clause "1x GbE + 2x GbE PoE PSE (802.3af, 30W total)": it is a PoE budget, not the product's power.
   Summary claims are never Products columns and the agent never filters, sorts or compares on them.
9. **The table wins over the summary.** The 4 conflicts found are in QA_Flags.
10. **Never invent a value.** A system's specs come from its own datasheet. Module specs are never copied in.
11. **Flags have an audience.** Customers see three types, in neutral words that cite the table. Sales sees all.

---

## 5. Where extraction fell short

The pie chart shows how many of the 134 summary clauses a pattern touched, and how many no pattern touched.

```mermaid
pie showData title 134 summary clauses
    "Read by a pattern" : 61
    "Not read by any pattern" : 73
```

Table extraction: 466 table values were read. None failed to parse, and all 77 attribute names were mapped.
Two automatic checks run in the tests:

- **466 of 466 table values are found in the text of their cited page.** A test opens each cited PDF page, joins
  wrapped lines, collapses spaces and looks for the value as printed. One rule covers every row. This proves the
  value is on that page. It does not prove the row: 145 of the values are 3 characters or shorter ("Yes", "2").
- **44 reference values** from the datasheet notes are compared with the catalog: product, attribute, value,
  file and page. This is the check on the row.

A third check ran outside the repo during review, with a second PDF text tool (pdftotext, not the pipeline's
pdfplumber): all 466 table rows (spec type, attribute and value together) matched a row on their cited page,
and no PDF table row was missing from the catalog.

The summary paragraph is where it falls short. The patterns are generic by rule: none may exist for one
product's sentence. The patterns name no product, but they were written after reading these 20 summaries, so
they fit this vendor's writing style and will find less on a new vendor.

| Shortfall | Measured |
| --- | --- |
| Summary clauses that no pattern touched | 73 of 134 |
| Numeric claims that could not be checked against a table row | 4 of 35 |
| Part numbers the pattern could not assign to a product | 1 of 2 |
| "pin-compatible with ..." links that could not be resolved | 1 of 2 |
| Summary-vs-table conflicts found in review that the pipeline missed | 2 |

- **The two missed conflicts.** Seeed reComputer Industrial J2012: the summary says "2x RJ45 (PoE opt)" and the
  table says PoE Port Count 1. IGX Thor Developer Kit Mini: the summary says "5GbE RJ45". No pattern reads
  either clause.
- **One unresolved reference.** The IGX T5000 summary says "a separate SKU from Jetson T5000 (P/N
  900-13834-0080-001) but form-factor and pin-compatible with it". A pattern cannot tell what "it" is. The link
  is kept as `unresolved`, with the full clause, and flagged. It is not resolved by hand.
- **Part numbers depend on position.** The first part number in a summary is stored as the product's own. In
  the same IGX T5000 sentence, the second one belongs to another product. It is kept in Facts only.
- **Summary values with no table row stay out of Products.** Example: the IGX Thor Developer Kit Mini summary
  says "Wi-Fi 6E", and its table has no Wi-Fi row. The Products cell is blank. The agent covers this at answer
  time (section 8), but a person reading only the Products sheet will not see it.
- **15 of 20 products have no Lifecycle Status row.** They are treated as available and flagged for a check.

### What would break with a different layout

The extractor assumes what these 20 PDFs share:

- text PDFs (no scans, no OCR);
- one table per page with three columns: spec group, attribute, value;
- the product title as the first text line of page 1;
- a summary paragraph above a "Specifications" heading;
- one product per datasheet.

These would break or degrade it: tables with one column per product variant, merged or nested cells, values
in footnotes, units printed in the header instead of the cell, scanned pages, and a family datasheet that
covers several products.

What would still hold: an attribute name that is not in the dictionary is not lost. It is kept in Facts
as text and flagged `unmapped_attribute`. A page with no table is flagged `no_table_on_page`. The fact model,
the sources, the flags and the agent do not depend on the layout.

### Where an LLM would have helped

- Reading the free text of the summaries: the 73 untouched clauses, and conflicts such as "2x RJ45 (PoE opt)".
- Resolving references: what "it" is, and which product a second part number belongs to.
- Mapping new attribute names to the dictionary when a new vendor uses different words.
- Describing a new table layout so that code can read it.

None of this is in the build. Section 9 says how I would add it without giving up the source on every value.

---

## 6. What I noticed when reviewing the catalog

The pie chart shows where the 15 products with a TOPS row state the basis of that figure.

```mermaid
pie showData title Where the 15 TOPS figures state their basis
    "In the spec table" : 2
    "Only in the summary" : 4
    "Nowhere" : 9
```

1. **Headline figures are often Super mode figures.** All 4 summary-vs-table conflicts are a summary quoting a
   Super mode number without saying so, or next to a base-mode table row: Jetson Orin Nano 8GB (power, memory
   bandwidth), Jetson Orin NX 16GB (power), AIB-MN33-S1 (117 TOPS against 70 TOPS in base mode).
2. **TOPS figures are not all like for like.** One table says "sparse", one says "dense", and 9 of 15 products
   state no basis. The agent ranks only when no stated part of the basis differs, and it says what each
   datasheet states.
3. **One headline claim uses a different unit from the table rows.** The Jetson T4000 summary says "over 4x AGX
   Orin AI compute". On the tables' TOPS rows the ratio is 2.2x to 3.0x across the three AGX Orin modules. The
   table also lists an FP4 figure, and FP4 TFLOPS and TOPS are different units. The flag states this in neutral
   words. It does not say the claim is wrong.
4. **Two partner systems use a module variant that has no datasheet here.** AIB-MN33-S1 names "Jetson Orin NX
   8GB"; the catalog has the 16GB module. EAC-2100 lists 8 GB of memory; the catalog's Xavier NX module has
   16 GB. The agent never quotes the sibling module's numbers as the system's.
5. **A number from a summary means only what its clause says.** "30W" is a PoE budget (the same product's table
   lists 78 W Max Power Consumption). "125 W" for the IGX Orin 700 is "without dGPU". This is why Facts has a
   `context` column.
6. **The Products sheet is sparse.** 645 of 1,900 cells are filled, because modules and edge systems share few
   attributes. 5 of the 77 printed attributes appear in only one datasheet.
7. **The manufacturer is derived for 15 products.** NVIDIA datasheets have no Manufacturer row. The value comes
   from a rule, and the rule is recorded and flagged.

### What I would change about the structure

- **Store the basis as two columns** (precision and sparsity) instead of one text column. The code already
  compares it by parts.
- **Add a variant level under a product.** Memory size and module variant decide most of the gaps in item 4.
- **Give summary claims their own sheet**, with the clause and a "reviewed by" column. A reviewed claim could
  then be promoted into Products with `source_type = summary`.
- **Make lifecycle a required field** with an explicit "unknown", fed from the prospect's own product system.
  A datasheet is the wrong place to learn that a product is end of life.
- **Add one view per product type** next to the wide Products sheet, so a reader sees only the columns that
  apply.
- **Keep price, stock and part numbers out of the datasheet catalog.** They belong in a separate commercial
  table from the prospect's ERP. Today one list price and one part number sit in summaries.

---

## 7. Tests

`pytest -q` runs 169 tests in five files:

| File | What it checks |
| --- | --- |
| `tests/test_extraction.py` | 44 reference values, value and page. Every table value (466) is found on its cited PDF page |
| `tests/test_catalog.py` | Shape, sources on every value, modes, blanks, summary facts, flags, relationships, two builds identical |
| `tests/test_no_llm.py` | No AI library import and no AI API host under `src/rf_catalog/` |
| `tests/test_agent_tools.py` | The five demo queries, two pocket queries, mode rules, comparability, follow-up log, server start |
| `tests/test_demo_docs.py` | The demo documents quote the recorded answers word for word: every line and every table cell |

Most tests build the catalog from the PDFs first. They skip when `data/datasheets/` does not hold the 20 files.
The 21 tests in `tests/test_demo_docs.py` need no PDFs.

---

## 8. The demo agent

**Design rule: code decides, the model explains.** The model never filters or ranks from memory. It calls
tools, and each tool result carries the file, page and source type of every value.

The diagram shows one customer question (demo query 3) going from Claude Desktop to the catalog tools and back.

```mermaid
sequenceDiagram
    participant U as Customer
    participant C as Claude Desktop
    participant T as Catalog tools
    participant X as Excel catalog
    U->>C: Fanless system at -20 C with PoE and 5G?
    C->>T: search_products with 4 requirements
    T->>X: read values and sources
    X-->>T: values, each with file and page
    T-->>C: match, partial match, excluded, EOL count
    C-->>U: answer with a source on every line
```

| Tool | What it does |
| --- | --- |
| `list_attributes` | The fields that can be filtered, with meaning, unit and coverage |
| `search_products` | Exact filters. Returns matches, partial matches and excluded products, each with the sourced value that failed |
| `get_product` | One product's values, each with its page |
| `compare_products` | Two or more products, field by field: same, different, and not compared (a blank side) |
| `request_followup` | Adds one line to a local log file for a question the datasheets cannot answer (price, stock, lead time). Sends nothing |

Rules that live in code (`agent/catalog_api.py`), not in the prompt:

- **Modes.** The mode comes from the `RF_MODE` environment variable when the server starts. It is not a tool
  argument, so the model cannot change it. In the demo, the mode is set by which server the client connects
  to. The customer client connects only to the customer server, so the model never has a Sales tool to pick.
  Customer mode never lists an end-of-life product: it returns a count only ("1 end-of-life product not
  shown"). Sales mode lists them, labelled EOL.

  The diagram shows the same question (demo query 3) on the two servers, as recorded.

  ```mermaid
  flowchart LR
      Q["Same question:<br/>fanless, -20 C, PoE, 5G"]:::input
      CS["Customer server<br/>RF_MODE = customer"]:::code
      SS["Sales server<br/>RF_MODE = sales"]:::code
      CA["EAC-2100<br/>1 end-of-life product not shown"]:::output
      SA["EAC-2100 and J2012<br/>J2012 labelled EOL"]:::flag
      Q --> CS --> CA
      Q --> SS --> SA
      classDef input fill:#dbeafe,stroke:#1d4ed8,color:#0f172a
      classDef code fill:#f1f5f9,stroke:#475569,color:#0f172a
      classDef flag fill:#fee2e2,stroke:#b91c1c,color:#0f172a
      classDef output fill:#dcfce7,stroke:#15803d,color:#0f172a
  ```
- **A missing value never passes or fails a filter.** The product becomes a partial match, and a partial
  match is never a recommendation.
- **"Not stated" means not in the table and not in the summary.** When a field has no table row, the tool says
  so and returns the summary text with its source.
- **Power budgets test base mode.** The Super mode value is shown next to it and flagged when it is over.
- **Ambient temperature uses device operating temperature only**, and the printed condition travels with it.
- **AI performance is ranked only when it is comparable.** TOPS and FP4 TFLOPS are never ranked against each
  other. Two bases are compared by their parts, never as text.
- **An end-of-life product asked for by name** is answered with a clear label and a hand-off is logged. The
  agent never names a replacement, because no datasheet states one.

### Connect it to Claude Desktop

1. `agent/claude_desktop_config.example.json` has one entry per mode. Copy **only the entry for the mode you
   want** into your Claude Desktop config and replace the placeholder paths: `nvidia-catalog-customer` for a
   customer chat, `nvidia-catalog-sales` for a Sales chat. Never connect both in a demo chat. On the build
   used here, "Edit Config" is under Claude Desktop > Settings > Desktop app > Extensions. Older builds have
   it under Settings > Developer. Quit Claude Desktop fully before you edit the file, and back it up first.
2. Start Claude Desktop. The server shows "Running" under Settings > Desktop app > Extensions.
3. Create a Project and paste `agent/system_prompt.md` into its instructions.
4. To change mode, quit Claude Desktop, swap the entry and start it again. Both servers expose the same tool
   names, so as a second check every tool description starts with "Mode: customer." or "Mode: sales.", and
   every tool result names its mode.

Manual check of the server (it waits for a client on stdin):

```powershell
$env:RF_MODE = "customer"; .\.venv\Scripts\python.exe -m agent.mcp_server
```

Hand-offs are appended to `logs/followups.jsonl`, one JSON line each. `logs/followups.sample.jsonl` shows the
format. The raw tool output for the demo queries is in `demo/tool_outputs.md`.

**Backup.** `agent/backup_project/` holds a customer-safe CSV and a prompt for a Claude Project without tools.
It is prepared, not tested. It has no code-enforced rules and no follow-up log.

### Where the agent falls short

- **It has hand-written rules tuned on this catalog.** They are in `agent/catalog_api.py`: `SUMMARY_TERMS` (the
  keywords that tie a summary clause to a field), `SUMMARY_NOT_ABOUT`, `RELATED_TABLE_FIELDS` and
  `CONDITIONAL_RULES`. A new catalog needs new ones. They do not transfer.
- **Summary mentions are found by keyword.** A clause the list misses is not quoted for that field. It is still
  in the summary text that the answer carries.
- **The model words the answer.** The tools return facts and flags. The prompt asks for a source on every line,
  but the wording is not checked by code.
- **The mode is a server setting, not a signed-in user.** Whoever starts the customer server gets customer
  mode. There is no login. And Claude Desktop is not the prospect's website: the demo runs on a laptop.
- **The client's settings can change the agent's voice.** In the first transcripts (12 December 2026) the
  answers criticised the customer and added advice, because the client's personal instructions and account
  memory reached the project. Fixed by separating project memory, clearing personal instructions and adding
  voice and length rules to the prompt. The facts and sources were right in those answers; the voice was not.
- **The client blocked `request_followup`** until its description said exactly what it does: it adds one line
  to a local file and sends nothing. Before that fix, the price query wrote no log line.

---

## 9. Automation plan: proposed, not built

Nothing in this diagram is built: it shows the proposed steps for a new customer's datasheets.

```mermaid
flowchart LR
    subgraph PR["Proposed, not built"]
        direction LR
        A["New customer<br/>datasheets"]:::input
        B["LLM drafts<br/>layout profile and<br/>attribute mappings"]:::agent
        C["Person approves<br/>the config change"]:::human
        D["Code extracts<br/>the values"]:::code
        E{"Value found word for word<br/>on its cited page?"}:::data
        F["Catalog"]:::output
        G["Rejected<br/>and flagged"]:::flag
        H["Person checks<br/>a sampled golden set"]:::human
        A --> B --> C --> D --> E
        E -- yes --> F
        E -- no --> G
        F --> H
    end
    classDef input fill:#dbeafe,stroke:#1d4ed8,color:#0f172a
    classDef code fill:#f1f5f9,stroke:#475569,color:#0f172a
    classDef data fill:#fef3c7,stroke:#b45309,color:#0f172a
    classDef flag fill:#fee2e2,stroke:#b91c1c,color:#0f172a
    classDef output fill:#dcfce7,stroke:#15803d,color:#0f172a
    classDef agent fill:#ede9fe,stroke:#6d28d9,color:#0f172a
    classDef human fill:#ffedd5,stroke:#c2410c,color:#0f172a
```

**Nothing in this section is built.** This build has no LLM in ingestion. This is how I would scale the work
to many companies, and it is a proposal.

The steps that cost the most time here were per-customer: learning the layout, mapping attribute names, and
reviewing the catalog. The plan keeps the rule "every value is found on its cited page".

1. **An LLM drafts, code extracts.** For a new customer, an LLM reads a few datasheets and drafts a layout
   profile and the attribute mappings as a config diff. It writes config, never values.
2. **A person approves the diff.** The dictionary is shared across customers, so each new customer adds less.
3. **Code extracts the values**, as it does today.
4. **A gate rejects any value that is not found word for word on its cited page.** This is the check that makes
   an LLM safe to use near the data.
5. **A golden set is sampled automatically** from the new catalog, so a person can check it in about ten
   minutes instead of reading every sheet.
6. **Later, and only behind the same gate:** LLM extraction of summary free text, such as the 73 untouched
   clauses, and resolving references such as "pin-compatible with it". A person approves each new claim.

It is not hands-off. A person approves the mapping and samples the result for every customer.

---

## 10. Repo layout

```
config/attributes.yaml          attribute dictionary: printed name -> key, type, unit, mode, tier, why
src/rf_catalog/                 the pipeline (no LLM)
  extract.py                    PDF -> title, summary, table rows with page
  normalize.py                  numbers, ranges, units, column names
  basis.py                      precision and sparsity of an AI performance basis
  summary_facts.py              generic patterns over the summary paragraph
  classify.py, relationships.py derived identity, links between products
  qa.py                         QA flags
  pipeline.py, write_excel.py   the run, the workbook and the CSV exports
  __main__.py                   the command line
agent/
  catalog_api.py                search, get, compare, attributes, follow-up log, mode rules
  mcp_server.py                 MCP stdio server with 5 tools
  system_prompt.md              agent instructions (with tools)
  claude_desktop_config.example.json
  backup_project/               CSV and prompt for a Claude Project without tools
catalog/                        the built catalog (xlsx and CSV)
tests/                          pytest
demo/demo_pack.md               the Demo Pack for the Sales rep
demo/demo_queries.md            the demo queries with their recorded answers
demo/loom_scripts.md            outlines for the two recordings
demo/transcripts/               the answers as recorded in Claude Desktop
demo/tool_outputs.md            raw tool output for the demo queries
docs/                           requirements, datasheet notes, design, decisions, demo plan
logs/followups.sample.jsonl     example hand-off lines
```

Design decisions are numbered in `docs/decisions.md`. The one-page design is `docs/design.md`.
