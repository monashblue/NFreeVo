import hashlib
import pytest
from qdapp.db.connection import connect_db, initialize_schema
from qdapp.services.annotations import (
    create_annotation, list_annotations, update_annotation, delete_annotation,
)


def make_project(tmp_path, content="A😀BC teks"):
    conn = connect_db(tmp_path / "annotations.qdaproj")
    initialize_schema(conn)
    with conn:
        conn.execute("INSERT INTO project(id,title) VALUES(1,'Uji')")
        conn.execute(
            """INSERT INTO document(name,source_format,original_name,content,content_length,content_sha256)
               VALUES(?,?,?,?,?,?)""",
            ("Transkrip", "txt", "transkrip.txt", content, len(content),
             hashlib.sha256(content.encode("utf-8")).hexdigest()),
        )
    return conn, content


def test_annotation_persists_unicode_codepoint_range(tmp_path):
    conn, content = make_project(tmp_path)
    start, end = content.index("😀"), content.index(" teks")
    annotation_id = create_annotation(conn, 1, start, end, "Makna penting")
    row = list_annotations(conn, 1)[0]
    assert row["id"] == annotation_id
    assert (row["start_index"], row["end_index"]) == (start, end)
    assert content[row["start_index"]:row["end_index"]] == "😀BC"
    conn.close()


def test_annotation_rejects_empty_or_out_of_range(tmp_path):
    conn, content = make_project(tmp_path)
    with pytest.raises(ValueError):
        create_annotation(conn, 1, 0, 2, "  ")
    with pytest.raises(ValueError):
        create_annotation(conn, 1, 0, len(content) + 1, "Catatan")
    conn.close()


def test_annotation_update_and_delete(tmp_path):
    conn, _ = make_project(tmp_path)
    annotation_id = create_annotation(conn, 1, 0, 1, "Awal")
    update_annotation(conn, annotation_id, "Revisi")
    assert list_annotations(conn, 1)[0]["body"] == "Revisi"
    delete_annotation(conn, annotation_id)
    assert list_annotations(conn, 1) == []
    conn.close()
