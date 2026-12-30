"""Render an :class:`~persian_invoice.core.Invoice` as print-ready RTL HTML."""

from __future__ import annotations

import html

from .core import Invoice, Party
from .jalali import format_jalali_date
from .numbers import format_money, format_percent, format_quantity, to_persian_digits

_CSS = """
* { box-sizing: border-box; }
body { font-family: Tahoma, "Segoe UI", sans-serif; direction: rtl;
       margin: 0; padding: 24px; color: #1a1a1a; background: #f4f4f4; }
.invoice { max-width: 820px; margin: 0 auto; background: #fff;
           padding: 32px; border: 1px solid #ddd; border-radius: 8px; }
h1 { text-align: center; font-size: 22px; margin: 0 0 4px; }
.meta { text-align: center; color: #555; margin-bottom: 24px; }
.parties { display: flex; gap: 16px; margin-bottom: 24px; }
.party { flex: 1; border: 1px solid #e2e2e2; border-radius: 6px; padding: 12px 16px; }
.party h2 { font-size: 15px; margin: 0 0 8px; }
.party p { margin: 2px 0; font-size: 13px; color: #333; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
th, td { border: 1px solid #ddd; padding: 8px 10px; text-align: right; }
th { background: #f0f0f0; }
td.num, th.num { text-align: left; white-space: nowrap; }
.totals { margin-top: 16px; margin-right: auto; width: 320px; }
.totals td { border: none; padding: 4px 10px; }
.totals .grand td { border-top: 2px solid #333; font-weight: bold; font-size: 16px; }
.notes { margin-top: 24px; font-size: 13px; color: #444; }
@media print {
  body { background: #fff; padding: 0; }
  .invoice { border: none; border-radius: 0; max-width: none; }
}
""".strip()


def _party_html(title: str, party: Party) -> str:
    rows = [f"<h2>{html.escape(title)}: {html.escape(party.name)}</h2>"]
    for label, value in (
        ("نشانی", party.address),
        ("تلفن", party.phone),
        ("شناسه ملی", party.national_id),
        ("کد اقتصادی", party.economic_code),
    ):
        if value:
            rows.append(
                f"<p>{label}: {html.escape(to_persian_digits(value))}</p>"
            )
    return '<section class="party">' + "".join(rows) + "</section>"


def render_html(invoice: Invoice) -> str:
    """Return a complete, self-contained HTML document for *invoice*.

    All user-supplied text is HTML-escaped, amounts use Persian digits,
    and the invoice date is shown in Jalali (unless ``jalali_date``
    overrides it). Open the result in a browser and print / save as PDF.
    """
    totals = invoice.totals()
    currency = invoice.currency
    date_text = invoice.jalali_date or format_jalali_date(invoice.date)

    meta = [
        f"شماره فاکتور: {html.escape(to_persian_digits(invoice.number))}",
        f"تاریخ صدور: {html.escape(date_text)}",
    ]
    if invoice.due_date is not None:
        meta.append(
            f"سررسید پرداخت: {html.escape(format_jalali_date(invoice.due_date))}"
        )

    item_rows = []
    for index, item in enumerate(invoice.items, start=1):
        item_rows.append(
            "<tr>"
            f"<td class=\"num\">{to_persian_digits(index)}</td>"
            f"<td>{html.escape(item.description)}</td>"
            f"<td class=\"num\">{format_quantity(item.quantity)} "
            f"{html.escape(item.unit)}</td>"
            f"<td class=\"num\">{format_money(item.unit_price, '')}</td>"
            f"<td class=\"num\">{format_money(item.line_total, '')}</td>"
            "</tr>"
        )

    total_rows = [
        ("جمع اقلام", format_money(totals.subtotal, currency)),
    ]
    if totals.discount:
        label = "تخفیف"
        if invoice.discount_percent:
            label += f" ({format_percent(invoice.discount_percent)})"
        total_rows.append((label, format_money(-totals.discount, currency)))
        total_rows.append(
            ("مبلغ مشمول مالیات", format_money(totals.taxable, currency))
        )
    total_rows.append(
        (
            f"مالیات بر ارزش افزوده ({format_percent(invoice.vat_percent)})",
            format_money(totals.vat, currency),
        )
    )

    totals_html = "".join(
        f"<tr><td>{html.escape(label)}</td>"
        f"<td class=\"num\">{html.escape(value)}</td></tr>"
        for label, value in total_rows
    )
    totals_html += (
        '<tr class="grand"><td>مبلغ قابل پرداخت</td>'
        f"<td class=\"num\">{html.escape(format_money(totals.total, currency))}</td></tr>"
    )

    notes_html = (
        f'<p class="notes">{html.escape(invoice.notes)}</p>'
        if invoice.notes
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<title>فاکتور {html.escape(to_persian_digits(invoice.number))}</title>
<style>
{_CSS}
</style>
</head>
<body>
<main class="invoice">
<h1>فاکتور فروش</h1>
<p class="meta">{' &nbsp;|&nbsp; '.join(meta)}</p>
<div class="parties">
{_party_html('فروشنده', invoice.seller)}
{_party_html('خریدار', invoice.buyer)}
</div>
<table>
<thead>
<tr><th class="num">ردیف</th><th>شرح کالا / خدمت</th><th class="num">تعداد</th><th class="num">قیمت واحد ({html.escape(currency)})</th><th class="num">مبلغ ({html.escape(currency)})</th></tr>
</thead>
<tbody>
{''.join(item_rows)}
</tbody>
</table>
<table class="totals">
{totals_html}
</table>
{notes_html}
</main>
</body>
</html>
"""
