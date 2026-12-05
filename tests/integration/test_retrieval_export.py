import hashlib
import pytest
from qdapp.db.connection import connect_db, initialize_schema
from qdapp.services.coding import add_coding
from qdapp.services.retrieval import get_references


def project(tmp_path, content="Awal 😀 teks\\nbaris kedua dan akhir."):
    conn = connect_db(tmp_path / "retrieval.qdaproj")
    initialize_schema(conn)
    with conn:
        conn.execute("INSERT INTO project(id,title) VALUES(1,'Uji')")
        conn.execute("INSERT INTO document(name,source_format,original_name,content,content_length,content_sha256) VALUES(?,?,?,?,?,?)",
                     ("Transkrip", "txt", "transkrip.txt", content, len(content), hashlib.sha256(content.encode()).hexdigest()))
        conn.execute("INSERT INTO code(name,color) VALUES('Tema A','#123456')")
    return conn, content


def test_retrieval_returns_exact_unicode_excerpt_and_positions(tmp_path):
    conn, content = project(tmp_path)
    start, end = content.index("😀"), content.index("baris")
    add_coding(conn, 1, 1, start, end)
    rows = get_references(conn, code_id=1)
    assert len(rows) == 1
    assert rows[0]["quote"] == content[start:end]
    assert rows[0]["start_index"] == start
    assert rows[0]["end_index"] == end
    conn.close()


def test_retrieval_can_filter_by_document(tmp_path):
    conn, content = project(tmp_path)
    add_coding(conn, 1, 1, 0, 5)
    assert len(get_references(conn, document_id=1)) == 1
    assert get_references(conn, document_id=999) == []
    conn.close()


def test_docx_export_preserves_quote_and_source_position(tmp_path):
    pytest.importorskip("docx")
    conn, content = project(tmp_path)
    start, end = content.index("😀"), content.index("baris")
    add_coding(conn, 1, 1, start, end)
    from qdapp.exporters.quotes import export_quotes_docx
    from docx import Document
    path = export_quotes_docx(conn, str(tmp_path / "quotes"))
    exported = Document(path)
    text = "\\n".join(p.text for p in exported.paragraphs)
    assert content[start:end] in text
    assert f"[{start}, {end})" in text
    conn.close()


def test_xlsx_export_preserves_quote_and_treats_text_as_literal(tmp_path):
    pytest.importorskip("openpyxl")
    quote = "=bukan formula 😀"
    conn, content = project(tmp_path, quote)
    add_coding(conn, 1, 1, 0, len(quote))
    from qdapp.exporters.quotes import export_quotes_xlsx
    from openpyxl import load_workbook
    path = export_quotes_xlsx(conn, str(tmp_path / "quotes"))
    cell = load_workbook(path, data_only=False)["Kutipan"]["F2"]
    assert cell.value == quote
    assert cell.data_type == "s"
    conn.close()
