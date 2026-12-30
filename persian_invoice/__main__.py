"""Command line interface: ``python3 -m persian_invoice invoice.json``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import Invoice
from .render import render_html


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="persian-invoice",
        description="ساخت فاکتور فارسی (HTML راست‌چین آماده چاپ) از فایل JSON",
    )
    parser.add_argument("input", help="مسیر فایل JSON فاکتور")
    parser.add_argument(
        "-o", "--output", default="invoice.html",
        help="مسیر فایل HTML خروجی (پیش‌فرض: invoice.html)",
    )
    parser.add_argument(
        "--stdout", action="store_true",
        help="HTML را به‌جای فایل، در خروجی استاندارد چاپ کن",
    )
    args = parser.parse_args(argv)

    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        invoice = Invoice.from_dict(data)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"خطا: {exc}", file=sys.stderr)
        return 1

    document = render_html(invoice)
    if args.stdout:
        print(document)
    else:
        Path(args.output).write_text(document, encoding="utf-8")
        totals = invoice.totals()
        print(f"فاکتور ساخته شد: {args.output} (مبلغ قابل پرداخت: {totals.total} {invoice.currency})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
