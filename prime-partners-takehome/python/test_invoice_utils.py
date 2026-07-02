from decimal import Decimal
from invoice_utils import calculate_invoice_total, apply_bulk_discount


def test_calculate_invoice_total_includes_all_line_items():
    line_items = [
        {"description": "Consulting", "amount": 1000.00},
        {"description": "Travel", "amount": 250.50},
        {"description": "Materials", "amount": 99.99},
    ]
    # subtotal = 1350.49, tax @18% = 243.0882, total = 1593.5782 -> 1593.58
    total = calculate_invoice_total(line_items, tax_rate=Decimal("0.18"))
    assert total == Decimal("1593.58"), f"Got {total}"


def test_calculate_invoice_total_empty_list():
    assert calculate_invoice_total([]) == Decimal("0.00")


def test_apply_bulk_discount():
    invoices = [{"total": Decimal("100.00")}, {"total": Decimal("200.00")}]
    result = apply_bulk_discount(invoices, 10)
    assert result[0]["total"] == Decimal("90.00")
    assert result[1]["total"] == Decimal("180.00")


if __name__ == "__main__":
    test_calculate_invoice_total_includes_all_line_items()
    test_calculate_invoice_total_empty_list()
    test_apply_bulk_discount()
    print("All tests passed.")
