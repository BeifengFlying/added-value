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