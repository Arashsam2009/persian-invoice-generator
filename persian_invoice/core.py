"""Invoice data model and money calculations.

Calculation order (all amounts in whole تومان, rounded half-up):

1. ``subtotal``  = sum of ``quantity * unit_price`` per item
2. ``discount``  = ``discount_percent`` of the subtotal, plus the fixed
   ``discount_amount`` (the total discount may not exceed the subtotal)
3. ``taxable``   = ``subtotal - discount``
4. ``vat``       = ``vat_percent`` (مالیات بر ارزش افزوده) of ``taxable``
5. ``total``     = ``taxable + vat``
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

_WHOLE = Decimal("1")


def _decimal(value: object, field_name: str) -> Decimal:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field_name} must be a number, got {value!r}") from exc
    if not result.is_finite():
        raise ValueError(f"{field_name} must be a finite number, got {value!r}")
    return result


def _round_money(value: Decimal) -> Decimal:
    """Round to whole تومان, half-up (the usual invoice convention)."""
    return value.quantize(_WHOLE, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Party:
    """Seller or buyer details shown on the invoice."""

    name: str
    address: str = ""
    phone: str = ""
    national_id: str = ""  # کد ملی / شناسه ملی, optional
    economic_code: str = ""  # کد اقتصادی, optional

    @classmethod
    def from_dict(cls, data: dict, role: str) -> "Party":
        if not isinstance(data, dict) or not str(data.get("name", "")).strip():
            raise ValueError(f"{role}.name is required")
        return cls(
            name=str(data["name"]).strip(),
            address=str(data.get("address", "")),
            phone=str(data.get("phone", "")),
            national_id=str(data.get("national_id", "")),
            economic_code=str(data.get("economic_code", "")),
        )


@dataclass(frozen=True)
class InvoiceItem:
    description: str
    quantity: Decimal
    unit_price: Decimal  # whole تومان per unit
    unit: str = "عدد"

    @property
    def line_total(self) -> Decimal:
        return _round_money(self.quantity * self.unit_price)

    @classmethod
    def from_dict(cls, data: dict, index: int) -> "InvoiceItem":
        if not isinstance(data, dict):
            raise ValueError(f"items[{index}] must be an object")
        description = str(data.get("description", "")).strip()
        if not description:
            raise ValueError(f"items[{index}].description is required")
        quantity = _decimal(data.get("quantity", 1), f"items[{index}].quantity")
        unit_price = _decimal(data.get("unit_price"), f"items[{index}].unit_price")
        if quantity <= 0:
            raise ValueError(f"items[{index}].quantity must be positive")
        if unit_price < 0:
            raise ValueError(f"items[{index}].unit_price must not be negative")
        return cls(
            description=description,
            quantity=quantity,
            unit_price=unit_price,
            unit=str(data.get("unit", "عدد")),
        )


@dataclass(frozen=True)
class Totals:
    subtotal: Decimal
    discount: Decimal
    taxable: Decimal
    vat: Decimal
    total: Decimal


@dataclass(frozen=True)
class Invoice:
    seller: Party
    buyer: Party
    items: tuple[InvoiceItem, ...]
    number: str = "۱"
    date: datetime.date = field(default_factory=datetime.date.today)
    due_date: datetime.date | None = None
    jalali_date: str = ""  # optional display override, e.g. "۹ دی ۱۴۰۵"
    discount_percent: Decimal = Decimal("0")
    discount_amount: Decimal = Decimal("0")
    vat_percent: Decimal = Decimal("10")
    currency: str = "تومان"
    notes: str = ""

    def totals(self) -> Totals:
        subtotal = sum((item.line_total for item in self.items), Decimal("0"))
        percent_part = _round_money(subtotal * self.discount_percent / 100)
        discount = percent_part + _round_money(self.discount_amount)
        if discount > subtotal:
            raise ValueError("total discount may not exceed the subtotal")
        taxable = subtotal - discount
        vat = _round_money(taxable * self.vat_percent / 100)
        return Totals(
            subtotal=subtotal,
            discount=discount,
            taxable=taxable,
            vat=vat,
            total=taxable + vat,
        )

    @classmethod
    def from_dict(cls, data: dict) -> "Invoice":
        if not isinstance(data, dict):
            raise ValueError("invoice JSON must be an object")
        raw_items = data.get("items")
        if not isinstance(raw_items, list) or not raw_items:
            raise ValueError("items must be a non-empty list")
        items = tuple(
            InvoiceItem.from_dict(item, index)
            for index, item in enumerate(raw_items)
        )

        def parse_date(key: str) -> datetime.date | None:
            raw = data.get(key)
            if raw in (None, ""):
                return None
            try:
                return datetime.date.fromisoformat(str(raw))
            except ValueError as exc:
                raise ValueError(
                    f"{key} must be an ISO date (YYYY-MM-DD), got {raw!r}"
                ) from exc

        discount_percent = _decimal(
            data.get("discount_percent", 0), "discount_percent"
        )
        discount_amount = _decimal(data.get("discount_amount", 0), "discount_amount")
        vat_percent = _decimal(data.get("vat_percent", 10), "vat_percent")
        for name, percent in (
            ("discount_percent", discount_percent),
            ("vat_percent", vat_percent),
        ):
            if not 0 <= percent <= 100:
                raise ValueError(f"{name} must be between 0 and 100")
        if discount_amount < 0:
            raise ValueError("discount_amount must not be negative")

        invoice = cls(
            seller=Party.from_dict(data.get("seller") or {}, "seller"),
            buyer=Party.from_dict(data.get("buyer") or {}, "buyer"),
            items=items,
            number=str(data.get("number", "۱")),
            date=parse_date("date") or datetime.date.today(),
            due_date=parse_date("due_date"),
            jalali_date=str(data.get("jalali_date", "")),
            discount_percent=discount_percent,
            discount_amount=discount_amount,
            vat_percent=vat_percent,
            currency=str(data.get("currency", "تومان")),
            notes=str(data.get("notes", "")),
        )
        invoice.totals()  # validate discount against the subtotal early
        return invoice
