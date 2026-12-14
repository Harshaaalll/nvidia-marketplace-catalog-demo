# Loom outlines

Two recordings, about 4:30 each. These are outlines, not word-for-word scripts. Speak from the bullets.

Every number below comes from the build log, the tests or the recorded transcripts of 12 December 2026.
The Rapidbench figures were read from Rapidflare's own page on 12 December 2026 (version 0.0.4).

## Before recording

- Claude Desktop is connected to one server only: the customer server.
- The project instructions are the current `agent/system_prompt.md`. Project memory is separate. Personal
  instructions are cleared. Tool approval is set for the 5 catalog tools.
- The follow-up log is cleared, so the new line from query 5 is easy to show.
- Run one throwaway query so the server is warm.
- Run all five queries once in separate chats, as a backup.
- Open in tabs: the Excel catalog, the README diagram, `demo/demo_queries.md`, the Jetson Orin Nano 8GB
  datasheet at page 1, the follow-up log file.
- Check the recording limit of the Loom plan.
- Hide the Claude Desktop sidebar, or record only the chat area, so no other chat title shows.
- Turn Windows notifications off.
- Time queries 3, 1 and 5 before recording. If one takes more than about 25 seconds, pause the recording
  while it runs and say so on camera.

---

## Loom 1: the solution (for Rapidflare), about 4:30

Say only 5 numbers aloud. They are marked **[say]** below: 20 PDFs, 652 values, 466 of 466, 73 of 134 and
9 of 15. Every other number stays on screen and is not spoken.

### 0:00 to 0:20. One line
- **[say]** 20 datasheet PDFs in. One sourced Excel catalog out, with no AI model in between. An agent on
  top that Sales can demo live.
- I will also show where it falls short.

### 0:20 to 1:15. Approach: from the datasheets to the code
Screen: the README diagram.
- I read the PDFs first. All 20 share one layout: a title, a summary paragraph, then a three-column spec
  table.
- The pipeline reads the title, the summary and every table row with its page. 20 PDFs, 25 pages.
- A dictionary in one config file maps 77 printed attribute names to keys, units and types. 0 are unmapped.
- **[say]** Everything becomes one list of facts: 652 values. Each has its file, its page and how it was
  read. On screen: 466 from tables, 91 from summaries, 95 derived.
- One command builds the workbook. Two builds give the same file bytes.
- How AI was used: AI wrote the code and the tests under my decisions file, and a separate review pass
  checked it. No AI runs inside the pipeline, and a test enforces this.

### 1:15 to 2:00. Catalog design
Screen: the Excel file. Products, then Sources, then QA_Flags.
- Products is the wide table for filtering. Sources has the same grid with a file and page per cell. Facts
  is the full list behind both.
- Two traps in these datasheets shaped the design:
  - Base mode and Super mode. A summary often quotes the Super mode figure. The pipeline found 4 such
    conflicts. The table wins and the conflict is flagged.
  - AI performance is not like for like. 15 products have a base-mode TOPS row. 2 state the basis in the
    table, 4 only in the summary, 9 nowhere.
- A blank cell means "no row in the spec table". It never means "No".
- 89 QA flags, each marked for customers (10) or for Sales (79).
- The Rapidbench page lists problems that also showed up in these 20 datasheets: a spec that changes with
  power mode, a missing value that means "unknown" and not "no", and sources that disagree. Its query types
  include selection and compare, which are my queries 3 and 2.

### 2:00 to 2:40. The agent
Screen: one recorded answer (query 3) and the tool list.
- Code decides, the model explains. Five tools over the catalog filter, compare and rank. The model only
  words the answer.
- Customer mode and Sales mode are two servers. The customer server never lists an end-of-life product.
- **[say]** A test looks for every table value in the text of its cited page: 466 of 466 are found.
  On screen: 169 tests pass.
- 8 answers were recorded in Claude Desktop: the 5 demo queries, 2 pocket queries and the Sales run of
  query 3.

### 2:40 to 3:45. What did not work, and what I would change
Lead with the template point.
- **Pipeline.** The parser fits one layout. All 20 PDFs share it, so it reads every table row. A different
  layout would break it: one column per variant, merged cells, scans. And the summary paragraphs are only
  partly read. **[say]** 73 of 134 clauses are touched by no pattern. On screen: a review found 2
  summary-vs-table conflicts that the pipeline missed.
  - Change: a layout profile per vendor in config, and a reader for free text that sits behind a check.
- **Catalog.** The basis of a TOPS figure is one text column. **[say]** 9 of 15 products state no basis.
  On screen: the Products sheet is sparse, with 645 of 1,900 cells filled, and 15 of 20 products have no
  lifecycle row.
  - Change: store the basis as two columns, precision and sparsity. Make lifecycle a required field that
    comes from the customer's own product system.
- **Agent.** Three things, all seen while recording:
  - The mode is a server setting, not a signed-in user. And Claude Desktop is not the prospect's website.
    - Change: tie the mode to a signed-in user in a real deployment.
  - In the first transcripts the answers criticised the customer and added advice. The client's personal
    instructions and account memory had reached the project. The facts and sources were right. The voice
    was not. Fixed by separating project memory, clearing personal instructions and adding voice and length
    rules.
    - Change: run the agent in a client whose settings we control.
  - The client blocked the follow-up tool until its description said exactly what it does: one line in a
    local file, nothing sent.
    - Change: describe every tool by what it does, and test the description. That test now exists.

### 3:45 to 4:30. Automation: proposed, not built
Say first: nothing in this part is built.
- The work that does not scale is per customer: learning the layout, mapping attribute names, reviewing the
  catalog.
- Proposed: an LLM drafts the layout profile and the attribute mappings as a config change. A person
  approves it. Code still extracts the values.
- A gate rejects any value that is not found word for word on its cited page. The same check already runs
  here as a test.
- The attribute dictionary is shared, so each new customer adds less.
- Later, behind the same gate: reading the summary free text, such as the 73 untouched clauses.
- It is not hands-off. A person approves the mapping and samples the result.
- Rapidbench, Rapidflare's benchmark of frontier AI models (version 0.0.4): 116 product queries. Leading
  models reached about 17% with no tools and about 48% with web search. About 92% through the Rapidflare
  MCP. The Rapidflare agent scored 95%.

---

## Loom 2: the demo call (for the prospect's team), about 4:30

Speak to the Director of Applications Engineering and the two people from their Sales team.

### 0:00 to 0:30. Their problem, in their words
- Your applications engineers answer the same questions all day: which product fits a spec, how two
  products compare, where a value is in the datasheet.
- Your customers find it hard to pick on the website, so they email.
- This is an agent on your own 20 datasheets. It is a demo on my laptop, not on your website.

### 0:30 to 1:35. Query 3, typed live: filter by requirements
Type: "I need a fanless edge system that runs at -20 °C, with PoE and 5G."
- The match: Vecow EAC-2100, with a file and page on every line.
- The condition travels with the value: "-20 °C (datasheet: depends on power mode)".
- The Aetina AIB-MN33-S1 is a partial match. Its datasheet does not state the cooling type. The agent says
  "not stated". It does not say "No", and it does not recommend it.
- The last line: "1 end-of-life product not shown." A customer sees a count, never the product.

### 1:35 to 2:00. The same question for your Sales team
Screen: the recorded Sales answer in `demo/demo_queries.md`. Say it was run before the recording, on the
Sales server.
- Sales sees the end-of-life system, labelled EOL, with its condition: "Fanless, requires airflow".
- The rule is in the server, not in a prompt.

### 2:00 to 2:40. Query 1, live: look up a spec
Type: "What's the power draw of the Jetson Orin Nano 8GB, and where is that in the datasheet?"
- Base mode: 7 W to 15 W. Super mode: 7 W to 25 W. Both on page 1.
- Open the PDF at page 1 and show the two rows.
- The summary line on that page says "7–25W". The agent says this is the Super mode figure.

### 2:40 to 3:20. Query 5, live: a question the datasheets cannot answer
Type: "What's the price and lead time for 1,000 Jetson AGX Orin 64GB modules?"
- It does not guess. "The datasheets do not cover price or lead time."
- It logs the request for Sales and asks for contact details.
- Open the follow-up log and show the new line. Say plainly: today this is a file on this laptop. Nothing is
  sent to anyone.

### 3:20 to 3:55. Proof
- Every number in these answers has a datasheet file and page.
- The catalog behind it: 20 products, 652 values, built by code with no AI model. All 466 table values were
  found in the text of their cited page by an automatic test.
- Two more recorded answers are in the Demo Pack: a comparison of two AGX Orin modules with a source per row,
  and a recommendation within a 75 W budget.

### 3:55 to 4:30. Why Rapidflare, and the next step
- Four things you saw, on your own products: "not stated" is not "No"; base mode and Super mode are kept
  apart; AI performance is ranked only when it is like for like; end-of-life products stay out of customer
  answers. Ask any vendor to show you the same four on your datasheets.
- Rapidflare's own line: "Grounded in your documentation, with a source on every line."
- Rapidbench, Rapidflare's benchmark of frontier AI models (version 0.0.4): 116 product queries. Leading
  models reached about 17% with no tools and about 48% with web search. About 92% through the Rapidflare
  MCP. The Rapidflare agent scored 95%.
- Next step, as a question: send us your full datasheet set and the three questions your engineers get most
  often, and we run this on your real catalog.
