# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Added Value is a Sphinx extension providing roles and directives which embed the *values* of importable Python objects into documentation as text, lists, tables, tables of contents and literal blocks. It is published to PyPI as `added-value`.

## Commands

The project is managed with uv. `uv run` creates and synchronises `.venv` as needed.

```sh
uv run pytest                                      # Run all tests
uv run pytest tests/test_tabulator.py              # Run one test module
uv run pytest tests/test_toposet.py::test_containment_positive  # Run one test
uv run --isolated --python 3.11 pytest             # Test on another Python version
uv run sphinx-build -b html docs/source docs/build # Build the documentation
uv build                                           # Build distributions
```

The supported Python versions are those which have not reached end of life. When changing them, update `requires-python`, the classifiers and Black's `target-version` in `pyproject.toml`, and the matrix in `.github/workflows/actions.yml`. The newest Sphinx releases need newer Pythons, so `uv.lock` resolves different Sphinx versions for different Python versions.

Black is configured in `pyproject.toml` with a line length of 100, but CI doesn't enforce it.

## Architecture

`source/added_value/sphinxext.py` contains `setup()`, where every role and directive is registered. The package `__init__.py` re-exports it, so users list `added_value` in the `extensions` of their Sphinx `conf.py`.

All roles and directives share a pipeline:

1. `importer.resolve_reference()` turns text such as `values.gcd(54, 24)` into an object. It uses `invoke.parse_call()` to separate the dotted name from the argument string, Sphinx autosummary's `import_by_name()` to import the name, and `invoke.resolve_attr()` to make any call by using `eval` with only the callable in scope. Arguments must therefore be literals.
2. Anything which can't be resolved raises `ObjectReferenceError`. Roles (in `pyobj_role.py`) and directives (through `importer.import_object()`) report this as a normal Sphinx error, rather than letting it end the build.
3. The object is rendered to docutils nodes.

**Roles** are small modules built on `pyobj_role.py`. The `repr`, `str` and `*-items` roles pass a `make_node` function to `make_pyobj_role()`, whereas the `format` roles use `formatted_role()`, which also splits off a format spec at the first comma following any call arguments. The `sci` and `eng` roles in `notation_role.py` render the results of the docutils-independent functions in `notation.py`. Each of the other roles has a `literal_` counterpart which emits `nodes.literal` rather than `nodes.Text`, so changes to one usually need mirroring in the other.

**`items-table`** is split between `items_table_directive.py`, which parses options and builds docutils tables, and `tabulator.py`, which has the docutils-independent algorithm. `tabulate()` treats arbitrarily nested mappings and sequences as a tree, where each nesting depth is a *level* with a set of keys. Every level is assigned to either the vertical (`v_`) or horizontal (`h_`) axis. The body is the product of the keys on each axis, after which entirely missing rows and columns are stripped, hidden levels are removed, and stub columns and header rows are assembled. Supporting modules:

- `toposet.py` and `toposort.py` merge the keys found at a level while retaining a consistent order.
- `multisort.py` provides the per-level sort keys behind the `asc`, `dec` and `as-is` options.

**`items-list`** recursively renders nested data, with comma-separated options giving the list type, format and sort order for each level. **`items-toc`** subclasses Sphinx's `TocTree`, overriding `parse_content()` to take entries from an object, so it is sensitive to changes in Sphinx internals.

**`image-ref`** subclasses docutils' `Image`, replacing the argument with a location obtained from an object. Absolute `Path` objects are made relative to the document, because Sphinx treats a leading `/` as the documentation source root.

`tabulator.py` and `items_table_directive.py` import from each other, so take care with import order there.

## Tests

There are two styles of test:

- Pure unit tests for the algorithms (`test_tabulator.py`, `test_toposet.py`, `test_multisorted.py`, `test_parse_call.py`, `test_resolve_attr.py`).
- End-to-end tests which use the `app` fixture in `tests/conftest.py` to build the Sphinx project in `tests/examples/source`, then make assertions about the generated HTML.

To add an end-to-end test, put the objects to be referenced in `tests/examples/code/values.py`, add `tests/examples/source/test_<name>.rst`, and add a matching `tests/test_<name>.py` which reads the generated `test_<name>.html`.

The `docs/` project also uses the extension on itself, with its example objects in `docs/code/`. `.github/workflows/docs.yml` builds it for every pull request, and deploys it from `master` to GitHub Pages at https://sixty-north.github.io/added-value/.

## Releasing

- Add changelog entries at the top of `CHANGELOG.rst` using `$(next-version)` in place of the version number. The placeholder is replaced when the version is bumped.
- `uv run bump-my-version bump patch|minor|major` (configured in `pyproject.toml`) updates the version in `pyproject.toml`, `source/added_value/version.py` and `uv.lock`, commits, and creates a `release/v<version>` tag. Don't edit the version by hand. It fails if the changelog has no `$(next-version)` placeholder.
- Pushing a `release/v*` tag causes GitHub Actions to publish to PyPI.
