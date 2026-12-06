from __future__ import annotations


def list_documents(conn, folder_id=None):
    if folder_id is None:
        return conn.execute(
            "SELECT id,folder_id,name,source_format,original_name FROM document WHERE folder_id IS NULL ORDER BY imported_at,id"
        ).fetchall()
    return conn.execute(
        "SELECT id,folder_id,name,source_format,original_name FROM document WHERE folder_id=? ORDER BY imported_at,id",
        (folder_id,),
    ).fetchall()


def get_document(conn, document_id):
    return conn.execute("SELECT * FROM document WHERE id=?", (document_id,)).fetchone()


def add_document(conn, *, name, source_format, original_name, content, digest, folder_id=None):
    with conn:
        cur = conn.execute(
            """INSERT INTO document(folder_id,name,source_format,original_name,content,content_length,content_sha256)
               VALUES(?,?,?,?,?,?,?)""",
            (folder_id, name, source_format, original_name, content, len(content), digest),
        )
    return cur.lastrowid
