from qdapp.core.textnorm import normalize_metadata, normalize_text

def save_document_memo(conn, memo_id, document_id, title, body):
    title = normalize_metadata(title) or "Memo tanpa judul"
    body = normalize_text(body)
    with conn:
        if memo_id:
            conn.execute(
                "UPDATE memo SET title=?,body=?,updated_at=datetime('now') WHERE id=?",
                (title,body,memo_id),
            )
            return memo_id
        cur = conn.execute(
            "INSERT INTO memo(title,body,document_id) VALUES(?,?,?)",
            (title,body,document_id),
        )
        return cur.lastrowid
