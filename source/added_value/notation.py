from decimal import Decimal, localcontext
from fractions import Fraction
from numbers import Number


def scientific(value, decimals=None):
    """Separate a number into a mantissa and a power of ten, for scientific notation.

    Args:
        value: The number.
        decimals: The number of decimal places to which the mantissa is rounded. If None, all of
            the significant digits are included.

    Returns:
        A 2-tuple containing the mantissa as a string, and the exponent as an integer. The absolute
        value of the mantissa is at least one and less than ten, unless the number is zero.

    Raises:
        TypeError: If the value is not a real number.
        ValueError: If the value is not finite.
    """
    return _notation(value, decimals, exponent_multiple=1)


def engineering(value, decimals=None):
    """Separate a number into a mantissa and a power of ten, for engineering notation.

    As for scientific(), except that the exponent is always a multiple of three, and so the
    absolute value of the mantissa is less than one thousand.
    """
    return _notation(value, decimals, exponent_multiple=3)


def _notation(value, decimals, exponent_multiple):
    with localcontext() as context:
        # Sufficient for the digits of any float, but integers can be longer
        num_digits = len(str(abs(value))) if isinstance(value, int) else 0
        context.prec = 50 + num_digits + (decimals or 0)

        number = _to_decimal(value)
        exponent = 0 if number.is_zero() else number.adjusted()
        exponent -= exponent % exponent_multiple
        mantissa = _mantissa(number, exponent, decimals)
        if abs(mantissa) >= 10 ** exponent_multiple:  # Rounded up to the next power of ten
            exponent += exponent_multiple
            mantissa = _mantissa(number, exponent, decimals)
        return format(mantissa, "f"), exponent


def _to_decimal(value):
    if isinstance(value, bool) or not isinstance(value, Number) or isinstance(value, complex):
        raise TypeError(f"{value!r} is not a real number")
    if isinstance(value, Fraction):
        return Decimal(value.numerator) / Decimal(value.denominator)
    number = Decimal(str(value))
    if not number.is_finite():
        raise ValueError(f"{value!r} is not finite")
    return number


def _mantissa(number, exponent, decimals):
    mantissa = number.scaleb(-exponent)
    if decimals is not None:
        return mantissa.quantize(Decimal(1).scaleb(-decimals))
    return mantissa.normalize()
