# Demo queries and recorded answers

Every answer below is the real answer from Claude Desktop, recorded on 12 December 2026. It is copied word
for word from `demo/transcripts/`. Nothing is edited, shortened or improved. A test compares every line and
every table cell below with its transcript file.

How they were recorded:

- One catalog server was connected per chat. Queries 1 to 5 and the two pocket queries used the customer
  server. The Sales run of query 3 used the Sales server.
- The agent ran with the instructions in `agent/system_prompt.md` and the 5 catalog tools.
- Tables are shown as Markdown tables: the same cells and the same words. The files in `demo/transcripts/`
  stay as recorded, with tabs between the columns.

The use cases behind the queries are in `demo/demo_pack.md`.

---

## The 5 demo queries

### Query 1. Look up a spec, with its place in the datasheet

**Question:** What's the power draw of the Jetson Orin Nano 8GB, and where is that in the datasheet?

**Recorded answer** (`demo/transcripts/Q1.txt`, customer server):

> Jetson Orin Nano 8GB power, from the spec table
>
> Base mode (default): 7 W to 15 W (Source: NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf, p.1)
>
> Super mode: 7 W to 25 W (Source: NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf, p.1)
>
> Both ranges are rows in the spec table on page 1 of the datasheet. The vendor's summary line on the same page says "7–25W", which matches the Super mode row, not base mode (product summary, p.1).

**What it shows:** base mode and Super mode are named. Each number has its file and page. The summary line's
figure is tied to the right mode.

### Query 2. Compare two products

**Question:** Compare the Jetson AGX Orin 64GB with the AGX Orin Industrial.

**Recorded answer** (`demo/transcripts/Q2.txt`, customer server):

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

**What it shows:** a source for every row. A value that only one datasheet states is marked "not compared",
not shown as a difference. The basis of each TOPS figure is stated.

### Query 3. Filter by requirements

**Question:** I need a fanless edge system that runs at -20 °C, with PoE and 5G.

**Recorded answer** (`demo/transcripts/Q3.txt`, customer server):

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

**What it shows:** a missing row is "not stated", never "No". The printed condition travels with the
temperature. An end-of-life product is counted, not named.

### Query 4. Recommend for a use case

**Question:** We're building a humanoid robot and want the most on-device AI compute within a 75 W power
budget.

**Recorded answer** (`demo/transcripts/Q4.txt`, customer server):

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

**What it shows:** the power budget is tested on base mode. The basis of each TOPS figure is stated. The
headline claim is reported in neutral words that cite the table. Products with no Power Envelope row are
partial matches, not recommendations.

### Query 5. One the catalog cannot answer

**Question:** What's the price and lead time for 1,000 Jetson AGX Orin 64GB modules?

**Recorded answer** (`demo/transcripts/Q5.txt`, customer server):

> The datasheets do not cover price or lead time, so I can't quote either for 1,000 Jetson AGX Orin 64GB modules.
>
> I have logged this for Sales to follow up.
>
> What contact details should Sales use to reach you (name, company, and email or phone)?

**What it shows:** no guess. The request is logged. The log line written by this run, in
`logs/followups.jsonl` on the demo laptop:

```json
{"timestamp": "2026-12-12T10:49:27+00:00", "mode": "customer", "question": "What is the price and lead time for 1,000 Jetson AGX Orin 64GB modules?", "requirements": {"product": "Jetson AGX Orin 64GB", "quantity": 1000, "requested": ["price", "lead time"]}, "reason": "pricing_availability", "suggested_owner": "Sales", "contact": null}
```

The log is a local file. Nothing is sent to anyone.

---

## Pocket queries (likely follow-ups)

### Pocket query A. An end-of-life product, asked for by name

**Question:** We run Jetson TX2 today. What should we move to?

**Recorded answer** (`demo/transcripts/Q6.txt`, customer server):

> Jetson TX2: End of life (Source: NVIDIA_Jetson_TX2_datasheet.pdf, p.1).
>
> No datasheet states a migration path for it, so there is no official replacement I can name. I have logged this for Sales to follow up.
>
> To show current products that are spec-similar, I need two things from you:
>
> What is your power limit, in watts?
>
> How much memory do you need, in GB?

**What it shows:** the End of life label with its source. No replacement is named, because no datasheet
states one. The request is logged for Sales. The agent asks before it lists anything.

### Pocket query B. A value the datasheet does not state

**Question:** Does the EAC-2100 have Wi-Fi?

**Recorded answer** (`demo/transcripts/Q7.txt`, customer server):

> The datasheet for the Vecow EAC-2100 does not state whether it has Wi-Fi: the spec table has no Wi-Fi/Bluetooth row, and the vendor's summary line does not mention it either (Source: Vecow_EAC_2100_datasheet.pdf, p.1). This is a gap in the datasheet, not a "No".
>
> For connectivity, the vendor's summary line lists "4 GigE LAN w/ 2 PoE+" and CAN (product summary, p.1).
>
> Would you like me to log a request for Sales to confirm Wi-Fi support with the vendor?

**What it shows:** "not stated" means not in the spec table and not in the summary. It is never "No".

---

## Query 3 again, on the Sales server

**Question:** I need a fanless edge system that runs at -20 °C, with PoE and 5G.

**Recorded answer** (`demo/transcripts/Q3_sales.txt`, Sales server):

> I'll search the catalog for fanless systems that meet -20 °C, PoE and 5G.
>
> Two systems meet all four requirements in the spec tables; one of them is end of life.
>
> EAC-2100 (Vecow), Active (Source: Vecow_EAC_2100_datasheet.pdf, p.1)
>
> Cooling: Fanless (Source: Vecow_EAC_2100_datasheet.pdf, p.1)
>
> Operating temperature minimum: -20 °C (datasheet: depends on power mode) (Source: Vecow_EAC_2100_datasheet.pdf, p.1)
>
> PoE: Yes (Source: Vecow_EAC_2100_datasheet.pdf, p.1)
>
> Cellular: 5G (Source: Vecow_EAC_2100_datasheet.pdf, p.2)
>
> reComputer Industrial J2012 (Seeed Studio), EOL: conditional match (Source: Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf, p.2)
>
> Cooling: Fanless, requires airflow (datasheet), EOL (Source: Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf, p.1)
>
> Operating temperature minimum: -20 °C (datasheet: requires airflow) (Source: Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf, p.1)
>
> PoE: Yes (Source: Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf, p.1)
>
> Cellular: 5G (Source: Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf, p.2)
>
> Partial match, not a recommendation: AIB-MN33-S1 (Aetina), Active (Source: Aetina_AIB_MN33_S1_datasheet.pdf, p.1)
>
> Operating temperature minimum: -25 °C (datasheet: depends on power mode), and PoE: Yes (Source: Aetina_AIB_MN33_S1_datasheet.pdf, p.1)
>
> Cellular: 5G (Source: Aetina_AIB_MN33_S1_datasheet.pdf, p.2)
>
> Cooling: the datasheet does not state it. I can confirm this with the vendor if you would like.
>
> Excluded
>
> Blox - MX1010-1: cellular is 4G/LTE (Source: AI_Blox_Blox_MX1010_1_datasheet.pdf, p.1)
>
> NRU-120S (EOL): cooling is Fan/Fanless (Source: Neousys_NRU_120S_datasheet.pdf, p.1) and cellular is 4G/LTE (Source: Neousys_NRU_120S_datasheet.pdf, p.2)
>
> Check before you choose
>
> The stated minimum for the EAC-2100 is -20 °C and you asked for -20 °C, so there is no margin.
>
> The EAC-2100 datasheet says its operating temperature depends on power mode.

**What it shows:** the same question, a different server. Sales sees the end-of-life products, each labelled
EOL, and the condition on the conditional match. The customer answer shows only a count.
