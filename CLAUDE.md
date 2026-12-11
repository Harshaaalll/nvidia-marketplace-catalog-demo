# Project: Rapidflare FDE take-home (NVIDIA Marketplace pre-sales demo)

## What this repo is
A take-home for a Forward Deployed Engineer (FDE) role at Rapidflare. Rapidflare sells AI agents that answer
technical product questions for electronics companies, grounded in the customer's own datasheets
("a source on every line"). The prospect is "NVIDIA Marketplace", which sells NVIDIA Jetson / IGX modules and
partner edge systems built on them. We have 20 datasheet PDFs.

Deliverables:
1. A Python ingestion pipeline: 20 PDFs in, ONE Excel catalog out, in a single run, with NO LLM.
2. A demo agent: Claude Desktop + a local MCP tool server over the catalog (primary), and a Claude Project
   with the catalog CSVs uploaded (backup).
3. Demo assets: 5 demo queries with answers, a Demo Pack draft (Markdown, pasted into a Google Doc by Harshal),
   a README, and two Loom scripts.

Source of truth for requirements: `docs/brief_original.md` (the brief, pasted by Harshal), then
`docs/requirements.md` (checklist). If they disagree, the original brief wins.

## Hard rules (never break these)
1. NO LLM or AI model between PDFs in and Excel out. No openai / anthropic / google-genai / transformers /
   embeddings / OCR-model imports or API calls anywhere under `src/rf_catalog/`. A test enforces this.
2. Every value in the catalog records its source: `source_file` + `page` + `source_type`
   (`table` | `summary` | `derived`). A derived value also records the rule that produced it.
3. One command builds the whole Excel in a single run, and the run is deterministic (stable row and column order).
4. Never invent a value. A spec row that is not in a datasheet is blank and reads "not stated". Never "No".
5. When the summary paragraph and the table disagree, the table wins and the conflict goes to `QA_Flags`.
6. Base mode and Super mode values live in separate fields. The AI-performance basis (INT8 sparse / INT8 dense /
   FP4 / not stated) is stored. Module junction temp, module TTP temp and device operating temp stay separate.
7. Never commit: the datasheet PDFs (`data/datasheets/`), `.env`, API keys, the private take-home link, or any
   code or data from Harshal's employer.
8. Customer vs Sales mode is enforced in code (the catalog API), never only in a prompt.
9. Plain, simple English in every document. Short sentences. Units always.

## Layout (target)
```
config/attributes.yaml        # raw attribute name -> canonical key, unit, type, group, mode, notes
src/rf_catalog/               # the pipeline (no LLM): extract, normalize, summary_facts, classify,
                              # relationships, qa, write_excel, __main__ (CLI)
agent/catalog_api.py          # pure functions over the catalog: search, get, compare, attributes, modes
agent/mcp_server.py           # MCP stdio server exposing the catalog API as tools
agent/system_prompt.md        # Rapidflare-style agent instructions (primary, with tools)
agent/backup_project/         # products.csv, facts.csv, system_prompt_backup.md (Claude Project backup)
agent/claude_desktop_config.example.json
catalog/nvidia_marketplace_catalog.xlsx   # COMMITTED output
catalog/products.csv, catalog/facts.csv   # COMMITTED exports
tests/                        # pytest: extraction goldens, catalog shape, no-LLM guard, agent tools, modes
demo/                         # demo_queries.md, demo_pack.md, loom_scripts.md
docs/                         # brief_original.md, requirements.md, datasheet_notes.md, demo_plan.md, decisions.md, design.md
logs/                         # followups.jsonl (gitignored), followups.sample.jsonl (committed)
data/datasheets/              # the 20 PDFs (GITIGNORED)
```

## Commands (keep these working)
- Build: `python -m rf_catalog build --pdf-dir data/datasheets --out catalog/nvidia_marketplace_catalog.xlsx`
- Test: `pytest -q`
- MCP server (manual check): `RF_MODE=customer python -m agent.mcp_server` (PowerShell: `$env:RF_MODE="customer"; python -m agent.mcp_server`)

## Environment
Harshal works on Windows. Detect the OS first and give PowerShell commands (bash too when it differs).
Use `pathlib` for every path. Python 3.11+. Pin dependency versions in `requirements.txt`.

## How to work with Harshal
- Stop at each CHECKPOINT in PROMPT.md and wait for his go-ahead.
- When a decision is his, ask it as a multiple-choice question with a recommended option first.
- At a checkpoint report: what you did (short bullets), what he must do now, what comes next. No long recaps.
- Respect the time boxes (Part I about 60 min, Part II about 50 min). If a step runs long, say so and propose a cut.
- Verify before claiming: run the tests and the build, and show the output.
