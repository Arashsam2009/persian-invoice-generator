# فاکتورساز فارسی (Persian Invoice Generator)

ابزار ساده و متن‌باز برای ساخت **فاکتور فارسی راست‌چین و آماده چاپ** از یک فایل JSON؛ با پایتون خالص (فقط standard library) و بدون هیچ dependency.

- ورودی JSON: فروشنده، خریدار، اقلام، تخفیف و مالیات بر ارزش افزوده
- خروجی HTML راست‌چین با اعداد فارسی و تاریخ جلالی — در مرورگر باز کنید و چاپ یا PDF بگیرید
- محاسبه دقیق با `Decimal` و گرد کردن half-up به تومان کامل
- تبدیل تاریخ میلادی به جلالی داخلی، بدون کتابخانه خارجی

## اجرا

```bash
python3 generate_invoice.py examples/invoice.json -o invoice.html
# یا:
python3 -m persian_invoice examples/invoice.json -o invoice.html
```

بعد `invoice.html` را در مرورگر باز کنید و با Ctrl+P چاپ یا PDF ذخیره کنید.

## قالب JSON ورودی

```json
{
  "number": "1001",
  "date": "2026-12-30",
  "due_date": "2027-01-14",
  "seller": {"name": "فروشگاه نمونه", "address": "تهران، ...", "phone": "02100000000"},
  "buyer": {"name": "خریدار نمونه"},
  "items": [
    {"description": "کالای نمونه", "quantity": 2, "unit": "عدد", "unit_price": 450000}
  ],
  "discount_percent": 5,
  "vat_percent": 10,
  "currency": "تومان",
  "notes": "توضیحات اختیاری"
}
```

| فیلد | توضیح |
|---|---|
| `number` | شماره فاکتور (اختیاری) |
| `date` / `due_date` | تاریخ میلادی `YYYY-MM-DD`؛ در فاکتور به‌صورت جلالی نمایش داده می‌شود |
| `jalali_date` | اگر تاریخ جلالی را خودتان می‌خواهید بنویسید، این فیلد را بدهید تا جایگزین تبدیل خودکار شود |
| `seller` / `buyer` | `name` اجباری؛ `address`، `phone`، `national_id`، `economic_code` اختیاری |
| `items` | فهرست اقلام: `description`، `quantity` (می‌تواند اعشاری باشد)، `unit`، `unit_price` (تومان) |
| `discount_percent` / `discount_amount` | تخفیف درصدی و/یا مبلغ ثابت |
| `vat_percent` | نرخ مالیات بر ارزش افزوده (پیش‌فرض ۱۰)؛ روی مبلغ پس از تخفیف حساب می‌شود |
| `currency` | واحد پول نمایشی (پیش‌فرض «تومان») |

ترتیب محاسبه: جمع اقلام ← کسر تخفیف ← مالیات بر ارزش افزوده روی مبلغ مشمول مالیات ← مبلغ قابل پرداخت. همه مبالغ به تومان کامل و با روش half-up گرد می‌شوند.

> نرخ مالیات را خودتان متناسب با مقررات روز تنظیم کنید؛ این ابزار مشاوره مالیاتی نیست.

## استفاده به‌صورت کتابخانه

```python
import json
from persian_invoice import Invoice, render_html

invoice = Invoice.from_dict(json.load(open("examples/invoice.json", encoding="utf-8")))
print(invoice.totals().total)          # مبلغ قابل پرداخت
open("invoice.html", "w", encoding="utf-8").write(render_html(invoice))
```

## تست‌ها

```bash
python3 -m unittest discover -s tests -v
```

۱۹ تست آفلاین: محاسبات (جمع، تخفیف درصدی/ثابت، مالیات، گرد کردن)، رندر HTML و escape شدن متن کاربر، تبدیل جلالی و اجرای CLI.

## مجوز

[MIT](LICENSE) — استفاده، تغییر و انتشار آزاد است.

---

## English Summary

**persian-invoice-generator** is a dependency-free Python tool that turns a JSON file (seller, buyer, line items, discount, VAT) into a print-ready, right-to-left Persian HTML invoice with Persian digits and Jalali dates. Money math uses `Decimal` with half-up rounding to whole تومان; VAT is applied after the discount. Run `python3 generate_invoice.py examples/invoice.json -o invoice.html`, open the result in a browser, and print or save as PDF. 19 offline `unittest` tests cover calculations, rendering, Jalali conversion, and the CLI. Licensed under MIT.

---

## حمایت و سفارش نسخه Pro

این پروژه رایگان و متن‌باز است. قیمت‌های شروع خدمات:

| خدمت | قیمت |
|---|---|
| شخصی‌سازی قالب فاکتور (لوگو، رنگ، چیدمان) | ۲۹ USDT |
| اتصال به فروشگاه / ربات تلگرام شما | ۷۹ USDT |
| پشتیبانی ماهانه | ۱۹ USDT / ماه |

برای سفارش اول یک Issue باز کنید تا جزئیات را توافق کنیم؛ بعد پرداخت با USDT انجام می‌شود.

- **شبکه:** فقط BNB Chain (BEP20) — روی شبکه‌ی دیگری نفرستید، چون قابل بازیابی نیست.
- **آدرس USDT (BEP20):** `0x03F66F98A4f40FCCf3635dC67C055cf47Ec0153B`

حمایت مالی داوطلبانه هم به همین آدرس ممکن است. ممنون از حمایتتان! 🙏

## Support & Pro orders

This project is free and open source. For Pro/custom work (custom invoice template 29 USDT, shop/Telegram-bot integration 79 USDT, monthly support 19 USDT), please open an Issue first so we can agree on scope and price before payment.

- **Network:** BNB Chain (BEP20) only — do not send on any other network.
- **USDT (BEP20) address:** `0x03F66F98A4f40FCCf3635dC67C055cf47Ec0153B`

Voluntary tips to the same address are welcome. Thank you!
