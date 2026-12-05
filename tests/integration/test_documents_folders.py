import hashlib
import pytest

from qdapp.db.connection import connect_db, initialize_schema
from qdapp.services.folders import create_folder, delete_folder, move_folder, rename_folder
from qdapp.services.documents import (
    rename_document, move_document, document_delete_impact, delete_document,
)
from qdapp.db.repositories.documents import add_document


@pytest.fixture
def project_conn(tmp_path):
    conn = connect_db(tmp_path / "folders.qdaproj")
    initialize_schema(conn)
    with conn:
        conn.execute("INSERT INTO project(id,title) VALUES(1,'Test')")
    yield conn
    conn.close()


def add_sample_document(conn, folder_id=None):
    content = "Transkrip contoh"
    return add_document(
        conn, name="Wawancara", source_format="txt", original_name="wawancara.txt",
        content=content, digest=hashlib.sha256(content.encode()).hexdigest(), folder_id=folder_id,
    )


def test_folder_crud_and_leaf_delete_moves_documents_to_root(project_conn):
    parent = create_folder(project_conn, "Data")
    child = create_folder(project_conn, "Wawancara", parent)
    doc_id = add_sample_document(project_conn, child)
    with pytest.raises(ValueError, match="subfolder"):
        delete_folder(project_conn, parent)
    moved = delete_folder(project_conn, child)
    assert moved == 1
    assert project_conn.execute("SELECT folder_id FROM document WHERE id=?", (doc_id,)).fetchone()[0] is None
    rename_folder(project_conn, parent, "Data penelitian")
    assert project_conn.execute("SELECT name FROM folder WHERE id=?", (parent,)).fetchone()[0] == "Data penelitian"


def test_folder_move_rejects_self_and_descendant(project_conn):
    parent = create_folder(project_conn, "A")
    child = create_folder(project_conn, "B", parent)
    with pytest.raises(ValueError, match="dirinya sendiri"):
        move_folder(project_conn, parent, child)
    with pytest.raises(ValueError, match="dirinya sendiri"):
        move_folder(project_conn, parent, parent)


def test_document_rename_move_and_delete_cascade_impact(project_conn):
    folder = create_folder(project_conn, "Wawancara")
    doc_id = add_sample_document(project_conn)
    with project_conn:
        project_conn.execute("INSERT INTO code(name,color) VALUES('Tema','#fff')")
        project_conn.execute("INSERT INTO coding(document_id,code_id,start_index,end_index) VALUES(1,1,0,4)")
        project_conn.execute("INSERT INTO annotation(document_id,start_index,end_index,body) VALUES(1,0,4,'catatan')")
    rename_document(project_conn, doc_id, "Informan 01")
    move_document(project_conn, doc_id, folder)
    impact = document_delete_impact(project_conn, doc_id)
    assert impact == {"name": "Informan 01", "quotes": 1, "annotations": 1}
    delete_document(project_conn, doc_id)
    assert project_conn.execute("SELECT count(*) FROM coding").fetchone()[0] == 0
    assert project_conn.execute("SELECT count(*) FROM annotation").fetchone()[0] == 0
