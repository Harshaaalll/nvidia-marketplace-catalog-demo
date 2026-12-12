# Demo Pack: NVIDIA Marketplace

For the Sales rep. Read this before the dry run.

## 1. Summary

1. We built a demo agent on the prospect's own 20 datasheets. It answers product questions and gives the
   datasheet file and page for every number.
2. It runs in Claude Desktop on the FDE's laptop. It is a demo. It is not on their website.
3. The five answers in this pack are real recordings from 12 December 2026, so you know what the room will
   see. The wording can change from run to run. The numbers and the sources come from the catalog.

## 2. The catalog

The Excel catalog:
https://github.com/Harshaaalll/nvidia-marketplace-catalog-demo/blob/main/catalog/nvidia_marketplace_catalog.xlsx

Browser view: (link to be added)

Its format, in 5 lines:

1. One workbook, 7 sheets. Start with **Products**: one row per product (20), one column per spec, with the
   unit in the column name.
2. **Sources** has the same grid. Each cell gives the datasheet file and page for the Products cell in the
   same place.
3. **Facts** is the full list: 652 values, one per row, as printed, each with its file, its page and how it
   was read (table, summary or derived).
4. **QA_Flags** has 89 notes: a summary that disagrees with a table, a missing spec, an end-of-life product.
   Each note is marked for customers (10) or for Sales (79).
5. A blank cell means the spec table has no row for that value. It never means "No". Base mode and Super
   mode are separate columns.

The catalog was built by code only, with no AI model between the PDFs and the Excel file. The README in the
repo explains the format in full.

## 3. Their problems, the use cases and the queries

What the prospect told us (from your message):

- Their applications engineers answer the same questions all day: which product fits a spec, how two
  products compare, where a value is in the datasheet.
- Customers find it hard to pick the right product on the website, so they email.
- The main users would be customers on the website. Their Sales team would use it too.
- They are also looking at a generic chatbot vendor.

The use cases we built for:

| # | Use case | Their problem | Demo query |
| --- | --- | --- | --- |
| 1 | Look up a spec and show where it is in the datasheet | "Where is this value in the datasheet?" | 1 |
| 2 | Compare two products, with a source per row | "How do these two compare?" | 2 |
| 3 | Filter products by hard requirements | "Which product fits this spec?" | 3 |
| 4 | Recommend for an application, with reasons and limits | Customers cannot pick, so they email | 4 |
| 5 | Say "the datasheets do not cover this" and log the request | Price, stock and lead time questions | 5 |
| 6 | An internal view that shows end-of-life products, labelled | Internal use by their Sales team | 3, on the Sales server |

### The 5 demo queries, with their recorded answers

Each answer is copied word for word from the recording. Tables are shown as tables: the same cells and the
same words. A test compares every line and every table cell with the recording. The pocket queries and the
Sales run of query 3 are in `demo/demo_queries.md`.

**Query 1. Look up a spec.** "What's the power draw of the Jetson Orin Nano 8GB, and where is that in the
datasheet?"

Point at: the two power rows, base mode and Super mode, each with its page. Open the datasheet at page 1 and
show the same two rows.

Recorded answer (`demo/transcripts/Q1.txt`):

> Jetson Orin Nano 8GB power, from the spec table
>
> Base mode (default): 7 W to 15 W (Source: NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf, p.1)
>
> Super mode: 7 W to 25 W (Source: NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf, p.1)
>
> Both ranges are rows in the spec table on page 1 of the datasheet. The vendor's summary line on the same page says "7–25W", which matches the Super mode row, not base mode (product summary, p.1).

**Query 2. Compare two products.** "Compare the Jetson AGX Orin 64GB with the AGX Orin Industrial."

Point at: the Source column, and the "not compared" row (CPU type).

Recorded answer (`demo/transcripts/Q2.txt`):

> All values are base mode. Sources: A = NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, B = NVIDIA_Jetson_AGX_Orin_Industrial_datasheet.pdf.
>
> | Spec | Jetson AGX Orin 64GB | Jetson AGX Orin Industrial | Source |
> | --- | --- | --- | --- |
> | AI performance | 275 TOPS | 248 TOPS | A p.1, B p.1 (table) |
> | AI performance basis | INT8, sparse | INT8, sparsity not stated | A p.1, B p.1 (from the summary) |
> | FP32 performance | 5.3 TFLOPS | 4.8 TFLOPS | A p.1, B p.1 (table) |
> | Max power | 60 W | 75 W | A p.1, B p.1 (table) |
> | Min power | 15 W | 15 W | A p.1, B p.1 (table) |
> | Module TTP temperature, max | 80 °C | 85 °C | A p.1, B p.1 (table) |
> | Memory | 64 GB LPDDR5, 204.8 GB/s | 64 GB LPDDR5, 204.8 GB/s | A p.1, B p.1 (table) |
> | CPU cores | 12 | 12 | A p.1, B p.1 (table) |
> | CPU type (not compared) | 12-core Cortex-A78AE (product summary, p.1) | Not stated in the datasheet | A p.1 (summary) |
> | GPU | Ampere, 2048 CUDA cores, 64 Tensor cores | Ampere, 2048 CUDA cores, 64 Tensor cores | A p.1, B p.1 (table) |
> | NVDLA engines | 2 | 2 | A p.1, B p.1 (table) |
> | Form factor | 699-pin B2B (100x87mm) | 699-pin B2B (100x87mm) | A p.1, B p.1 (table) |
> | Device type | System-on-Module | System-on-Module | A p.1, B p.1 (table) |
>
> AI performance: the 64GB lists 275 TOPS and 5.3 FP32 TFLOPS; the Industrial lists 248 TOPS and 4.8 FP32 TFLOPS (Source: A p.1, B p.1). The TOPS basis is "INT8, sparse (from the summary, p.1)" for the 64GB against "INT8, sparsity not stated (from the summary, p.1)" for the Industrial.
>
> Power and temperature: max power is 60 W on the 64GB and 75 W on the Industrial, and the module TTP temperature maximum is 80 °C against 85 °C (Source: A p.1, B p.1). The TTP figure is a module limit, not an ambient operating temperature.
>
> CPU type: this is not a difference. The Industrial datasheet does not state it, and the 64GB value comes from the vendor's summary line only (Source: A p.1). I can ask the vendor to confirm it if you need it.

**Query 3. Filter by requirements.** "I need a fanless edge system that runs at -20 °C, with PoE and 5G."

Point at: the Aetina cooling that the datasheet does not state ("not stated", not "No"), and the line "1
end-of-life product not shown".

Recorded answer (`demo/transcripts/Q3.txt`):

> One system meets all four requirements: the Vecow EAC-2100 (Edge System, lifecycle status Active).
>
> | Requirement | EAC-2100 value | Source |
> | --- | --- | --- |
> | Fanless | Cooling: Fanless | Vecow_EAC_2100_datasheet.pdf, p.1 |
> | Runs at -20 °C | Operating temperature minimum: -20 °C (datasheet: depends on power mode) | Vecow_EAC_2100_datasheet.pdf, p.1 |
> | PoE | Yes | Vecow_EAC_2100_datasheet.pdf, p.1 |
> | 5G | Cellular: 5G | Vecow_EAC_2100_datasheet.pdf, p.2 |
>
> Partial match, not a recommendation: Aetina AIB-MN33-S1
>
> It lists a -25 °C operating minimum (datasheet: depends on power mode) and PoE (Source: Aetina_AIB_MN33_S1_datasheet.pdf, p.1).
>
> It lists 5G cellular (Source: Aetina_AIB_MN33_S1_datasheet.pdf, p.2).
>
> The datasheet does not state the cooling type: there is no Cooling row in the spec table and the summary line does not mention it. I can log a request to confirm this with the vendor if you would like.
>
> Excluded: Blox - MX1010-1, because its cellular row is 4G/LTE (Source: AI_Blox_Blox_MX1010_1_datasheet.pdf, p.1).
>
> 1 end-of-life product not shown.
>
> Check before you choose
>
> The EAC-2100's stated minimum is -20 °C and you asked for -20 °C, so there is no margin.
>
> The datasheet says the EAC-2100's operating temperature depends on power mode.

**Query 4. Recommend for a use case.** "We're building a humanoid robot and want the most on-device AI
compute within a 75 W power budget."

Point at: the stated basis next to each TOPS figure, and the neutral line on the headline claim.

Recorded answer (`demo/transcripts/Q4.txt`):

> I'll check the catalog for the modules and systems that fit a 75 W limit and compare their stated AI performance.
>
> Jetson T4000 lists the highest AI performance within 75 W: 600 TOPS at 40–70 W, base mode. All figures below are base mode, for modules with a Power Envelope of 75 W or less, ranked by TOPS.
>
> | Rank | Module | AI performance | Power envelope | Memory | Source |
> | --- | --- | --- | --- | --- | --- |
> | 1 | Jetson T4000 | 600 TOPS (basis not stated) | 40–70 W | 64 GB | NVIDIA_Jetson_T4000_datasheet.pdf, p.1 |
> | 2 | Jetson AGX Orin 64GB | 275 TOPS (INT8, sparse, from the summary, p.1) | 15–60 W | 64 GB | NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p.1 |
> | 3 | Jetson AGX Orin Industrial | 248 TOPS (INT8, sparsity not stated, from the summary, p.1) | 15–75 W | 64 GB | NVIDIA_Jetson_AGX_Orin_Industrial_datasheet.pdf, p.1 |
>
> Jetson T4000: the table also lists 1,200 FP4 TFLOPS, a different unit from TOPS (Source: NVIDIA_Jetson_T4000_datasheet.pdf, p.1). The vendor's summary line says "over 4x AGX Orin AI compute"; the table lists 600 TOPS, and the headline figure uses FP4 (product summary, p.1). The spec table has no form factor row.
>
> Both AGX Orin modules: the spec tables have no FP4 row and no Super mode rows.
>
> Excluded: Jetson AGX Thor T5000, IGX T5000 and IGX Thor Developer Kit Mini each list a 130 W maximum (Source: their datasheets, p.1). 2 end-of-life products not shown.
>
> Not recommended (partial matches):
>
> AIB-MN33-S1: no Power Envelope row; the table lists 78 W Max Power Consumption, which is over your 75 W limit (Source: Aetina_AIB_MN33_S1_datasheet.pdf, p.1).
>
> IGX Orin 700: no Power Envelope row; the vendor's summary line says "up to 125 W without dGPU" (product summary, p.1).
>
> Check before you choose
>
> On FP32 the order changes: the tables list 4.7 TFLOPS for Jetson T4000 and 5.3 TFLOPS for Jetson AGX Orin 64GB (Source: both datasheets, p.1).
>
> Jetson AGX Orin Industrial's stated maximum is 75 W and you asked for 75 W, so there is no margin.
>
> Is 75 W for the compute module alone or for the whole system?

**Query 5. One the catalog cannot answer.** "What's the price and lead time for 1,000 Jetson AGX Orin 64GB
modules?"

Point at: the line "I have logged this for Sales to follow up", then the new line in the follow-up log.

Recorded answer (`demo/transcripts/Q5.txt`):

> The datasheets do not cover price or lead time, so I can't quote either for 1,000 Jetson AGX Orin 64GB modules.
>
> I have logged this for Sales to follow up.
>
> What contact details should Sales use to reach you (name, company, and email or phone)?

This run wrote one line to the follow-up log, with the question, the product, the quantity, the reason
"pricing_availability" and the owner "Sales".

## 4. The 30-minute call plan

Demo order: 3, 1, 2, 5, 4. Start with the query closest to their daily pain.

| Minutes | Who | What |
| --- | --- | --- |
| 0 to 3 | Sales rep | Open. Say their problem back in their own words (section 3). |
| 3 to 5 | FDE | What they will see: an agent on their 20 datasheets, with a file and page on every number. Say plainly that it runs on a laptop, not on their website. |
| 5 to 10 | FDE | **Query 3**, typed live on the customer server. Point at "not stated" for the Aetina cooling, the "depends on power mode" condition, and "1 end-of-life product not shown". Then show the recorded Sales answer to the same question (in `demo/demo_queries.md`). |
| 10 to 13 | FDE | **Query 1**. Open the datasheet at page 1 and show the two Power Envelope rows. |
| 13 to 17 | FDE | **Query 2**. Point at the Source column and at the "not compared" row. |
| 17 to 20 | FDE | **Query 5**. Then open the follow-up log and show the new line. |
| 20 to 24 | FDE | **Query 4**. Point at the base-mode power test, the stated basis of each TOPS figure, and the neutral line on the headline claim. |
| 24 to 28 | Both | Their own questions, typed live. The two pocket queries are ready: the Jetson TX2 question and the EAC-2100 Wi-Fi question. |
| 28 to 30 | Sales rep | Next step. |

The Sales view is shown from the recording. Changing server means quitting and restarting Claude Desktop,
so we do not do it live.

If time runs short, drop query 4. It is in this pack.

## 5. What the agent will not do, and how follow-ups work

It will not:

- **Quote price, stock or lead time.** The datasheets do not have them. It says so and logs the request.
- **Show an end-of-life product to a customer.** On the customer server it gives only a count, for example
  "1 end-of-life product not shown". If a customer asks for one by name, it answers with a clear "End of
  life" label. 3 of the 20 products are end of life.
- **Name a replacement for an end-of-life product.** No datasheet states a migration path.
- **Say "No" when a datasheet is silent.** It says "not in the spec table" or "not stated".
- **Rank AI performance figures that are not like for like.** TOPS and FP4 TFLOPS are different units. It
  states the basis of each TOPS figure, or says the basis is not stated.
- **Give a system the numbers of the module inside it.** A system's specs come from its own datasheet.
- **Answer from general knowledge.** Every product fact comes from the catalog built from the 20 datasheets.
- **Know who the user is.** There is no login. The mode (customer or Sales) is set by which server the
  client connects to.

How follow-ups work today:

- A follow-up is **one line in a local log file** on the demo laptop (`logs/followups.jsonl`). The line has
  the time, the mode, the question, what the user needs, the reason and the suggested owner (Sales or an
  applications engineer).
- **Nothing is sent.** There is no email, no CRM entry and no alert. A person has to open the file.
- Two things write a line: a question the datasheets cannot answer, and a customer asking about an
  end-of-life product by name.
- Where follow-ups should go for this prospect is question 5 below.

## 6. Questions for you, and assumptions

### 11 questions

1. Are these 20 datasheets the whole catalog or a sample? How many products are on their website?
2. Can partner specs (Seeed, Vecow, Aetina and others) be shown on their site, or only NVIDIA's?
3. Should website customers see end-of-life products at all? If yes, with suggested replacements?
4. Should the agent ever show price or stock? If yes, from which system?
5. Where should follow-ups go: which CRM, and do the applications engineers or Sales own them?
6. What does the Director of Applications Engineering measure today: emails a week, time to answer?
7. What did the generic chatbot vendor show them, and where did it impress or fail?
8. Which 3 questions do their applications engineers get most often? We would swap one demo query for a real
   one.
9. What does their internal Sales team need that customers must not see: part numbers, margins, lifecycle
   notes?
10. Do they quote Super mode figures as the headline spec in sales conversations?
11. Are they comfortable with the agent showing a table value next to an NVIDIA headline claim that uses a
    different unit? Query 4 does this.

### Assumptions we made

- The 20 datasheets are the only source. Nothing from the web is added.
- When a summary line and a spec table disagree, the table wins. The 4 conflicts found are listed in
  QA_Flags.
- Base mode is the default. Super mode is always named when it is quoted.
- A missing row means "not in the spec table", never "No". "Not stated" is used only when the summary does
  not mention it either.
- AI performance figures are ranked only when no stated part of the basis differs. The answer says what
  each datasheet states.
- A system's specs come from its own datasheet. Module specs are never copied into it.
- Customers never see an end-of-life product in a search or a recommendation. Sales does, labelled EOL.
- A product with no lifecycle row is treated as available and flagged for a check. This applies to 15 of
  the 20 products.
- The agent never promises price, stock or lead time.
- The prospect is comfortable with a table value shown next to a headline claim, in neutral words
  (question 11).
- The demo queries come from your message, not from the prospect's real question logs (question 8).

## 7. Likely objections from the Director of Applications Engineering

**"How do I know it does not make up a spec?"**
Every product fact comes from the catalog, and the catalog was built by code with no AI model. Each value
carries its datasheet file and page, so anyone can open the page and check. All 466 table values were found
in the text of their cited page by an automatic test. Query 1 shows this live. The model writes the
sentences, so the wording is not checked by code. The numbers and sources are.

**"What does it do when the datasheet is silent?"**
It says so. In query 3 the Aetina datasheet has no cooling row, so the system is a partial match and is not
recommended. The EAC-2100 Wi-Fi pocket query shows the same rule: "a gap in the datasheet, not a No".

**"NVIDIA says the T4000 has over 4x the AI compute of AGX Orin. Is your agent contradicting NVIDIA?"**
No. It quotes the claim, quotes the table (600 TOPS and 1,200 FP4 TFLOPS) and says the headline figure
uses FP4. It never says a claim is wrong. If they do not want this shown to customers, tell us
(question 11).

**"Will our customers be shown discontinued products?"**
Not on the customer server. A search gives only a count. If a customer asks for one by name, the answer
gives the "End of life" label, names no replacement and logs the request for Sales. Be clear that this is a
server setting, not a login.

**"Is this running on our website?"**
No. It runs in Claude Desktop on a laptop, over a catalog file. The demo shows how the agent answers from
their products. It does not show a website widget.

**"We have far more than 20 datasheets, from many vendors."**
This demo reads one layout: the three-column spec table that these 20 PDFs share. A different layout needs
work before it reads correctly. The README lists what would break. Do not promise a timeline for the full
catalog in the call. Take the question (it is question 1) and we will answer after the call.

**"Where does a follow-up go?"**
Today, into a local log file on the demo laptop. Nothing is sent to a person or a CRM. Say so plainly. Ask
where they would want it to go (question 5).

**"Our datasheets have mistakes. What then?"**
The pipeline found 4 cases where a summary line and the spec table disagree. In all 4 the summary quotes a
Super mode figure. The table value is used and the case is listed in QA_Flags. A review found 2 more cases
that the pipeline missed. They are listed in the README.

## 8. Against the generic chatbot

We do not know what the other vendor showed them (question 7). These are four things the demo shows on their
own products. Ask them to have any vendor show the same four on their datasheets.

- **"Not stated" is not "No".** Query 3: the Aetina cooling. Pocket query B: Wi-Fi on the EAC-2100.
- **Base mode and Super mode are kept apart.** Query 1: 7 W to 15 W in base mode, 7 W to 25 W in Super mode.
- **AI performance is ranked only when it is like for like.** Query 4: the basis is stated next to each TOPS
  figure, and FP4 TFLOPS is called a different unit.
- **End-of-life products stay out of customer answers.** Query 3: "1 end-of-life product not shown". The
  Sales run of the same query shows them, labelled EOL.

## 9. Dry-run checklist

Before the dry run and again before the call:

- [ ] **One server per chat.** Only the customer server is connected for the customer demo. Check that one
      catalog server shows "Running" in Claude Desktop, not two.
- [ ] **Project memory is separate**, so nothing from the account's memory reaches the project.
- [ ] **Personal instructions are cleared.**
- [ ] **The project instructions are the current `agent/system_prompt.md`.**
- [ ] **Tool approval is set** for the 5 catalog tools, so no approval prompt stops an answer.
- [ ] **The follow-up log is cleared**, so the new line from query 5 is easy to show.
- [ ] Claude Desktop was restarted after the last config change.
- [ ] One throwaway query was run, so the server is warm.
- [ ] All 5 queries were run once in separate chats, as a backup.
- [ ] Each demo query gets a new chat.
- [ ] The Jetson Orin Nano 8GB datasheet is open at page 1, for query 1.
- [ ] This pack and `demo/demo_queries.md` are open in a tab, in case a live answer fails.
