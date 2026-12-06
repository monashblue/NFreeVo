from qdapp.core.textnorm import normalize_text


def list_annotations(conn, document_id):
    return conn.execute(
        """SELECT id, document_id, start_index, end_index, body, created_at, updated_at
           FROM annotation WHERE document_id=? ORDER BY start_index, end_index, id""",
        (document_id,),
    ).fetchall()


def create_annotation(conn, document_id, start_index, end_index, body):
    body = normalize_text(body).strip()
    if not body:
        raise ValueError("Isi anotasi tidak boleh kosong.")
    row = conn.execute(
        "SELECT content_length FROM document WHERE id=?", (document_id,)
    ).fetchone()
    if row is None:
        raise ValueError("Dokumen tidak ditemukan.")
    if not isinstance(start_index, int) or not isinstance(end_index, int):
        raise TypeError("Posisi anotasi harus berupa bilangan bulat.")
    if start_index < 0 or end_index <= start_index or end_index > row["content_length"]:
        raise ValueError("Rentang anotasi berada di luar isi dokumen.")
    with conn:
        cur = conn.execute(
            "INSERT INTO annotation(document_id,start_index,end_index,body) VALUES(?,?,?,?)",
            (document_id, start_index, end_index, body),
        )
    return cur.lastrowid


def update_annotation(conn, annotation_id, body):
    body = normalize_text(body).strip()
    if not body:
        raise ValueError("Isi anotasi tidak boleh kosong.")
    with conn:
        cur = conn.execute(
            "UPDATE annotation SET body=?,updated_at=datetime('now') WHERE id=?",
            (body, annotation_id),
        )
        if cur.rowcount != 1:
            raise ValueError("Anotasi tidak ditemukan.")


def delete_annotation(conn, annotation_id):
    with conn:
        cur = conn.execute("DELETE FROM annotation WHERE id=?", (annotation_id,))
        if cur.rowcount != 1:
            raise ValueError("Anotasi tidak ditemukan.")
