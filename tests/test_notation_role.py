from pytest import mark

from added_value.notation_role import MINUS_SIGN, NO_BREAK_SPACE

TIMES = f"{NO_BREAK_SPACE}\N{MULTIPLICATION SIGN}{NO_BREAK_SPACE}"


@mark.parametrize(
    "markup, expected",
    [
        (":sci:`values.avogadro_constant, 3`", f"6.022{TIMES}10<sup>23</sup>"),
        (":eng:`values.avogadro_constant, 1`", f"602.2{TIMES}10<sup>21</sup>"),
        (":sci:`values.negative_number`", f"{MINUS_SIGN}1.2{TIMES}10<sup>{MINUS_SIGN}4</sup>"),
        (":eng:`values.greatest_common_divisor(54, 24), 1`", "6.0"),
    ],
)
def test_notation(build_page, markup, expected):
    html, warnings = build_page(f"Before {markup} after.")
    assert f"Before {expected} after." in html.replace("&#160;", NO_BREAK_SPACE)
    assert warnings == ""


@mark.parametrize(
    "text, message",
    [
        ("values.the_question", "is not a real number"),
        ("values.the_answer, .3f", "Invalid number of decimal places"),
        ("values.the_answer, -1", "Invalid number of decimal places"),
        ("values.no_such_attribute", "Could not locate Python object"),
        ("math.inf", "is not finite"),
    ],
)
def test_problems_are_reported(build_page, text, message):
    _, warnings = build_page(f":sci:`{text}`")
    assert "ERROR" in warnings
    assert message in warnings
