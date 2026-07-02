# Prime Partners — Take-Home Assignment

## Repo structure

```
python/invoice_utils.py       Part A — fixed invoice functions
python/test_invoice_utils.py  quick tests demonstrating the fixes
react/InvoiceList.jsx         Part B — fixed component
DESIGN.md                     Part C — RAG design answer
```

## Part A — Python bugs (`python/invoice_utils.py`)

- **SQL injection:** `get_invoices_for_client` built its query with an
  f-string, so `client_name` was interpolated directly into SQL — a value
  like `'; DROP TABLE invoices; --` would execute as SQL. Fixed by using a
  parameterized query (`cursor.execute(query, (client_name,))`) and letting
  the sqlite3 driver handle escaping.
- **Off-by-one:** `calculate_invoice_total` looped with
  `range(len(line_items) - 1)`, which skips the last item in the list —
  a 3-item invoice only summed the first 2. Fixed by iterating over every
  item directly.
- **Rounding/precision:** the original used plain floats and
  `round(total)` with no decimal places, which rounds to whole dollars
  (losing cents) and, more subtly, floats can't represent most decimal
  amounts exactly, so errors compound across many invoices. Fixed by
  switching to `Decimal` arithmetic throughout, quantized to 2 decimal
  places with `ROUND_HALF_UP` (the standard currency rounding rule).

## Part B — React issues (`react/InvoiceList.jsx`)

- **One-keystroke lag:** `handleSearch` called `setSearchTerm` and then
  immediately filtered using the `searchTerm` state variable in the same
  function call — since `setState` is async, that variable still held the
  previous render's value. Fixed by filtering against the event's `value`
  directly, and by deriving `filtered` on every render instead of keeping
  it as separate state (removes the stale-closure problem at the root
  rather than patching around it).
- **Missing `key` prop:** list items had no `key`, forcing React into
  index-based reconciliation, which causes incorrect item reuse/flicker as
  the filtered list changes. Fixed by keying on `inv.id`.

## Assumptions

- Invoice `amount`/`total` values may arrive as floats or strings (e.g.
  from JSON); they're converted via `str()` before wrapping in `Decimal`
  to avoid inheriting float imprecision.
- The `invoices` table roughly matches `invoices(client_name, total, ...)`
  — exact schema wasn't specified, so `get_invoices_for_client` just
  selects on `client_name`.
- Each invoice object has a stable unique `id` field, used as the React
  `key`.

## What I'd do differently with more time

- Add more edge-case tests (zero-item invoices, negative amounts,
  non-standard tax rates) and a couple of React tests (e.g. React Testing
  Library) covering the search-lag fix.
- Debounce the search input so filtering doesn't run on every keystroke
  once the list is large.
- For Part C, prototype the SQL-routing layer for numeric/aggregation
  questions rather than leaving it as a design sketch.

See [DESIGN.md](./DESIGN.md) for the full Part C answer.
