from pytest import mark

ROLES = ["str", "literal-repr", "format", "literal-format", "all-items"]
DIRECTIVES = ["items-table", "items-list", "literal-block", "image-ref", "items-toc"]
MARKUP = [f":{role}:`{{}}`" for role in ROLES] + [f".. {name}:: {{}}" for name in DIRECTIVES]


@mark.parametrize("markup", MARKUP)
@mark.parametrize(
    "reference, message",
    [
        ("no_such_module.thing", "No module named 'no_such_module'"),
        ("math.no_such_attribute", "has no attribute 'no_such_attribute'"),
        ("math.1pi", "Invalid Python identifier: '1pi'"),
        ("math.sqrt(1", "Invalid Python call: 'math.sqrt(1'"),
        ("math.sqrt(1,,2)", "Invalid Python call: 'math.sqrt(1"),
        ("math.pi(1)", "Cannot call Python object math.pi"),
    ],
)
def test_unresolvable_references_are_reported(build_page, markup, reference, message):
    _, warnings = build_page(markup.format(reference))
    assert "ERROR" in warnings
    assert message in warnings


def test_format_role_with_multiple_arguments(build_page):
    html, warnings = build_page("Result: :format:`values.greatest_common_divisor(54, 24), .2f`.")
    assert "Result: 6.00." in html
    assert warnings == ""


def test_format_error_is_reported(build_page):
    _, warnings = build_page(":format:`values.tricolon, .2f`")
    assert "Format error in values.tricolon, .2f" in warnings


def test_all_items_role_with_set(build_page):
    """A set can't be indexed. See issue #13."""
    html, _ = build_page(":all-items:`builtins.set((1,))`")
    assert "<p>1</p>" in html
