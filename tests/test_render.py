import unittest

from persian_invoice import Invoice, render_html


def sample_invoice(**overrides):
    data = {
        "number": "1001",
        "date": "2024-03-20",
        "seller": {"name": "فروشگاه نمونه", "phone": "02100000000"},
        "buyer": {"name": "خریدار نمونه"},
        "items": [
            {"description": "کالای نمونه", "quantity": 2, "unit_price": 450000}
        ],
        "discount_percent": 5,
        "vat_percent": 10,
    }
    data.update(overrides)
    return Invoice.from_dict(data)


class TestRender(unittest.TestCase):
    def test_rtl_document_with_persian_digits(self):
        document = render_html(sample_invoice())
        self.assertIn('<html lang="fa" dir="rtl">', document)
        self.assertIn("فاکتور فروش", document)
        self.assertIn("۹۰۰٬۰۰۰", document)  # subtotal in Persian digits
        self.assertIn("۱ فروردین ۱۴۰۳", document)  # Jalali date
        self.assertIn("@media print", document)

    def test_grand_total_shown(self):
        # 900000 - 5% = 855000; +10% VAT = 940500
        document = render_html(sample_invoice())
        self.assertIn("۹۴۰٬۵۰۰ تومان", document)
        self.assertIn("مالیات بر ارزش افزوده (۱۰٪)", document)

    def test_user_text_is_escaped(self):
        invoice = sample_invoice(
            items=[
                {
                    "description": "<script>alert(1)</script>",
                    "quantity": 1,
                    "unit_price": 1000,
                }
            ]
        )
        document = render_html(invoice)
        self.assertNotIn("<script>alert(1)</script>", document)
        self.assertIn("&lt;script&gt;", document)

    def test_jalali_date_override(self):
        document = render_html(sample_invoice(jalali_date="۹ دی ۱۴۰۵"))
        self.assertIn("۹ دی ۱۴۰۵", document)


if __name__ == "__main__":
    unittest.main()
