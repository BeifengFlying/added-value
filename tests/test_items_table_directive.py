from pathlib import Path

from bs4 import BeautifulSoup
from natsort import natsort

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
