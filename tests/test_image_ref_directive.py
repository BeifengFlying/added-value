from pathlib import Path
from urllib.parse import unquote

from bs4 import BeautifulSoup
from pytest import mark

examples_dirpath = Path(__file__).parent / "examples"
document_image_filepath = (
    examples_dirpath / "source" / "test_image_ref_directive" / "document_swatch.svg"
)
code_image_filepath = examples_dirpath / "code" / "images" / "code swatch.svg"


def extract_img(html_filepath):
    soup = BeautifulSoup(html_filepath.read_text(), "html.parser")
    return soup.find("div", attrs={"class": "body"}).find("img")


@mark.parametrize(
    "basename, expected_filepath",
    [
        ("test_string", document_image_filepath),
        ("test_relative_path", document_image_filepath),
        ("test_absolute_path", code_image_filepath),
        ("test_callable", code_image_filepath),
    ],
)
def test_image_is_copied_and_referenced(app, basename, expected_filepath):
    app.build()
    html_filepath = Path(app.outdir) / "test_image_ref_directive" / f"{basename}.html"
    img = extract_img(html_filepath)
    image_filepath = html_filepath.parent / unquote(img["src"])
    assert image_filepath.read_bytes() == expected_filepath.read_bytes()


def test_url_is_unchanged(app, values):
    app.build()
    img = extract_img(Path(app.outdir) / "test_image_ref_directive" / "test_url.html")
    assert img["src"] == values.image_url


def test_standard_image_options_are_supported(app):
    app.build()
    img = extract_img(Path(app.outdir) / "test_image_ref_directive" / "test_absolute_path.html")
    assert img["alt"] == "Two colours"
    assert "120px" in str(img)
    assert img.parent["href"] == "https://example.com/"


@mark.parametrize(
    "argument, message",
    [
        ("math.pi", "Cannot make an image from object 3.14"),
        ("math.no_such_attribute", "Could not locate Python object math.no_such_attribute"),
        ("math.pi(", "Invalid Python call"),
    ],
)
def test_unusable_objects_are_reported_as_errors(make_app, tmp_path, argument, message):
    source_dirpath = tmp_path / "source"
    source_dirpath.mkdir()
    (source_dirpath / "conf.py").write_text("extensions = ['added_value']\n")
    (source_dirpath / "index.rst").write_text(f"Title\n=====\n\n.. image-ref:: {argument}\n")
    app = make_app(srcdir=source_dirpath)
    app.build()
    assert message in app.warning.getvalue()
