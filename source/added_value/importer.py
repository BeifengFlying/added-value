import ast

from more_itertools import unique_everseen
from sphinx.ext.autosummary import import_by_name, ImportExceptionGroup

from added_value.invoke import parse_call, resolve_attr


class ObjectReferenceError(Exception):
    """Raised when text in a document can't be resolved to a Python object."""


def resolve_reference(text):
    """Obtain the Python object to which some text in a document refers.

    Args:
        text (str): The dotted Python name of an object, optionally followed by literal call
            arguments in parentheses.

    Returns:
        A 4-tuple containing the object, its name, its parent object and the name of its module.
        If the text included arguments, the object is the result of the call.

    Raises:
        ObjectReferenceError: If the text is malformed, or the object can't be found or called.
    """
    try:
        attribute_name, args = parse_call(text)
        ast.parse(f"_{args}", mode="eval")
    except SyntaxError as e:
        raise ObjectReferenceError(f"Invalid Python call: {text!r} ; {e.msg}.") from e
    except ValueError as e:
        raise ObjectReferenceError(f"{e}.") from e

    try:
        prefixed_name, attr, parent, modname = import_by_name(attribute_name)
    except (ImportError, ImportExceptionGroup) as e:
        causes = e.exceptions if isinstance(e, ImportExceptionGroup) else [e]
        messages = " ; ".join(unique_everseen(map(str, causes)))
        raise ObjectReferenceError(
            f"Could not locate Python object {attribute_name} ; {messages}."
        ) from e

    if args and not callable(attr):
        raise ObjectReferenceError(f"Cannot call Python object {attribute_name} ; not callable.")

    return resolve_attr(attr, args), prefixed_name, parent, modname


def import_object(text, context):
    """Obtain the Python object to which the argument of a directive refers.

    Args:
        text (str): The reference to the object. See resolve_reference().
        context: The directive for which the object is being obtained.

    Returns:
        A 2-tuple containing the object and its name.
    """
    try:
        obj, prefixed_name, _, _ = resolve_reference(text)
    except ObjectReferenceError as e:
        raise context.error(f"{e} (context: {context.name})")
    return obj, prefixed_name
