import sqlite3
from decimal import Decimal, ROUND_HALF_UP


def get_invoices_for_client(client_name, db_path="invoices.db"):
    """Fetch all invoices for a given client.

    Bug fixed: SQL injection. The original built the query with an
    f-string, so a client_name like `'; DROP TABLE invoices; --` would be
    executed as SQL. Using a parameterized query lets the sqlite3 driver
    handle escaping safely.
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    query = "SELECT * FROM invoices WHERE client_name = ?"
    cursor.execute(query, (client_name,))
    return cursor.fetchall()


def calculate_invoice_total(line_items, tax_rate=Decimal("0.18")):
    """
    line_items: list of dicts like {"description": "...", "amount": 1050.50}
    Returns the total including tax, as a Decimal rounded to 2 places.

    Bugs fixed:
    1. Off-by-one: the original looped with
       `range(len(line_items) - 1)`, which skips the last item in the
       list entirely. Now iterates over every item.
    2. Precision/rounding: the original used plain floats and
       `round(total)` (no decimal places), which both silently drops
       cents and accumulates float rounding error across many invoices.
       Now uses Decimal throughout and rounds to 2 decimal places with
       ROUND_HALF_UP, which is the standard convention for currency.

    Assumption: incoming `amount` values may be floats or strings (e.g.
    from JSON). They're converted via str() before wrapping in Decimal,
    since Decimal(float) would bake in the float's existing imprecision
    (e.g. Decimal(1050.50) != Decimal("1050.50")).
    """
    if not isinstance(tax_rate, Decimal):
        tax_rate = Decimal(str(tax_rate))

    subtotal = Decimal("0")
    for item in line_items:
        subtotal += Decimal(str(item["amount"]))

    tax = subtotal * tax_rate
    total = subtotal + tax
    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def apply_bulk_discount(invoices, discount_percent):
    """
    Applies a discount to a batch of invoices.
    Mutates and returns the list.

    Not one of the three flagged bugs, but tightened for consistency:
    uses Decimal so the discount math doesn't reintroduce float error
    on top of the fix above. Assumes invoice["total"] is already a
    Decimal (e.g. produced by calculate_invoice_total) or a value that
    can be cleanly converted via str().
    """
    if not isinstance(discount_percent, Decimal):
        discount_percent = Decimal(str(discount_percent))

    for invoice in invoices:
        current_total = Decimal(str(invoice["total"]))
        discount = (current_total * discount_percent / Decimal("100"))
        invoice["total"] = (current_total - discount).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
    return invoices
