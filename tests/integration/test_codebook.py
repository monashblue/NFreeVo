import hashlib
import pytest
from qdapp.db.connection import connect_db, initialize_schema
from qdapp.services.codebook import create_code, rename_code, move_code, delete_code
from qdapp.services.coding import add_coding, CodingUndoManager


def db(tmp_path):
    conn = connect_db(tmp_path / "codes.qdaproj")
    initialize_schema(conn)
    with conn:
        conn.execute("INSERT INTO project(id,title) VALUES(1,'test')")
        conn.execute(
            "INSERT INTO document(name,source_format,original_name,content,content_length,content_sha256) VALUES(?,?,?,?,?,?)",
            ("d", "txt", "d.txt", "abcdefghij", 10, hashlib.sha256(b"abcdefghij").hexdigest()),
        )
    return conn


def test_hierarchical_create_rename_and_move(tmp_path):
    conn = db(tmp_path)
    parent = create_code(conn, "Tema")
    child = create_code(conn, "Subtema", parent)
    rename_code(conn, child, "Subtema baru", "deskripsi")
    move_code(conn, child, None)
    row = conn.execute("SELECT name,parent_id,description FROM code WHERE id=?", (child,)).fetchone()
    assert tuple(row) == ("Subtema baru", None, "deskripsi")
    conn.close()


def test_reject_cycle_and_duplicate_sibling(tmp_path):
    conn = db(tmp_path)
    a = create_code(conn, "A")
    b = create_code(conn, "B", a)
    with pytest.raises(ValueError, match="siklus"):
        move_code(conn, a, b)
    with pytest.raises(ValueError, match="sudah digunakan"):
        create_code(conn, "A")
    conn.close()


def test_delete_branch_removes_codings(tmp_path):
    conn = db(tmp_path)
    parent = create_code(conn, "Tema")
    child = create_code(conn, "Subtema", parent)
    add_coding(conn, 1, child, 1, 4)
    with pytest.raises(ValueError, match="sub-kode"):
        delete_code(conn, parent)
    delete_code(conn, parent, delete_branch=True)
    assert conn.execute("SELECT COUNT(*) FROM code").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM coding").fetchone()[0] == 0
    conn.close()


def test_undo_restores_coding_snapshot(tmp_path):
    conn = db(tmp_path)
    code = create_code(conn, "Tema")
    undo = CodingUndoManager()
    undo.capture(conn, 1, "coding")
    add_coding(conn, 1, code, 1, 5)
    assert conn.execute("SELECT COUNT(*) FROM coding").fetchone()[0] == 1
    assert undo.undo(conn) == (1, "coding")
    assert conn.execute("SELECT COUNT(*) FROM coding").fetchone()[0] == 0
    conn.close()
