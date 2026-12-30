import os
import shutil
import sys
import importlib.util
from pathlib import Path

pytest_plugins = [
    'sphinx.testing.fixtures',
]

from pytest import fixture

this_dirpath = os.path.dirname(__file__)

source_dirpath = os.path.join(this_dirpath, "examples/source")
build_dirpath = os.path.join(this_dirpath, "examples/build")
code_dirpath = os.path.join(this_dirpath, "examples/code")

@fixture
def app(make_app):
    shutil.rmtree(build_dirpath, ignore_errors=True)
    return make_app(srcdir=Path(source_dirpath), builddir=Path(build_dirpath))


@fixture
def values():
    spec = importlib.util.spec_from_file_location("values", os.path.join(code_dirpath, "values.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["values"] = mod
    spec.loader.exec_module(mod)
    return mod


@fixture
def build_page(make_app, tmp_path):
    """A callable which builds a page of reStructuredText, returning its HTML and any warnings."""

    def build(text):
        page_source_dirpath = tmp_path / "source"
        page_source_dirpath.mkdir()
        (page_source_dirpath / "conf.py").write_text(
            f"import sys\nsys.path.insert(0, {code_dirpath!r})\nextensions = ['added_value']\n"
        )
        (page_source_dirpath / "index.rst").write_text(f"Title\n=====\n\n{text}\n")
        app = make_app(srcdir=page_source_dirpath)
        app.build()
        return (Path(app.outdir) / "index.html").read_text(), app.warning.getvalue()

    return build
