# Decisions

One line per decision. Where this file disagrees with `PROMPT.md`, this file wins.
The original brief still wins over everything.

## Decided before the /grill-me session
1. Catalog: multi-sheet workbook (Products, Sources, Facts, Attributes, Relationships, QA_Flags).
2. Agent: Claude Desktop + local MCP tool server (no API key); backup is a Claude Project with the CSVs.
3. Extras: golden test set; customer vs Sales mode enforced in code; unanswered-question log with hand-off.
4. Demo Pack: Google Doc shared with anyone who has the link.
5. Repo: public, without the PDFs.

## Decided in the /grill-me session (10 December 2026)

### Catalog design
6. Keep all three views: Products (wide), Facts (long), Sources (mirror of Products). Facts is the only truth; Products and Sources are pivots of it. A test checks that every non-empty Products cell has a Sources cell.
7. Products carries every mapped attribute, not a hand-picked subset. The Attributes sheet has a `tier` column (core | detail) that sets the column order and records why the attribute matters.
8. Summary facts use generic patterns and a keyword list in config only. No regex may exist for one product's sentence. The full summary text is stored as its own fact.
9. The build logs summary miss counts per pattern. The README quotes those numbers.

### AI performance, modes, temperatures, "not stated"
10. The same printed metric (TOPS vs TOPS) can be ranked when the basis is missing, with the caveat "basis not stated". This is enforced in the sort code.
11. Different metrics (TOPS vs FP4 TFLOPS vs FP16) are never ranked: the API returns the values side by side with `comparable: false`.
12. `non_comparable_basis` is worked out per comparison set at sort time. Sparse vs dense returns `comparable: false`. A stated basis vs "not stated" can be ranked, and the caveat names the stated basis.
13. A product with a `vendor_claim_check` or `non_comparable_basis` flag on the sorted attribute returns `comparable: false`. The Jetson T4000 `vendor_claim_check` flag sits on the summary claim fact and on `fp4_tflops`, not on the 600 TOPS table row. Tests cover all three cases (T4000 TOPS vs AGX Orin TOPS; FP4 mixed with TOPS; sparse vs dense).
14. A power budget tests the base-mode maximum. The Super-mode maximum is returned next to it and flagged when it is over budget.
15. An ambient temperature requirement tests only device operating temperature. It never uses junction or TTP temperature.
16. Any answer that quotes an operating temperature also shows the Operating Temp Condition as printed, for example "-20 °C (datasheet: depends on power mode)".
17. A partial match must pass every field it states. Partials are sorted by fewest unknowns; the tool returns the top 3 and a count of the rest.
18. In demo query 4, IGX Orin 700 is shown as "power not stated in the table" with its summary line quoted. It is not recommended.

### Systems built on module variants not in the catalog
19. Each system gets a `built_on` relationship with the target as printed and `target_in_catalog = no` when the variant is missing.
20. A derived `same_family_as` relationship links the system to the catalog sibling, with its rule recorded. The agent never quotes the sibling's numbers as the system's.

### Customer mode and Sales mode
21. Customer mode never offers an EOL product: not in matches, partial matches or recommendations.
22. Customer mode answers `get_product` and `compare_products` by exact name for an EOL product, with the specs, a clear "End of life" label and a follow-up offer. It also logs a hand-off with the reason "replacement wanted".
23. Sales mode shows EOL products in search results, labelled EOL.
24. A customer-mode search adds one line, "N end-of-life products not shown", with no names. N counts only EOL products that would otherwise be a match or a partial match. A test checks that query 3 gives N = 1.
25. The agent never names an official replacement or successor for an EOL product, because no datasheet states a migration path. It may list current products labelled "spec-similar, not an official migration path". A test checks that it never says "replacement for" or "successor".
26. Customers see three QA flag types: `summary_vs_table_conflict`, `non_comparable_basis`, `vendor_claim_check`. The wording is neutral and cites the datasheet table, for example "the table lists X INT8 TOPS; the headline figure uses FP4". It never says a vendor claim is wrong.
27. Sales-only QA flag types: `lifecycle_eol`, `variant_not_in_catalog`, `missing_core_spec`, `derived_value`, `unmapped_attribute`.

### Demo queries
28. Demo query 3 is now: "I need a fanless edge system that runs at -20 °C, with PoE and 5G." The phrase "that isn't end-of-life" is removed.
29. Query 3, customer mode: EAC-2100 is the match; AIB-MN33-S1 is a partial match (cooling not stated); Blox MX1010-1 is excluded (4G/LTE); "1 end-of-life product not shown". NRU-120S is not counted because it fails on cellular.
30. Query 3, Sales mode: adds reComputer Industrial J2012 as a conditional match, "Fanless, requires airflow (datasheet), EOL". NRU-120S is excluded, labelled EOL.
31. The five query types stay as they are. Two pocket queries are added to the golden tests and to the Demo Pack under "likely follow-ups".
32. Pocket query A: "We run Jetson TX2 today. What should we move to?" in customer mode (EOL label, hand-off logged, rule 25 applies).
33. Pocket query B: "Does the EAC-2100 have Wi-Fi?" with the answer "not stated". Checked on 10 December 2026: the summary and both table pages of `Vecow_EAC_2100_datasheet.pdf` have no Wi-Fi, Bluetooth or wireless mention (the only connectivity row is "Cellular: 5G", page 2), so the query stands. The pipeline test must confirm this again from the extracted facts.

### Looms
34. Loom 2 live order: query 3 in customer mode (typed live); query 3 in Sales mode (second chat, run before recording, said on camera); query 1 (live); query 5 (live, then show the new follow-up log line). Queries 2 and 4 appear only in the Demo Pack.
35. Before recording Loom 2: open Claude Desktop and run one throwaway query so the MCP server is warm. Pre-run all five queries in separate chats as a backup.
36. The 30-minute call plan in the Demo Pack keeps the full order: 3, 1, 2, 5, 4.
37. Loom 1 "what did not work": one measured shortfall per layer (pipeline, catalog, agent), each with one change. Lead with the template point. Every number comes from the build log.

### Automation plan
38. The automation plan appears only in the README and Loom 1, labelled "proposed for next customers, not built". This build stays zero-LLM in ingestion: code and config only.
39. The plan: an LLM drafts the layout profile and attribute mappings as a config diff; a human approves it; code extracts the values; a gate rejects any value not found word for word on its cited page; an auto-sampled golden set gives a human a 10-minute check; the attribute dictionary is shared across customers. LLM extraction of free text is future-only. It is not described as fully hands-off.

### Repo
40. Gitignore: `docs/brief_original.md`, `PROMPT.md`, `README_FIRST.md`, `GRILL_SEED.md`, `.claude/skills/`, `skills-lock.json`, `.env`, `*.pdf`, `data/datasheets/`.
41. Commit: `CLAUDE.md`, `docs/requirements.md`, `docs/decisions.md`, `docs/design.md`.
42. Before the first push: grep the whole repo and the git history for the private take-home URL and Harshal's personal details. If `docs/brief_original.md` or `PROMPT.md` was ever committed, tell Harshal before rewriting history.

### Scope
43. Cut order if Part II runs over 50 minutes: (1) extra golden questions beyond the five demo queries and the two pocket queries; (2) testing the backup Claude Project (ship the files, label them "not tested"); (3) "did you mean" name suggestions and the field picker in `compare_products`; (4) relationships in agent answers (the sheet stays in the Excel).
44. Never cut: sources on every value, mode enforcement in code, the follow-up log, the golden value tests, the five recorded answers.

### Build environment (checkpoint 1, 10 December 2026)
45. pandas blocked by Windows Application Control on the build machine; dropped, not needed for 466 rows. The pipeline uses openpyxl and the standard `csv` module only.
46. The MCP server uses `mcp==2.3.0` with `MCPServer` (`from mcp.server.mcpserver import MCPServer`, `mcp.run(transport="stdio")`), following the official v1-to-v2 migration guide. Where `PROMPT.md` says FastMCP, read MCPServer.
47. `/plan-eng-review` was skipped because gstack is not installed. The design in `docs/design.md` has had no independent review yet.
48. A throwaway one-tool "ping" server (`scratch/`, not committed) tests the Claude Desktop handshake on mcp 2.x before anything is built on it.

49. Demo client order: (1) Claude Desktop + our MCP server; (2) Claude Code CLI connected to the same MCP server; (3) Claude Project with the CSVs, customer mode only. Reason: option 2 keeps the tools, the code-enforced modes and the follow-up log.
50. The ping test passed on 11 December 2026: Claude Desktop (Windows Store install) connected to an `mcp==2.3.0` `MCPServer` over stdio and returned "pong". `rf-ping` stays in the config until the real servers replace it in Phase 2.
51. On this machine the Claude Desktop config is `%LOCALAPPDATA%\Claude-Data\claude_pzs8sxrjxfjjc\claude_desktop_config.json`. `%APPDATA%\Claude\` does not exist. Edit the file only when Claude Desktop is fully quit, back it up first every time, and never touch `Preferences`.

## Assumptions
- The prospect is comfortable with the agent showing the table value next to a headline claim, in neutral words. We cannot ask their Sales rep.
- The demo queries come from the Slack message in the brief, not from real question logs.

## Open questions for Rapidflare
- Is the prospect comfortable with the agent showing a table value that differs from an NVIDIA headline claim on their own site?
- Which three questions do the prospect's AEs really get most often? We would swap one demo query for a real one.
