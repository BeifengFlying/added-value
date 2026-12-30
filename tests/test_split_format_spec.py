from pytest import mark

from added_value.invoke import split_format_spec


@mark.parametrize(
    "text, expected",
    [
        ("foo.bar", ("foo.bar", "")),
        ("foo.bar, .2f", ("foo.bar", ".2f")),
        ("foo.bar, (>10", ("foo.bar", "(>10")),
        ("foo.bar, ,.2f", ("foo.bar", ",.2f")),
        ("foo.bar()", ("foo.bar()", "")),
        ("foo.bar(1, 2), .2f", ("foo.bar(1, 2)", ".2f")),
        ("foo.bar((1, 2), 3), .2f", ("foo.bar((1, 2), 3)", ".2f")),
        ("foo.bar('),', 2), >9", ("foo.bar('),', 2)", ">9")),
        ("foo.bar(1", ("foo.bar(1", "")),
    ],
)
def test_split_format_spec(text, expected):
    assert split_format_spec(text) == expected
