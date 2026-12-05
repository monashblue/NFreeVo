from __future__ import annotations

from qdapp.core.textnorm import normalize_metadata


def rename_document(conn, document_id: int, name: str) -> None:
    clean = normalize_metadata(name)
    if not clean:
        raise ValueError("Nama dokumen wajib diisi.")
    with conn:
        cur = conn.execute("UPDATE document SET name=? WHERE id=?", (clean, document_id))
        if not cur.rowcount:
            raise ValueError("Dokumen tidak ditemukan.")


def move_document(conn, document_id: int, folder_id: int | None) -> None:
    if not conn.execute("SELECT 1 FROM document WHERE id=?", (document_id,)).fetchone():
        raise ValueError("Dokumen tidak ditemukan.")
    if folder_id is not None and not conn.execute("SELECT 1 FROM folder WHERE id=?", (folder_id,)).fetchone():
        raise ValueError("Folder tujuan tidak ditemukan.")
    with conn:
        conn.execute("UPDATE document SET folder_id=? WHERE id=?", (folder_id, document_id))


def document_delete_impact(conn, document_id: int) -> dict:
    row = conn.execute("SELECT name FROM document WHERE id=?", (document_id,)).fetchone()
    if not row:
        raise ValueError("Dokumen tidak ditemukan.")
    quotes = conn.execute("SELECT count(*) FROM coding WHERE document_id=?", (document_id,)).fetchone()[0]
    annotations = conn.execute("SELECT count(*) FROM annotation WHERE document_id=?", (document_id,)).fetchone()[0]
    return {"name": row[0], "quotes": quotes, "annotations": annotations}


def delete_document(conn, document_id: int) -> None:
    with conn:
        cur = conn.execute("DELETE FROM document WHERE id=?", (document_id,))
        if not cur.rowcount:
            raise ValueError("Dokumen tidak ditemukan.")
