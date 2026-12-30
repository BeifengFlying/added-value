from pathlib import Path

from bs4 import BeautifulSoup
from natsort import natsort
from pytest import mark

from added_value.util import is_sorted

dir_name = Path("test_items_table_directive")
html_filename = "test_v_level_indexes_v_level_sort_orders_and_v_level_visibility.html"


def test_base_name_in_html(app):
    app.build()
    html_doc = Path(app.outdir / dir_name / html_filename).read_text()
    rows = extract_table_body_from_html(html_doc)
    column = extract_column_from_rows(rows, 0)
    assert is_sorted(column, key=natsort.natsort_keygen())


def test_items_table_css_classes(app):
    app.build()
    for filename in ("test_no_options.html", "test_stub_columns.html"):
        html = Path(app.outdir / dir_name / filename).read_text()
        table = BeautifulSoup(html, "html.parser").find("table")
        assert "items-table" in table["class"]
        if filename == "test_stub_columns.html":
            assert "calendar" in table["class"]


def extract_column_from_rows(rows, column_index):
    return [row[column_index] for row in rows]


def extract_table_body_from_html(html_doc):
    soup = BeautifulSoup(html_doc, 'html.parser')
    table = soup.find('table', attrs={"class": "docutils"})
    table_body = table.find('tbody')
    rows = table_body.find_all('tr')
    cells = []
    for row in rows:
        cols = row.find_all('td')
        elements = [element.text for element in cols]
        cells.append(elements)
    return cells


def test_visible_level_is_sorted_when_hidden_level_is_not(build_page):
    """See issue #6."""
    html, _ = build_page(
        ".. items-table:: values.OPCODES\n"
        "   :v-level-indexes: 0, 1\n"
        "   :v-level-sort-orders: asc, as-is\n"
        "   :v-level-visibility: show, hide"
    )
    column = extract_column_from_rows(extract_table_body_from_html(html), 0)
    assert len(set(column)) > 1
    assert is_sorted(column, key=natsort.natsort_keygen())


def test_title(build_page):
    """See issue #2."""
    html, _ = build_page(".. items-table:: values.month_lengths\n   :title: Month *lengths*")
    caption = BeautifulSoup(html, "html.parser").find("table").find("caption")
    assert caption.find("em").text == "lengths"


def test_cell_formats(build_page):
    html, warnings = build_page(
        '.. items-table:: values.planets\n   :header-rows: 1\n   :cell-formats: ",.1f", ""'
    )
    rows = extract_table_body_from_html(html)
    assert rows == [["Earth", "6,371.0", "1"], ["Mars", "3,389.5", "2"]]
    assert warnings == ""


def test_width_wildcards(build_page):
    html, warnings = build_page(".. items-table:: values.planets\n   :widths: 20, *, *")
    cols = BeautifulSoup(html, "html.parser").find("table").find_all("col")
    assert [col["style"] for col in cols] == ["width: 20.0%", "width: 40.0%", "width: 40.0%"]
    assert warnings == ""


def test_identical_headers_beneath_different_headings_are_not_merged(build_page):
    """See issue #3."""
    html, _ = build_page(
        ".. items-table:: values.regional_sales\n"
        "   :v-level-indexes: 0\n"
        "   :h-level-indexes: 1, 2\n"
        "   :header-rows: 2\n"
        "   :stub-columns: 1"
    )
    header = BeautifulSoup(html, "html.parser").find("table").find("thead").find_all("tr")[1]
    assert [cell.text.strip() for cell in header.find_all("th")] == ["", "total", "total"]


@mark.parametrize(
    "option, message",
    [
        (":cell-formats: d, d, d", "3 cell formats do not match the 2 data columns"),
        (":cell-formats: nonsense", "Cannot format cell"),
        (":widths: 60, 40, *", "No width remains for '*'"),
        (":widths: 60, *", "do not match the number of columns"),
        (":widths: 60, x, *", "invalid"),
        (":v-level-indexes: 7", "Cannot make a table"),
    ],
)
def test_unsuitable_options_are_reported(build_page, option, message):
    _, warnings = build_page(f".. items-table:: values.planets\n   {option}")
    assert "ERROR" in warnings
    assert message in warnings
