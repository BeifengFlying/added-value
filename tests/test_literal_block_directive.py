import json
from pathlib import Path

from bs4 import BeautifulSoup

dir_name = Path("test_literal_block_directive")
html_filename = "test_json_literal.html"




def test_base_name_in_html(app, values):
    app.build()
    html_doc = Path(app.outdir / dir_name / html_filename).read_text()
    text = extract_pre_from_html(html_doc)
    d = json.loads(text)
    assert d == json.loads(values.json_month_lengths)


def extract_pre_from_html(html_doc):
    soup = BeautifulSoup(html_doc, 'html.parser')
    pre = soup.find('pre')
    return pre.get_text()


def test_language_is_optional(build_page):
    html, warnings = build_page(".. literal-block:: values.json_month_lengths")
    assert "highlight-default" in html
    assert warnings == ""


def test_language_defaults_to_that_of_the_document(build_page):
    html, _ = build_page(
        ".. highlight:: json\n\n.. literal-block:: values.json_month_lengths"
    )
    assert "highlight-json" in html


def test_emphasize_lines(build_page):
    html, warnings = build_page(
        ".. literal-block:: values.json_month_lengths\n"
        "   :language: json\n"
        "   :emphasize-lines: 3"
    )
    highlighted = BeautifulSoup(html, "html.parser").find_all("span", attrs={"class": "hll"})
    assert ["January" in span.text for span in highlighted] == [True]
    assert warnings == ""


def test_emphasize_lines_out_of_range_is_reported(build_page):
    _, warnings = build_page(
        ".. literal-block:: values.the_question\n   :language: text\n   :emphasize-lines: 2"
    )
    assert "line number spec is out of range(1-1)" in warnings
