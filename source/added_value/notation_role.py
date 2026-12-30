from functools import partial

from docutils import nodes

from added_value.importer import ObjectReferenceError, resolve_reference
from added_value.invoke import split_format_spec
from added_value.notation import engineering, scientific
from added_value.pyobj_role import report_problem

NO_BREAK_SPACE = "\N{NO-BREAK SPACE}"
MULTIPLICATION_SIGN = "\N{MULTIPLICATION SIGN}"
MINUS_SIGN = "\N{MINUS SIGN}"


def notation_role(notation, name, rawtext, text, lineno, inliner, options=None, content=None):
    """Include a number from a Python object, rendering it as a mantissa and a power of ten.

    Returns 2 part tuple containing list of nodes to insert into the
    document and a list of system messages.  Both are allowed to be
    empty.

    :param notation: A callable which accepts a number and an optional number of decimal places, and
        which returns the mantissa as a string and the exponent as an integer.
    :param name: The role name used in the document.
    :param rawtext: The entire markup snippet, with role.
    :param text: The text marked with the role.
    :param lineno: The line number where rawtext appears in the input.
    :param inliner: The inliner instance that called us.
    :param options: Directive options for customization.
    :param content: The directive content for customization.
    """
    reference, decimals_text = split_format_spec(text)
    if decimals_text and not (decimals_text.isascii() and decimals_text.isdigit()):
        message = f"Invalid number of decimal places in {text}: {decimals_text!r}"
        return report_problem(inliner, rawtext, message, lineno)
    decimals = int(decimals_text) if decimals_text else None

    try:
        obj, _, _, _ = resolve_reference(reference)
    except ObjectReferenceError as e:
        return report_problem(inliner, rawtext, str(e), lineno)

    try:
        mantissa, exponent = notation(obj, decimals)
    except (TypeError, ValueError) as e:
        return report_problem(inliner, rawtext, f"Format error in {text}: {e}", lineno)

    mantissa = mantissa.replace("-", MINUS_SIGN)
    if exponent == 0:
        return [nodes.Text(mantissa)], []
    base = f"{mantissa}{NO_BREAK_SPACE}{MULTIPLICATION_SIGN}{NO_BREAK_SPACE}10"
    power = str(exponent).replace("-", MINUS_SIGN)
    return [nodes.Text(base), nodes.superscript(power, power)], []


sci_role = partial(notation_role, scientific)
eng_role = partial(notation_role, engineering)
