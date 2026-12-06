def get_document_memo(conn, document_id):
    return conn.execute(
        "SELECT id,title,body FROM memo WHERE document_id=? ORDER BY updated_at DESC LIMIT 1",
        (document_id,),
    ).fetchone()
