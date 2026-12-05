"""Read-only retrieval of coded excerpts from immutable source documents."""


def get_references(conn, code_id=None, document_id=None):
    sql = """SELECT c.id AS coding_id,c.code_id,k.name AS code_name,k.color,
                    c.document_id,d.name AS document_name,d.content,
                    c.start_index,c.end_index,d.content_length
             FROM coding c JOIN code k ON k.id=c.code_id
             JOIN document d ON d.id=c.document_id WHERE 1=1"""
    params = []
    if code_id is not None:
        sql += " AND c.code_id=?"
        params.append(code_id)
    if document_id is not None:
        sql += " AND c.document_id=?"
        params.append(document_id)
    sql += " ORDER BY k.name COLLATE NOCASE,d.name COLLATE NOCASE,c.start_index,c.end_index"
    results = []
    for row in conn.execute(sql, params).fetchall():
        start, end, content = row["start_index"], row["end_index"], row["content"]
        if start < 0 or end <= start or end > len(content):
            raise ValueError(f"Rentang coding tidak valid: {row['coding_id']}")
        item = dict(row)
        item["quote"] = content[start:end]
        results.append(item)
    return results
