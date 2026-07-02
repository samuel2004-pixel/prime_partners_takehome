import React, { useState } from "react";

/**
 * Bugs fixed:
 *
 * 1. One-keystroke lag: the original called setSearchTerm(e.target.value)
 *    and then immediately filtered using the `searchTerm` state variable.
 *    setState is async, so `searchTerm` inside that same function call
 *    still held the PREVIOUS render's value, making the filtered list
 *    always one keystroke behind. Fixed by filtering directly against
 *    the local `value` from the event instead of the stale state.
 *
 *    (Also removed the separate `filtered` state entirely and derive it
 *    on every render instead — this avoids the "two sources of truth
 *    that can get out of sync" problem at its root, rather than just
 *    patching the symptom.)
 *
 * 2. Missing key prop: <li> elements were rendered without a `key`,
 *    which forces React to fall back to index-based reconciliation.
 *    That causes incorrect item reuse / flicker whenever the list
 *    reorders or shrinks (exactly what happens here on every
 *    keystroke as the filter changes). Fixed by using a stable unique
 *    id per invoice.
 *
 *    Assumption: each invoice object has a unique `id` field. If your
 *    data doesn't guarantee that, `clientName` combined with an index
 *    or another unique field could be used instead, but a real id is
 *    strongly preferred.
 */
function InvoiceList({ invoices }) {
  const [searchTerm, setSearchTerm] = useState("");

  const filtered = invoices.filter((inv) =>
    inv.clientName.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleSearch = (e) => {
    setSearchTerm(e.target.value);
  };

  return (
    <div>
      <input
        type="text"
        placeholder="Search by client..."
        value={searchTerm}
        onChange={handleSearch}
      />
      <ul>
        {filtered.map((inv) => (
          <li key={inv.id}>
            {inv.clientName} — ${inv.total}
          </li>
        ))}
      </ul>
    </div>
  );
}

export default InvoiceList;
