import datetime
import unittest
from decimal import Decimal

from persian_invoice import format_jalali_date, format_money, gregorian_to_jalali
from persian_invoice.numbers import format_quantity


class TestJalali(unittest.TestCase):
    def test_known_anchors(self):
        self.assertEqual(
            gregorian_to_jalali(datetime.date(2024, 3, 20)), (1403, 1, 1)
        )
        self.assertEqual(
            gregorian_to_jalali(datetime.date(2025, 3, 21)), (1404, 1, 1)
        )
        self.assertEqual(
            gregorian_to_jalali(datetime.date(1979, 2, 11)), (1357, 11, 22)
        )
        self.assertEqual(
            gregorian_to_jalali(datetime.date(2026, 12, 30)), (1405, 10, 9)
        )

    def test_format(self):
        self.assertEqual(
            format_jalali_date(datetime.date(2024, 3, 20)), "۱ فروردین ۱۴۰۳"
        )


class TestNumbers(unittest.TestCase):
    def test_format_money(self):
        self.assertEqual(format_money(1234567), "۱٬۲۳۴٬۵۶۷ تومان")
        self.assertEqual(format_money(0, currency=""), "۰")
        with self.assertRaises(ValueError):
            format_money(Decimal("1.5"))

    def test_format_quantity(self):
        self.assertEqual(format_quantity(2), "۲")
        self.assertEqual(format_quantity(Decimal("1.5")), "۱٫۵")


if __name__ == "__main__":
    unittest.main()
