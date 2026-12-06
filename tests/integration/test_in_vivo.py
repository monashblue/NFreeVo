import hashlib

import pytest

from qdapp.db.connection import connect_db, initialize_schema
from qdapp.services.coding import IN_VIVO_MAX_NAME, code_in_vivo

TEXT = "Saya  merasa\ncemas saat ujian. Saya merasa CEMAS lagi."


def span(fragment, nth=0):
    start = -1
    for _ in range(nth + 1):
        start = TEXT.index(fragment, start + 1)
    return start, start + len(fragment)


@pytest.fixture
def conn(tmp_path):
    conn = connect_db(str(tmp_path / "p.qdaproj"))
    initialize_schema(conn)
    with conn:
        conn.execute("INSERT INTO project(id,title) VALUES(1,'t')")
        conn.execute(
            "INSERT INTO document(name,source_format,original_name,content,content_length,content_sha256)"
            " VALUES('d','txt','d.txt',?,?,?)",
            (TEXT, len(TEXT), hashlib.sha256(TEXT.encode()).hexdigest()),
        )
    yield conn
    conn.close()


def names(conn):
    return [r["name"] for r in conn.execute("SELECT name FROM code ORDER BY id")]


def ranges(conn):
    return [tuple(r) for r in conn.execute("SELECT start_index,end_index FROM coding ORDER BY start_index")]


def test_creates_code_named_after_text_and_codes_range(conn):
    start, end = span("cemas")
    code_id, created = code_in_vivo(conn, 1, start, end, "#123456")
    assert created
    assert names(conn) == ["cemas"]
    assert ranges(conn) == [(start, end)]
    assert conn.execute("SELECT color FROM code WHERE id=?", (code_id,)).fetchone()[0] == "#123456"


def test_collapses_spaces_and_line_breaks_in_name(conn):
    start, end = span("Saya  merasa\ncemas")
    code_in_vivo(conn, 1, start, end)
    assert names(conn) == ["Saya merasa cemas"]
    assert ranges(conn) == [(start, end)]


def test_reuses_top_level_code_ignoring_case_and_keeps_both_ranges(conn):
    first, created_first = code_in_vivo(conn, 1, *span("cemas"))
    second, created_second = code_in_vivo(conn, 1, *span("CEMAS"))
    assert (created_first, created_second) == (True, False)
    assert first == second
    assert names(conn) == ["cemas"]
    assert ranges(conn) == [span("cemas"), span("CEMAS")]


def test_same_name_under_a_parent_is_not_reused(conn):
    with conn:
        conn.execute("INSERT INTO code(name,color) VALUES('induk','#fff')")
        conn.execute("INSERT INTO code(parent_id,name,color) VALUES(1,'cemas','#fff')")
    code_id, created = code_in_vivo(conn, 1, *span("cemas"))
    assert created and code_id == 3


def test_long_selection_is_cut_to_max_name(conn):
    code_in_vivo(conn, 1, 0, len(TEXT))
    assert len(names(conn)[0]) <= IN_VIVO_MAX_NAME
    assert ranges(conn) == [(0, len(TEXT))]


@pytest.mark.parametrize("start,end", [(-1, 5), (5, 5), (5, 3), (0, 999)])
def test_invalid_range_changes_nothing(conn, start, end):
    with pytest.raises(ValueError):
        code_in_vivo(conn, 1, start, end)
    assert names(conn) == [] and ranges(conn) == []


def test_unknown_document_changes_nothing(conn):
    with pytest.raises(ValueError):
        code_in_vivo(conn, 99, 0, 5)
    assert names(conn) == []


def test_whitespace_only_selection_is_rejected(conn):
    with pytest.raises(ValueError, match="spasi"):
        code_in_vivo(conn, 1, 4, 6)
    assert names(conn) == [] and ranges(conn) == []
