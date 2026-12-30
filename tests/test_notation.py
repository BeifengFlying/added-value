from decimal import Decimal
from fractions import Fraction

from hypothesis import given
from hypothesis.strategies import floats, integers
from pytest import mark, raises

from added_value.notation import engineering, scientific


@mark.parametrize(
    "value, decimals, expected",
    [
        (6.02214076e23, None, ("6.02214076", 23)),
        (6.02214076e23, 3, ("6.022", 23)),
        (47000, None, ("4.7", 4)),
        (47000, 3, ("4.700", 4)),
        (-0.00012, None, ("-1.2", -4)),
        (9.996, 2, ("1.00", 1)),
        (0, None, ("0", 0)),
        (0.0, 2, ("0.00", 0)),
        (7, None, ("7", 0)),
        (Decimal("1.50e-7"), None, ("1.5", -7)),
        (Fraction(1, 3), 4, ("3.3333", -1)),
        (10 ** 60 + 1, 2, ("1.00", 60)),
    ],
)
def test_scientific(value, decimals, expected):
    assert scientific(value, decimals) == expected


@mark.parametrize(
    "value, decimals, expected",
    [
        (47000, None, ("47", 3)),
        (470, None, ("470", 0)),
        (4.7e-5, None, ("47", -6)),
        (0.5, None, ("500", -3)),
        (999999, 1, ("1.0", 6)),
        (-1234567, 2, ("-1.23", 6)),
    ],
)
def test_engineering(value, decimals, expected):
    assert engineering(value, decimals) == expected


@mark.parametrize("notation", [scientific, engineering])
@mark.parametrize("value", ["42", None, True, 1 + 2j])
def test_other_types_raise_type_error(notation, value):
    with raises(TypeError):
        notation(value)


@mark.parametrize("value", [float("inf"), float("nan")])
def test_non_finite_values_raise_value_error(value):
    with raises(ValueError):
        scientific(value)


@given(floats(allow_nan=False, allow_infinity=False) | integers())
def test_all_digits_are_retained_by_default(value):
    for notation, limit in [(scientific, 10), (engineering, 1000)]:
        mantissa, exponent = notation(value)
        assert type(value)(Decimal(f"{mantissa}e{exponent}")) == value
        assert value == 0 or 1 <= abs(Decimal(mantissa)) < limit


@given(floats(allow_nan=False, allow_infinity=False))
def test_scientific_agrees_with_format(value):
    mantissa, exponent = scientific(value, 20)
    assert float(f"{mantissa}e{exponent}") == value
