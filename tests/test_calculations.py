import unittest
from decimal import Decimal

from persian_invoice import Invoice


def make_invoice(**overrides):
    data = {
        "seller": {"name": "فروشنده نمونه"},
        "buyer": {"name": "خریدار نمونه"},
        "items": [
            {"description": "کالا", "quantity": 2, "unit_price": 100000},
            {"description": "خدمت", "quantity": 1, "unit_price": 50000},
        ],
        "vat_percent": 10,
    }
    data.update(overrides)
    return Invoice.from_dict(data)


class TestCalculations(unittest.TestCase):
    def test_subtotal_and_vat(self):
        totals = make_invoice().totals()
        self.assertEqual(totals.subtotal, Decimal(250000))
        self.assertEqual(totals.discount, Decimal(0))
        self.assertEqual(totals.taxable, Decimal(250000))
        self.assertEqual(totals.vat, Decimal(25000))
        self.assertEqual(totals.total, Decimal(275000))

    def test_percent_discount_applies_before_vat(self):
        totals = make_invoice(discount_percent=10).totals()
        self.assertEqual(totals.discount, Decimal(25000))
        self.assertEqual(totals.taxable, Decimal(225000))
        self.assertEqual(totals.vat, Decimal(22500))
        self.assertEqual(totals.total, Decimal(247500))

    def test_fixed_discount_amount(self):
        totals = make_invoice(discount_amount=50000).totals()
        self.assertEqual(totals.discount, Decimal(50000))
        self.assertEqual(totals.total, Decimal(220000))

    def test_percent_and_fixed_discount_combine(self):
        totals = make_invoice(discount_percent=10, discount_amount=5000).totals()
        self.assertEqual(totals.discount, Decimal(30000))
        self.assertEqual(totals.taxable, Decimal(220000))

    def test_rounding_half_up(self):
        invoice = make_invoice(
            items=[{"description": "کالا", "quantity": 1, "unit_price": 999}]
        )
        totals = invoice.totals()
        self.assertEqual(totals.vat, Decimal(100))  # 99.9 -> 100
        self.assertEqual(totals.total, Decimal(1099))

    def test_fractional_quantity_line_rounding(self):
        invoice = make_invoice(
            items=[{"description": "پارچه", "quantity": "1.5", "unit_price": 333}],
            vat_percent=0,
        )
        self.assertEqual(invoice.totals().subtotal, Decimal(500))  # 499.5 -> 500

    def test_zero_vat(self):
        totals = make_invoice(vat_percent=0).totals()
        self.assertEqual(totals.vat, Decimal(0))
        self.assertEqual(totals.total, totals.subtotal)

    def test_discount_may_not_exceed_subtotal(self):
        with self.assertRaises(ValueError):
            make_invoice(discount_amount=999999)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            make_invoice(items=[])
        with self.assertRaises(ValueError):
            make_invoice(items=[{"description": "x", "quantity": 0, "unit_price": 1}])
        with self.assertRaises(ValueError):
            make_invoice(items=[{"description": "x", "quantity": 1, "unit_price": -5}])
        with self.assertRaises(ValueError):
            make_invoice(vat_percent=150)
        with self.assertRaises(ValueError):
            make_invoice(seller={})
        with self.assertRaises(ValueError):
            make_invoice(date="30-12-2026")


if __name__ == "__main__":
    unittest.main()
