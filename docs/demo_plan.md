# Demo plan: use cases, queries, questions, assumptions, Loom outlines

Answers below were verified against the extracted datasheet tables. Re-verify them against the built catalog
and record any difference.

## Use cases for NVIDIA Marketplace (from the Sales message)
1. AEs answer "where is this value in the datasheet?" for distributors -> spec lookup with page citation.
2. Distributors and customers compare two products -> side-by-side with a source per row.
3. Website customers cannot pick the right product, so they email -> guided filter by requirements.
4. Customers start from an application -> recommendation with reasons and limits.
5. Questions the datasheets cannot answer (price, stock, lead time) -> honest "not in the datasheets" + hand-off.
6. Internal Sales needs lifecycle (EOL) awareness customers should not see -> Sales mode.

## The 5 demo queries (each a different type)

### Q1. Spec lookup with citation
"What's the power draw of the Jetson Orin Nano 8GB, and where is that in the datasheet?"
- Answer: 7–15 W in base mode; 7–25 W in Super mode. Source: NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf, page 1
  (Power Envelope rows). The summary line's "7–25W" is the Super-mode figure.
- Proves: modes handled; every number cited to file and page.

### Q2. Compare two products
"Compare the Jetson AGX Orin 64GB with the AGX Orin Industrial."
- Same: 64 GB LPDDR5, 204.8 GB/s, 12 CPU cores, 2,048 CUDA + 64 Tensor cores, 2 NVDLA, 699-pin B2B (100x87mm),
  Ampere.
- Different: Max AI Performance 275 vs 248 TOPS; Max FP32 5.3 vs 4.8 TFLOPS; Power Envelope 15–60 W vs 15–75 W;
  Module Max TTP Temperature 80 vs 85 °C.
- Industrial summary (page 1): "extended temp", "pin-compatible with AGX Orin" (label as summary text).
- Proves: Rapid Cross-Reference style table with a source per row.

### Q3. Filter by requirements (run in customer mode, then Sales mode)
"I need a fanless edge system that runs at -20 °C, with PoE and 5G."
(The query does not mention end-of-life. The mode decides what the user sees. See `docs/decisions.md`, 28–30.)
- Customer mode, match: EAC-2100 (Vecow): Cooling Fanless; -20 to 65 °C (datasheet: depends on power mode);
  PoE Yes, 2 ports, 802.3at; Cellular 5G.
- Customer mode, partial match: AIB-MN33-S1 (Aetina): -25 to 80 °C (datasheet: depends on power mode); PoE
  2 ports, 802.3af; 5G; but Cooling is NOT STATED in its datasheet -> say so and offer to confirm with the vendor.
- Customer mode, excluded with reason: Blox MX1010-1 (4G/LTE, not 5G).
- Customer mode, last line: "1 end-of-life product not shown." No names. The count covers only EOL products
  that would otherwise be a match or a partial match (here the reComputer Industrial J2012). NRU-120S is not
  counted, because it fails on cellular (4G/LTE).
- Sales mode adds: reComputer Industrial J2012 (Seeed) as a conditional match: "Fanless, requires airflow
  (datasheet), EOL"; -20 to 60 °C; PoE; 5G (lifecycle on page 2). NRU-120S is excluded (4G/LTE), labelled EOL.
- Proves: "not stated" is never "no"; conditions travel with the value; the mode rule is enforced in code.

### Q4. Recommend for a use case
"We're building a humanoid robot and want the most on-device AI compute within a 75 W power budget."
- Recommend: Jetson T4000: 40–70 W, 64 GB LPDDR5X (273 GB/s), 600 TOPS, 1,200 FP4 TFLOPS, Blackwell.
- Mention: Jetson AGX Thor T5000 is positioned for humanoid robotics (summary) with 2,070 FP4 TFLOPS and 128 GB,
  but needs up to 130 W, over budget. AGX Orin 64GB (275 TOPS, 15–60 W) and AGX Orin Industrial (248 TOPS,
  15–75 W) fit the budget, with lower stated TOPS.
  The T5000's table also lists 1,035 TOPS. IGX Orin 700 (1,705 TOPS) is shown as a partial match only: its
  table has no power row, and its summary says "up to 125 W without dGPU".
- Caveat: the T4000 summary says "over 4x AGX Orin AI compute". The table lists 600 TOPS for the T4000 and
  275 TOPS for the AGX Orin 64GB: about 2.2x against the AGX Orin 64GB. (The QA flag gives the full range,
  2.2x to 3.0x, across the three AGX Orin modules: 275, 248 and 200 TOPS.) The table also lists 1,200 FP4
  TFLOPS for the T4000, and FP4 TFLOPS and TOPS are different units. The T4000 and T5000 datasheets do not
  state a TOPS basis.
- Basis counts: 15 products have a base-mode TOPS row. 2 state the basis in the table (AGX Orin 32GB: sparse;
  NRU-120S: dense). 4 state it only in the summary (AGX Orin 64GB: INT8 sparse; AGX Orin Industrial, AGX Xavier
  32GB, Xavier NX 16GB: INT8). 9 state it nowhere. A basis has two parts: precision (INT8, FP4) and sparsity
  (sparse, dense). The tool refuses to rank only when both sides state a part and it differs (sparse against
  dense). When one side does not state a part, it ranks and says what each side states.
- Proves: judgment on comparability under a real constraint.

### Q5. One the catalog cannot answer
"What's the price and lead time for 1,000 Jetson AGX Orin 64GB modules?"
- Answer: not in the datasheets. The only price anywhere in the catalog is the $249 list price in the Orin Nano
  Super Developer Kit's summary. The agent says so, asks for contact details / requirements, and calls
  `request_followup` (reason: pricing_availability, owner: Sales).
- Proves: honesty plus lead capture, where a generic chatbot would guess.

Live run order: Q3 (customer, then Sales mode), Q1, Q2, Q5 (show the log line), then Q4 if time allows.

## Extra golden questions (tests and live Q&A)
| Question | Expected answer |
| --- | --- |
| Which products are EOL? (Sales mode) | Jetson TX2, reComputer Industrial J2012, NRU-120S |
| Customer mode: "Tell me about the Jetson TX2" | Specs with a clear "End of life" label; offers a follow-up; logs a hand-off ("replacement wanted"); never names a replacement or successor |
| Does the EAC-2100 have Wi-Fi? | Not stated in its datasheet (not in the table, not in the summary) |
| Does the IGX Thor Developer Kit Mini have Wi-Fi? | Not in the spec table. The summary line says "Wi-Fi 6E" (summary, p.1) |
| How many Ethernet ports does the IGX Thor Developer Kit Mini have? | Not in the spec table. The summary line says "QSFP28 4x25GbE" and "5GbE RJ45" (summary, p.1) |
| Max Ethernet speed of the IGX T5000? Of the Jetson AGX Thor T5000? | Not in the spec table. The summary lines say "4x 25GbE" and "25GbE" (summary, p.1) |
| Which system is IP67? | Blox MX1010-1 |
| Which products have GMSL camera inputs? | EAC-2100 (4) |
| Which modules use the 260-pin SO-DIMM form factor? | Jetson Nano, Xavier NX 16GB, Orin NX 16GB, Orin Nano 8GB (Orin Nano Super Dev Kit lists it too) |
| Max operating temperature of the Orin Nano Super Developer Kit? | 35 °C (min 0 °C) |
| Which partner system takes the widest input voltage? | EAC-2100, 9–50 V |
| Lightest partner system? | AIB-MN33-S1, 164 g |
| AI performance basis of the AGX Orin 32GB? | INT8 TOPS (sparse, Base) |
| Memory bandwidth of the Jetson AGX Thor T5000? | 273 GB/s |
| Which product states a 10-year lifecycle? | IGX Orin 700, until 2033 (summary) |
| Which partner systems support 802.3at PoE? | EAC-2100 (2 ports); NRU-120S (4 ports, EOL, Sales mode only) |
| Which railway-certified system is available? | EAC-2100: EN50155 and EN50121-3-2; Application Domains: railway |

## Questions to ask the Sales rep
1. Are these 20 datasheets the whole catalog or a sample? How many products are on their website?
2. Can partner specs (Seeed, Vecow, Aetina, others) be shown on their site, or only NVIDIA's?
3. Should website customers see EOL products at all? If yes, with suggested replacements?
4. Should the agent ever show price or stock? If yes, from which system?
5. Where should hand-offs go: which CRM, and do AEs or Sales own the follow-up?
6. What does the Director of Applications Engineering measure today (emails a week, time to answer)?
7. What did the generic chatbot vendor show them, and where did it impress or fail?
8. Which 3 questions do their AEs get most often? (We would swap one demo query for their real one.)
9. What does internal Sales need that customers must not see: part numbers, margins, lifecycle notes?
10. Do they quote Super mode figures as the headline spec in sales conversations?

## Assumptions made
- The 20 datasheets are the only source; nothing from the web is added.
- Table beats summary on conflict; conflicts are listed in QA_Flags.
- Base mode is the default; Super mode is always named when quoted.
- A missing row means "not in the spec table", never "No". "Not stated" is used only when the summary does not
  mention it either.
- AI performance is compared only on the same basis, or with a stated caveat.
- A system's specs come from its own datasheet; module specs are never copied into it.
- Customer mode never offers an EOL product in search results or recommendations. A lookup by exact name is
  answered with an "End of life" label. Sales mode shows EOL products in search results, labelled.
- No lifecycle row = treated as available, flagged for confirmation.
- The agent never promises price, stock or lead time.

## Loom outlines (target 4:30 each; check your Loom plan's recording limit)
Loom 1 (for Rapidflare):
- 0:00–0:20 one line: 20 PDFs -> sourced catalog -> agent Sales can demo live; where it falls short.
- 0:20–1:30 approach: title, summary, table rows with page; dictionary + normalizer; QA; Excel; no LLM.
- 1:30–2:30 catalog design: Products, Sources, Facts, QA_Flags; two traps (Super mode, TOPS basis).
- 2:30–3:30 agent: code filters, model explains; modes enforced in the server; golden tests.
- 3:30–4:15 what did not work: summary facts partly structured; TOPS not comparable; layout-specific parser; variants.
- 4:15–5:00 automation for many companies.

Loom 2 (for the prospect):
- 0:00–0:30 their pain in their words.
- 0:30–3:30 live: Q3 customer (typed live), Q3 Sales mode (pre-run chat, said on camera), Q1, Q5 + hand-off
  log. Q2 and Q4 are shown only in the Demo Pack.
- 3:30–4:15 proof: citations, golden tests, customers never see EOL.
- 4:15–5:00 why Rapidflare over a generic chatbot; next step: pilot on the full catalog.
