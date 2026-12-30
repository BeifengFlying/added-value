from functools import partial

from added_value.importer import ObjectReferenceError, resolve_reference
from added_value.invoke import split_format_spec


def make_pyobj_role(make_node):
    return partial(pyobj_role, make_node)


def pyobj_role(make_node, name, rawtext, text, lineno, inliner, options=None, content=None):
    """Include Python object value, rendering it to text using str.

    Returns 2 part tuple containing list of nodes to insert into the
    document and a list of system messages.  Both are allowed to be
    empty.

    :param make_node: A callable which accepts (rawtext, app, prefixed_name, obj, parent, modname, options) and which returns a node
    :param name: The role name used in the document.
    :param rawtext: The entire markup snippet, with role.
    :param text: The text marked with the role.
    :param lineno: The line number where rawtext appears in the input.
    :param inliner: The inliner instance that called us.
    :param options: Directive options for customization.
    :param content: The directive content for customization.
    """
    if options is None:
        options = {}

    if content is None:
        content = []

    try:
        obj, prefixed_name, parent, modname = resolve_reference(text)
    except ObjectReferenceError as e:
        return report_problem(inliner, rawtext, str(e), lineno)

    app = inliner.document.settings.env.app
    node = make_node(rawtext, app, prefixed_name, obj, parent, modname, options)
    new_nodes = node if isinstance(node, list) else [node]
    return new_nodes, []


def formatted_role(make_node, inliner, rawtext, text, lineno, options=None):
    name, format_spec = split_format_spec(text)

    try:
        obj, _, _, _ = resolve_reference(name)
    except ObjectReferenceError as e:
        return report_problem(inliner, rawtext, str(e), lineno)

    try:
        formatted_value = format(obj, format_spec)
    except (TypeError, ValueError) as e:
        return report_problem(inliner, rawtext, f"Format error in {text}: {e}", lineno)

    node = make_node(text=formatted_value, rawsource=rawtext)
    new_nodes = node if isinstance(node, list) else [node]
    return new_nodes, []


def report_problem(inliner, rawtext, message, lineno):
    """Report an error, and make the result of a role which refers to it."""
    system_message = inliner.reporter.error(message, line=lineno)
    problem_node = inliner.problematic(rawtext, rawtext, system_message)
    return [problem_node], [system_message]
