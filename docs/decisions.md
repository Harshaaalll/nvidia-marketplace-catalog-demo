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
22. Customer mode answers `get_product` and `compare_products` for an EOL product that the user asked for by name, with the specs, a clear "End of life" label and a follow-up offer. It also logs a hand-off with the reason "replacement wanted". A name resolves to an EOL product only when it identifies exactly one product in the whole catalog: the full name, or a part of a name that no other product shares ("TX2" is Jetson TX2). An ambiguous name resolves to nothing and returns suggestions with no EOL names. Customers write short names, so exact names only was rejected (11 December 2026).
23. Sales mode shows EOL products in search results, labelled EOL.
24. A customer-mode search adds one line, "N end-of-life products not shown", with no names. N counts only the EOL products that would have been among the rows shown: the top `limit` matches, or the partial matches shown (top 3). An EOL product that fails the request, or that falls below the rows shown, is not counted. Tests: query 3 gives N = 1 (reComputer Industrial J2012 would be a shown match); query 4 with `limit=4` gives N = 1 (NRU-120S would be the third partial match shown), not 3. (Changed on 11 December 2026: before, N counted every EOL match or partial, shown or not.)
25. The agent never names an official replacement or successor for an EOL product, because no datasheet states a migration path. It may list current products labelled "spec-similar, not an official migration path". A test checks that it never says "replacement for" or "successor".
26. Customers see three QA flag types: `summary_vs_table_conflict`, `non_comparable_basis`, `vendor_claim_check`. The wording is neutral and cites the datasheet table, for example "the table lists X INT8 TOPS; the headline figure uses FP4". It never says a vendor claim is wrong.
27. Sales-only QA flag types: `lifecycle_eol`, `variant_not_in_catalog`, `missing_core_spec`, `derived_value`, `unmapped_attribute`, `summary_only_fact`, `no_table_on_page`. `summary_only_fact` was added in Part I: it marks a value that only the summary states, or a summary figure that the pipeline could not check against a table row. `no_table_on_page` marks a PDF page with no spec table (0 in this catalog). `unresolved_reference` (decision 62) is Sales-only too.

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
37. Loom 1 "what did not work": one measured shortfall per layer (pipeline, catalog, agent), each with one change. Lead with the template point. Every number comes from the build log. The TOPS basis line uses these exact counts (a test checks them): 15 products have a base-mode TOPS row. 2 state the basis in the table (Jetson AGX Orin 32GB, NRU-120S). 4 state it only in the summary (Jetson AGX Orin 64GB, Jetson AGX Orin Industrial, Jetson AGX Xavier 32GB, Jetson Xavier NX 16GB). 9 state it nowhere (Jetson Orin Nano 8GB, Jetson Orin NX 16GB, Jetson Orin Nano Super Developer Kit, Jetson T4000, Jetson AGX Thor T5000, IGX Orin 700, AIB-MN33-S1, reComputer Industrial J2012, EAC-2100).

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

### Checkpoint 2 fixes and Part II rules (11 December 2026)
52. A basis that a summary states counts in the comparability check, because the datasheet prints it. Limits: (a) the table basis wins, and a summary basis is used only when the table has none; (b) a summary basis is attached only to the row whose number the summary quotes, base (`ai_perf_basis_summary`) or Super mode (`ai_perf_super_basis_summary`); (c) with no number match it is not attached and a `summary_only_fact` flag is raised (0 cases in this catalog); (d) the tool always labels it "from the summary" with the file and page. Tests: sparse (summary) vs dense returns `comparable: false`; stated vs not stated is rankable with a caveat; a table basis beats a summary basis. The same rule covers the FP4 row (`fp4_basis_summary`).
53. "Not stated" means not in the spec table and not in the summary. When a field has no table row, the tool says so (`in_spec_table: false`) and returns the product's summary text with its source. The status is `not_in_spec_table` when a summary clause matches a keyword for that field (the clause is quoted, labelled summary, page 1), and `not_stated` when none does. Tests: Wi-Fi on the IGX Thor Developer Kit Mini returns "Wi-Fi 6E" (summary, p.1); Wi-Fi on the EAC-2100 stays "not stated".
54. The catalog-wide `non_comparable_basis` flag is not copied into tool results. The tools work comparability out for the products being compared (decision 12) and return it in the `ranking` or `comparability` block. Reason: the flag text names another product, which in customer mode could be an end-of-life product.
55. Customer mode names no end-of-life product unless the user asked for it by name. This covers matches, partial matches, excluded products, notes, relationships and "did you mean" suggestions. A test sweeps every current product.
56. Follow-up reasons: `pricing_availability`, `replacement_wanted`, `eol_request` (owner: Sales); `not_in_datasheet`, `out_of_scope` (owner: AE). `replacement_wanted` is logged by the code itself when customer mode answers a lookup of an end-of-life product.
57. Part number rule: the first part number in a summary is stored as the product's `part_number`. A later one is stored only as a Facts row with the key `part_number_mentioned`. It has no Products column and it is never shown as the product's part number. IGX T5000: `900-23834-0080-000` is its part number; `900-13834-0080-001` (the Jetson T5000 number in the same summary) is the mentioned one, counted as "missed" in the build log.
58. Golden values are described as "reference values from the datasheet notes". No hand-check count is claimed (changed on 12 December 2026; before, the wording was "N checked by hand"). Three checks are reported instead: the 44 reference values (a test); every table value found in the text of its cited page, 466 of 466 (a test); and a check that ran outside the repo during review with a second PDF text tool (pdftotext), where all 466 table rows matched a row on their cited page and no PDF table row was missing from the catalog.

### Fixes from the workbook review (11 December 2026)
59. A basis has two parts: precision (INT8, FP4) and sparsity (sparse, dense, or not stated). `comparable` is false only when both sides state a part and it differs. When one side does not state a part, the figures are rankable and the caveat says what each side states. A basis string is never compared as text ("INT8 TOPS (sparse, Base)" and "INT8 TOPS (sparse)" are the same basis). The parsing is in `src/rf_catalog/basis.py` and the pipeline and the agent both use it. This replaces the text comparison behind decision 12. Tests: AGX Orin 64GB (INT8 sparse, summary) vs AGX Orin Industrial (INT8, summary) is rankable with a caveat; AGX Orin 64GB vs NRU-120S (dense) is `comparable: false`; Jetson T4000 (basis nowhere) vs AGX Orin 64GB is rankable with a caveat.
60. Facts has a `context` column. For a value read from the summary it holds the clause the value came from, with brackets kept whole. A `summary_claim_*` value means only what its clause says: AIB-MN33-S1 "30W" is in a PoE clause (the table lists 78 W max power); IGX Orin 700 "125 W" is "without dGPU". `summary_claim_*` and `summary_kw_*` keys are not Products columns, and the API refuses to filter, sort or compare on them. Tests cover both.
61. A blank Products cell means "no row in the spec table". It does not mean the datasheet says nothing: the summary may state it. The README sheet says so and points to `summary_text` and Facts. Summary-only values are not hand-mapped into Products. Four cases are tests for decision 53: IGX Thor Developer Kit Mini `wifi_bluetooth` (Wi-Fi 6E) and `ethernet_ports` (5GbE RJ45); IGX T5000 `max_ethernet_speed` (4x 25GbE); Jetson AGX Thor T5000 `max_ethernet_speed` (25GbE).
62. Every product with no Lifecycle Status row gets a `missing_core_spec` flag on `lifecycle_status` (15 products). The message says the product is treated as available and the status needs confirming. Before this fix only edge systems were checked, so only Blox was flagged.
63. A relationship whose target is only a pronoun is kept with `target_in_catalog = unresolved`, the full clause in `target_printed`, no target id, and a Sales flag `unresolved_reference`. It is not resolved by hand. One case: IGX T5000, "a separate SKU from Jetson T5000 (P/N 900-13834-0080-001) but form-factor and pin-compatible with it".
64. Tier `core` is cut from 44 keys to 22: the 20 table attributes that the demo queries filter, rank or recommend on, plus `product_name` and `product_type`. All other keys are `detail`. `list_attributes` returns the core fields by default and every field with `tier="all"`.
65. The zip entries of the workbook carry the pinned date, like the workbook properties. Two builds give the same file bytes (a test checks this).

### Checkpoint 3 fixes (11 December 2026)
66. The `ranking` block covers only the matches shown: its caveats, its `basis` list and its `order`. Rows are chosen by the sort field, highest first. When the shown rows are not comparable, they are returned in name order and no `order` is given.
67. `replacement_wanted` is logged once per product per server run. A second lookup of the same EOL product returns "already logged for Sales" and writes no line.
68. Both servers expose the same tool names. The mode is read from `RF_MODE` at start and written into the server instructions and the first line of every tool description ("Mode: customer." or "Mode: sales."). A wrong `RF_MODE` stops the server at start with exit code 2.
69. The agent imports `rf_catalog.basis` and `rf_catalog.summary_facts`. `agent/__init__.py` puts `<repo>/src` on the import path, so the config needs only the repo root on `PYTHONPATH`. Checked with a stdio run that uses exactly the Claude Desktop entries, from a working folder outside the repo, in both modes.
70. Demo query 1 keeps the decided wording: "What's the power draw of the Jetson Orin Nano 8GB, and where is that in the datasheet?"
71. Phase 3 rule: the five recorded answers in the Demo Pack are the real Claude Desktop transcripts that Harshal pastes. The expected answers in `docs/demo_plan.md` are a plan, not a record, and are never shown as answers.

Fixes from the independent code review (11 December 2026). Only bugs that change an answer or break a hard rule:

72. Every value in a tool result has its source. An excluded product carries `failed_checks`: the value that failed, its page and source type, and the Super mode value when there is one. The identity values (`product_type`, `manufacturer`, `lifecycle_status`) carry `identity_sources`.
73. A derived value always travels with its rule (`rule`), in both modes. Customer mode does not see the `derived_value` flag, so the rule sits on the value itself.
74. `compare_products` has three lists: `same`, `different` and `not_compared`. A field with a blank side is "not compared". It is never a difference and never a "No".
75. The Operating Temp Condition is returned whenever an operating temperature is in play: as a filter, as a sort field, or as a compare field.
76. `search_products` takes `sort_order`: "desc" (highest first, the default) or "asc" (lowest first). `sort_by` needs one number field. A text field is an error. Several fields are shown side by side and never ranked.
77. A loosely typed filter is an error, never an empty result: `true` on a text field, a text where `in` needs a list, a missing value, an unknown `product_type`. On a yes/no field, "true" and "yes" mean the printed "Yes". `contains` ignores spaces ("EN 50155" finds "EN50155"). `limit` is kept between 1 and 50.
78. Decision 13 stays: a figure with a headline-claim note on it is not ranked against other products. The reason no longer says "different unit" when both sides are FP4 TFLOPS. In customer mode the note is left out of the reason if it names an end-of-life product.

Fixes from the first Claude Desktop transcripts (12 December 2026). Facts and sources were right in all 8 answers. The problems were in the prompt and the tool wording:

79. Claude Desktop blocked `request_followup` as an outside communication, so query 5 wrote no log line. The tool description now says exactly what the tool does: it adds one line to a local file (`logs/followups.jsonl`) on this machine and sends nothing. The "say" text is "I have logged this for Sales to follow up." The same wording is used for the automatic `replacement_wanted` line. No tool result says "passed to".
80. Price, stock or lead time: the agent logs the request at once, then asks for contact details. If the tool does not run, it says "I could not log this request." in one line. It never mentions auto mode, permissions or tool names.
81. Voice: a helpful product specialist talking to a customer. It never criticises the question or the requirement, never gives design or engineering advice that is not in a tool result, never uses anything known about the user from outside the chat, and never uses the user's name.
82. Every sentence that states a product fact or a number comes from a tool result and carries its source. The only extra is one section, "Check before you choose", with at most 2 short notes that follow directly from cited values. An unclear requirement gets one short question at the end.
83. Lengths: spec lookup, 6 lines at most. Filter or recommendation, 3 products at most and about 200 words. Comparison, one table plus 3 lines at most.
84. "What should we move to?" for an end-of-life product with no requirements: the End of life label, "no datasheet states a migration path", "logged for Sales", then at most 2 questions (power limit, memory). No assumed limits and no comparison until the user answers.
85. Code freeze from 12 December 2026: no new features and no refactors. Agent code changes only for a bug reported from a Claude Desktop transcript. Every change means a restart and a re-run of all transcripts.
86. In the demo, the mode is set by which server the client connects to. The customer client connects only to the customer server (`nvidia-catalog-customer`). The Sales client connects only to the Sales server. Both servers are never connected in a demo chat: with both connected, the model picks the mode, and that is wrong. The mode line in every tool description (decision 68) stays as a second check. To change mode: quit Claude Desktop, switch the config entry, start it again.

Phase 3 (12 December 2026):

87. The recorded answers are the files in `demo/transcripts/`: 8 answers from Claude Desktop, recorded on 12 December 2026 with one server connected per chat. `demo/demo_queries.md` and `demo/demo_pack.md` quote them word for word. The transcript files stay as recorded, with tabs between table columns. The two documents show the same answers as Markdown quotes, with those rows as Markdown tables: format only, the same cells and the same words. A test compares the text of every line and every table cell with the transcript file. Confirmed on 12 December 2026: the decided question texts were typed; queries 1 to 7 ran with only the customer server connected and `Q3_sales` on the Sales server. Query 4 keeps the recorded line "2 end-of-life products not shown".
88. The Demo Pack claims nothing that was not built or measured. It says the agent runs in Claude Desktop on a laptop and is not on the prospect's website. It says a follow-up is one line in a local log file and that nothing is sent.
89. The Sales view of query 3 is shown from the recording, in the call and in Loom 2. Changing server means quitting and restarting Claude Desktop.
90. The backup Claude Project has no log. Its prompt has the same voice rules, and it never says a request was logged. It says "I could not log this request here. Please send it to Sales." Status stays "prepared, not tested".
91. The Rapidbench figures in the Loom outlines were read from Rapidflare's own page on 12 December 2026 (version 0.0.4) by the author, not by the build: 116 product queries; leading models about 17% with no tools and about 48% with web search; about 92% through the Rapidflare MCP; the Rapidflare agent 95%. No figure about Rapidflare is quoted from memory. Loom 1 names only the overlap that the page itself lists: a spec that changes with power mode, a missing value that means "unknown" and not "no", sources that disagree, and the query types selection and compare. It claims no more.

### Measured shortfalls to report in the README (no product-specific patterns will be added for these)
- The agent has hand-written rules tuned on this catalog: `SUMMARY_NOT_ABOUT`, `RELATED_TABLE_FIELDS`, `CONDITIONAL_RULES` and the keyword list per field (`SUMMARY_TERMS`), all in `agent/catalog_api.py`. A new catalog needs new ones.
- 73 of 134 summary clauses are not touched by any pattern.
- Two summary-vs-table conflicts are missed: Seeed reComputer Industrial J2012 ("2x RJ45 (PoE opt)" in the summary against PoE Port Count 1 in the table) and IGX Thor Developer Kit Mini ("5GbE RJ45" in the summary).
- One relationship cannot be resolved (decision 63). A pattern cannot tell that "it" is the Jetson T5000 named earlier in the sentence. This is a case where an LLM would help: it could propose the target, and a person would approve it.
- The part number rule depends on position (decision 57). The same sentence shows the limit: the second part number belongs to the Jetson T5000, and only reading the sentence tells you that.
- Summary values that have no table row stay out of Products (decision 61). A reader of the Products sheet alone will not see them.
- The agent finds summary mentions by a keyword list per field. A clause it does not match is still in the summary text that every such answer carries.

## Assumptions
- The prospect is comfortable with the agent showing the table value next to a headline claim, in neutral words. We cannot ask their Sales rep.
- The demo queries come from the Slack message in the brief, not from real question logs.

## Open questions for Rapidflare
- Is the prospect comfortable with the agent showing a table value that differs from an NVIDIA headline claim on their own site?
- Which three questions do the prospect's AEs really get most often? We would swap one demo query for a real one.
