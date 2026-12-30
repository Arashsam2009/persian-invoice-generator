"""Persian digit and money formatting helpers (standard library only)."""

from __future__ import annotations

from decimal import Decimal

_PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
_ASCII_TO_PERSIAN = str.maketrans("0123456789", _PERSIAN_DIGITS)
_THOUSANDS = "٬"  # Arabic thousands separator, used in Persian typography
_DECIMAL_POINT = "٫"  # Arabic decimal separator


def to_persian_digits(value: object) -> str:
    """Return *value* as text with ASCII digits replaced by Persian digits."""
    return str(value).translate(_ASCII_TO_PERSIAN)


def format_money(amount: Decimal | int, currency: str = "تومان") -> str:
    """Format a whole amount with Persian digits and thousands separators.

    >>> format_money(1234567)
    '۱٬۲۳۴٬۵۶۷ تومان'
    >>> format_money(0, currency="")
    '۰'
    """
    value = Decimal(amount)
    if value != value.to_integral_value():
        raise ValueError(f"money amounts must be whole numbers, got {amount!r}")
    grouped = f"{int(value):,}".replace(",", _THOUSANDS)
    text = to_persian_digits(grouped)
    return f"{text} {currency}".strip()


def format_quantity(quantity: Decimal | int) -> str:
    """Format a quantity, dropping a trailing ``.0`` (``۲`` not ``۲٫۰``)."""
    value = Decimal(quantity).normalize()
    text = format(value, "f").replace(".", _DECIMAL_POINT)
    return to_persian_digits(text)


def format_percent(percent: Decimal | int) -> str:
    """Format a percentage value such as ``۱۰٪``."""
    return f"{format_quantity(percent)}٪"
