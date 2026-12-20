"""Calendar days and decimal arithmetic. Round once per result, half away from zero."""
from datetime import date, timedelta
from decimal import Context, Decimal, DecimalException, ROUND_HALF_UP, localcontext
import operator
import re


def _date(value):
    if type(value) is date:
        return value
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Expected YYYY-MM-DD.")
    return date.fromisoformat(value)


def add_days(start, days: int) -> str:
    """A negative offset subtracts calendar days."""
    if type(days) is not int:
        raise ValueError("Expected an integer day count.")
    try:
        return (_date(start) + timedelta(days=days)).isoformat()
    except OverflowError:
        raise ValueError("Date outside supported range.") from None


def days_between(start, end) -> int:
    return (_date(end) - _date(start)).days


def _number(value):
    if type(value) not in (str, int, Decimal):
        raise ValueError("Use decimal strings, integers or Decimal values.")
    if isinstance(value, str) and not re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", value):
        raise ValueError("Expected a decimal number.")
    number = Decimal(value)
    if not number.is_finite() or len(number.as_tuple().digits) > 24 or not -12 <= number.as_tuple().exponent <= 12:
        raise ValueError("Number outside supported precision.")
    return number


_OPERATIONS = {"add": operator.add, "subtract": operator.sub,
               "multiply": operator.mul, "divide": operator.truediv}


def money(operation: str, left, right) -> Decimal:
    """Binary arithmetic, rounded to cents at the end."""
    if not isinstance(operation, str) or operation not in _OPERATIONS:
        raise ValueError("Unsupported operation.")
    with localcontext(Context(prec=96, rounding=ROUND_HALF_UP)):
        try:
            value = _OPERATIONS[operation](_number(left), _number(right))
            return value.quantize(Decimal("0.01"))
        except DecimalException:
            raise ValueError("Invalid monetary operation.") from None


def percentage(amount, rate) -> Decimal:
    """The caller supplies percentage points, e.g. 2.5 means 2.5 percent."""
    with localcontext(Context(prec=96, rounding=ROUND_HALF_UP)):
        return (_number(amount) * _number(rate) / 100).quantize(Decimal("0.01"))
