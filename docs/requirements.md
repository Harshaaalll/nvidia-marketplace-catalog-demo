# Requirements checklist (paraphrased from the brief)

The original brief is in `docs/brief_original.md`. If anything here disagrees with it, the original wins.

## The situation
- Rapidflare builds AI agents for electronics and industrial companies. Engineers and customers ask questions;
  the agent answers from the company's product catalog and documents.
- Before a prospect signs, Sales asks an FDE to build a demo agent on the prospect's own products. Sales and the
  FDE show it on a live call. A strong demo wins the deal.
- Chain: Datasheet (one product's PDF) -> Catalog (a table you design: one row per product, exact values to
  filter and compare) -> Agent (answers from the company's own product data, e.g. "which part fits my design?")
  -> Demo (the agent on the prospect's products, shown live).

## The prospect and the request from Sales
- Prospect: NVIDIA Marketplace. Not signed yet. Sells NVIDIA Jetson modules and partner systems built on them.
- On the call: their Director of Applications Engineering plus 2 people from their Sales team.
- When: a 30-minute demo call next Thursday. Sales wants a dry run on Tuesday.
- Problem: their applications engineers (AEs) spend most of the day answering the same questions from
  distributors and customers: which product fits a spec, how two products compare, where a value is in the
  datasheet. Website customers find it hard to pick the right product, so they email instead.
- Users: mainly customers on their website; also internal use by their Sales team.
- Products: about 20 datasheets (NVIDIA Jetson modules and some partner systems).
- Competition: they are also evaluating a generic chatbot vendor, so the demo must show real product understanding.

## Part I: build the catalog (about 60 min)
1. Understand the datasheets: decide which information matters for the agent, and explain why.
2. Build an ingestion pipeline that turns the PDFs into one Excel catalog.

## Part II: build the demo (about 50 min)
3. Set up an agent on any platform (Claude, ChatGPT, or an agent framework), give it the collected
   information, and prompt it to behave like Rapidflare's agent. Prove what it can do.
   Write 5 demo queries, each of a different type (examples: look up a spec, compare products, filter by
   requirements, recommend for a use case, and one the catalog cannot answer). Record the answer to each.
4. Package everything into the Demo Pack.

## Part III: present it (about 60 min)
5. Record two Looms, about 5 minutes each.
   - Loom 1 (for Rapidflare, screen share): your approach (datasheets -> code -> catalog -> agent); what did not
     work (where the pipeline, catalog or agent fell short, and what you would change in each); automation (what
     you could automate further, and how). Short points are enough.
   - Loom 2 (for the prospect's team, as if live): the agent on their products, using their own catalog; which of
     their problems it solves; proof (results of a few demo queries); why they should choose our agent.

## What to hand in
1. Demo Pack: a doc, PDF or link the Sales rep reads before the call. Must include:
   - Catalog: a link to the Excel catalog the code produced (its format is explained in the README).
   - Demo queries: the use cases identified for this company, and 5 demo queries of different types based on
     them, each with its answer.
   - Questions and assumptions: questions you would ask the Sales rep, and assumptions made where you did not know.
2. Ingestion pipeline: a GitHub repo with the code, the Excel catalog it produced, and a README. The PDFs need not
   be included.
3. Two Looms (about 5 minutes each).

## Pipeline rules
1. Input: the 20 datasheet PDFs. They cover several product lines, and some specs apply only to some products.
2. Output: one Excel catalog, produced in a single run. You design the columns.
3. No LLM or AI model anywhere between PDFs in and Excel out. AI may be used freely to WRITE the code.
4. Record the source of every value: the datasheet and the page it came from.

## README must include
- How to run it.
- A diagram of the end-to-end workflow.
- The catalog format designed, and why it was chosen.
- Where extraction fell short, what would break if the datasheets came in a different layout, and where an LLM
  would have helped.
- What was noticed when reviewing the catalog, and anything you would change about its structure.

## Submission
- Through the form on the take-home page: GitHub repo link, Loom 1 link, Loom 2 link, Demo Pack link, plus an
  optional note. The repo must be openable (public, or private with their reviewer added on request).
- Loom links: Loom, unlisted YouTube or Google Drive; anyone with the link must be able to open them.
- Deadline: 14 December, 6 PM IST (from the recruiter's email). Reviews happen on a rolling basis.

## What they score
- Clear, organised and energetic communication in the Looms and the Demo Pack.
- An ingestion pipeline that turns the datasheets into an accurate catalog.
- Good judgment in how the catalog is designed.
- A realistic plan for what to automate if this had to be done for many companies.
- Demo queries that match what this company's users would really ask.

## Spirit of the brief
- Use AI heavily everywhere (code, understanding the products, brainstorming queries, reviewing work), except
  inside the ingestion pipeline.
- Treat it as a billion-dollar problem: every electronics company has thousands of datasheets and engineers who
  answer the same questions from them all day.
