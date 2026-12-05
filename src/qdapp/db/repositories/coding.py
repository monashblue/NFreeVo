def list_codings(conn, document_id=None, code_id=None):
    sql = "SELECT * FROM coding WHERE 1=1"
    params = []
    if document_id is not None:
        sql += " AND document_id=?"; params.append(document_id)
    if code_id is not None:
        sql += " AND code_id=?"; params.append(code_id)
    return conn.execute(sql + " ORDER BY start_index", params).fetchall()
