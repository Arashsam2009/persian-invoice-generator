"""Gregorian -> Jalali (Persian) date conversion.

Implements the arithmetic Jalali calendar (Birashk leap cycle) through
Julian day numbers, with no third-party dependency. Validated in the
test suite against known anchors such as 2024-03-20 = 1403-01-01.
"""

from __future__ import annotations

import datetime

_BREAKS = (
    -61, 9, 38, 199, 426, 686, 756, 818, 1111, 1181, 1210, 1635,
    2060, 2097, 2192, 2262, 2324, 2394, 2456, 3178,
)

MONTH_NAMES = (
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
)


def _div(a: int, b: int) -> int:
    quotient = abs(a) // abs(b)
    return quotient if (a < 0) == (b < 0) else -quotient


def _mod(a: int, b: int) -> int:
    return a - _div(a, b) * b


def _year_info(jy: int) -> tuple[int, int, int]:
    """Return (leap_code, gregorian_year, march_day) for Jalali year *jy*."""
    if not _BREAKS[0] <= jy <= _BREAKS[-1] - 1:
        raise ValueError(f"Jalali year out of supported range: {jy}")
    gregorian_year = jy + 621
    leap_jalali = -14
    previous_break = _BREAKS[0]
    jump = 0
    for break_year in _BREAKS[1:]:
        jump = break_year - previous_break
        if jy < break_year:
            break
        leap_jalali += _div(jump, 33) * 8 + _div(_mod(jump, 33), 4)
        previous_break = break_year
    years_into_cycle = jy - previous_break
    leap_jalali += (
        _div(years_into_cycle, 33) * 8
        + _div(_mod(years_into_cycle, 33) + 3, 4)
    )
    if _mod(jump, 33) == 4 and jump - years_into_cycle == 4:
        leap_jalali += 1
    leap_gregorian = (
        _div(gregorian_year, 4)
        - _div((_div(gregorian_year, 100) + 1) * 3, 4)
        - 150
    )
    march_day = 20 + leap_jalali - leap_gregorian
    n = years_into_cycle
    if jump - n < 6:
        n = n - jump + _div(jump + 4, 33) * 33
    leap_code = _mod(_mod(n + 1, 33) - 1, 4)
    if leap_code == -1:
        leap_code = 4
    return leap_code, gregorian_year, march_day


def _gregorian_to_jdn(gy: int, gm: int, gd: int) -> int:
    d = (
        _div((gy + _div(gm - 8, 6) + 100100) * 1461, 4)
        + _div(153 * _mod(gm + 9, 12) + 2, 5)
        + gd
        - 34840408
    )
    d -= _div(_div(gy + 100100 + _div(gm - 8, 6), 100) * 3, 4) - 752
    return d


def _jdn_to_gregorian(jdn: int) -> tuple[int, int, int]:
    j = 4 * jdn + 139361631
    j += _div(_div(4 * jdn + 183187720, 146097) * 3, 4) * 4 - 3908
    i = _div(_mod(j, 1461), 4) * 5 + 308
    gd = _div(_mod(i, 153), 5) + 1
    gm = _mod(_div(i, 153), 12) + 1
    gy = _div(j, 1461) - 100100 + _div(8 - gm, 6)
    return gy, gm, gd


def gregorian_to_jalali(date: datetime.date) -> tuple[int, int, int]:
    """Convert a Gregorian ``datetime.date`` to Jalali ``(year, month, day)``.

    >>> gregorian_to_jalali(datetime.date(2024, 3, 20))
    (1403, 1, 1)
    """
    jdn = _gregorian_to_jdn(date.year, date.month, date.day)
    gy = _jdn_to_gregorian(jdn)[0]
    jy = gy - 621
    leap_code, _, march_day = _year_info(jy)
    first_day = _gregorian_to_jdn(gy, 3, march_day)
    k = jdn - first_day
    if k >= 0:
        if k <= 185:  # first six months have 31 days each
            return jy, 1 + _div(k, 31), _mod(k, 31) + 1
        k -= 186
    else:  # the date belongs to the previous Jalali year
        jy -= 1
        k += 179
        if leap_code == 1:  # previous year was a leap year
            k += 1
    return jy, 7 + _div(k, 30), _mod(k, 30) + 1


def format_jalali_date(date: datetime.date) -> str:
    """Format a Gregorian date as e.g. ``۱ فروردین ۱۴۰۳``."""
    from .numbers import to_persian_digits

    jy, jm, jd = gregorian_to_jalali(date)
    return f"{to_persian_digits(jd)} {MONTH_NAMES[jm - 1]} {to_persian_digits(jy)}"
