import hashlib
from qdapp.db.connection import connect_db, initialize_schema
from qdapp.services.search import search_documents
from qdapp.services.frequency import word_frequency, coding_frequency
from qdapp.services.coding import add_coding


def make_project(tmp_path):
    conn = connect_db(tmp_path / "analysis.qdaproj")
    initialize_schema(conn)
    text = "Literasi digital dan literasi informasi. DIGITAL 😀"
    with conn:
        conn.execute("INSERT INTO project(id,title) VALUES(1,'Uji')")
        conn.execute(
            """INSERT INTO document(name,source_format,original_name,content,content_length,content_sha256)
               VALUES(?,?,?,?,?,?)""",
            ("Sumber", "txt", "sumber.txt", text, len(text), hashlib.sha256(text.encode()).hexdigest()),
        )
        conn.execute("INSERT INTO code(name,color) VALUES('Literasi','#123456')")
    return conn, text


def test_search_returns_literal_unicode_codepoint_ranges(tmp_path):
    conn, text = make_project(tmp_path)
    results = search_documents(conn, "digital")
    assert len(results) == 2
    first = results[0]
    assert text[first["start_index"]:first["end_index"]].casefold() == "digital"
    assert search_documents(conn, "   ") == []
    conn.close()


def test_search_can_limit_to_one_document(tmp_path):
    conn, _ = make_project(tmp_path)
    assert len(search_documents(conn, "literasi", document_id=1)) == 2
    assert search_documents(conn, "literasi", document_id=999) == []
    conn.close()


def test_word_frequency_stopwords_and_deterministic_order():
    assert word_frequency("Kata kata data DATA", stopwords={"kata"}) == [("data", 2)]


def test_coding_frequency_counts_references_documents_and_characters(tmp_path):
    conn, text = make_project(tmp_path)
    add_coding(conn, 1, 1, 0, 8)
    rows = coding_frequency(conn)
    assert rows[0]["references_count"] == 1
    assert rows[0]["documents_count"] == 1
    assert rows[0]["coded_characters"] == 8
    conn.close()
