import ast
from typing import Tuple


def split_format_spec(text: str) -> Tuple[str, str]:
    """Split text into a reference to a Python attribute, and a format specification.

    Args:
        text: The text to split. e.g. "foo.bar, .2f" or "foo.bar(1, 2), .2f"

    Returns:
        A tuple of the form (reference, format_spec). The format specification is empty if there
        isn't one. e.g. ("foo.bar(1, 2)", ".2f")
    """
    paren_index = text.partition(",")[0].find("(")
    call_end = 0 if paren_index == -1 else _find_call_end(text, paren_index)
    remainder, _, format_spec = text[call_end:].partition(",")
    return (text[:call_end] + remainder).strip(), format_spec.strip()


def _find_call_end(text: str, start: int) -> int:
    """Find the end of the call arguments which begin with a parenthesis at the start index.

    Returns:
        The index following the closing parenthesis, or zero if there are no valid arguments.
    """
    for index in range(start, len(text)):
        if text[index] == ")":
            try:
                ast.parse(f"_{text[start:index + 1]}", mode="eval")
            except SyntaxError:
                continue  # This parenthesis is nested, or within a string
            return index + 1
    return 0


def parse_call(text: str) -> Tuple[str, str]:
    """Parse a string containing a reference to a Python attribute or invocation thereof.

    Args:
        text: The text to parse. e.g. "foo.bar.baz" or "foo.bar.baz(1, 2)"

    Returns:
        A tuple of the form (attribute, args) where attribute is the attribute name and args is the
        argument list, if any. e.g. ("foo.bar.baz", "") or ("foo.bar.baz", "(1, 2)")

    """
    # Separate the arguments first, because they may themselves contain dots.
    name, paren, tail = text.partition("(")
    *parts, identifier = name.split(".")

    if paren and not tail.endswith(")"):
        raise ValueError(f"Invalid Python call: {text!r}")

    if not identifier.isidentifier():
        raise ValueError(f"Invalid Python identifier: {identifier!r}")

    args = paren + tail if paren else ""
    attribute = ".".join(parts + [identifier])

    return attribute, args


def resolve_attr(attr, args: str):
    """Resolve a Python attribute, optionally invoking it with the given arguments.

    """
    if not args:
        return attr

    if not callable(attr):
        raise TypeError(f"Cannot call non-callable attribute: {attr!r}")

    return eval(f"func{args}", {"func": attr}, {})
