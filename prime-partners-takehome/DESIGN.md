# Part C — RAG Design Question

## 1. Chunking strategy

Prose (contract clauses, expense report narratives) is chunked semantically —
by section or paragraph, roughly 300–500 tokens with a small overlap, so a
chunk boundary doesn't split a clause or sentence in half.

Tables need different handling. Flattening a table into a prose-style chunk
loses the row/column relationships that give the numbers meaning — "Q2",
"Vendor X", and "$14,200" need to stay linked together, not float as
disconnected tokens in a wall of text. Instead:

- Extract tables as structured data (rows as JSON, or markdown with the
  header row repeated for every data row so context survives chunking).
- Where possible, keep the structured data in a queryable store (e.g. a SQL
  table of line items) rather than relying purely on vector search for it.
- If chunking table rows individually, prepend the column headers to each
  row-chunk so a lone row is still interpretable out of context.

Scanned PDFs go through OCR first. OCR output should be flagged/tagged as
such downstream, since it's the most likely source of digit-transcription
errors — worth surfacing that provenance when the model cites a number.

## 2. Walkthrough: "What did we spend with Vendor X in Q2?"

This is a structured aggregation question dressed up as natural language.
Pure "retrieve top-k chunks and summarize" is risky here — it can miss line
items or double-count.

Proposed flow:
1. Parse intent: vendor = X, metric = spend, period = Q2.
2. If a structured backing store exists (invoices/expenses table), route
   this to a direct SQL query rather than vector search — this is a
   computation, not a retrieval task.
3. Use RAG over the unstructured corpus (contracts, correspondence) to pull
   in *context* — e.g. contract terms with Vendor X — not to compute totals.
4. Have the model present the SQL-derived number along with citations to
   the specific invoices that were summed, so the answer is auditable.
5. Do the arithmetic in code, not in the model — the model presents a
   verified result rather than eyeballing a sum from retrieved text.

## 3. Biggest failure mode I'd worry about

**Silent numeric hallucination.** The model can retrieve a partial or
mostly-relevant set of chunks and confidently state a total that's wrong —
a missed invoice, a mis-added figure, or a plausible-sounding fabricated
number — with nothing visibly flagging it as unreliable. In a finance
context, a confident wrong answer is worse than an obvious "I don't know."

Mitigation:
- Never let the LLM freely do arithmetic on retrieved numbers — force
  structured extraction with citations, then compute the sum in code.
- Add a coverage/confidence check: if retrieval found N invoices, state
  that explicitly ("Found 4 invoices for Vendor X in Q2") so a user can
  sanity-check completeness rather than assuming the answer is exhaustive.
- Prefer routing well-defined aggregation questions to the structured
  store entirely, reserving RAG-over-text for qualitative/contextual
  questions where exact recall matters less.
