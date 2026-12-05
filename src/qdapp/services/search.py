import re


def search_documents(conn, query, document_id=None, case_sensitive=False, limit=10000):
    """Find literal phrases and return Python-code-point half-open ranges."""
    query = (query or "").strip()
    if not query:
        return []
    flags = 0 if case_sensitive else re.IGNORECASE
    pattern = re.compile(re.escape(query).replace(r"\ ", r"\s+"), flags)
    sql = "SELECT id,name,content FROM document"
    params = ()
    if document_id is not None:
        sql += " WHERE id=?"
        params = (document_id,)
    sql += " ORDER BY name COLLATE NOCASE, id"
    results = []
    for row in conn.execute(sql, params):
        for match in pattern.finditer(row["content"]):
            start, end = match.span()
            context = row["content"][max(0, start - 60):min(len(row["content"]), end + 60)]
            results.append({
                "document_id": row["id"], "document_name": row["name"],
                "start_index": start, "end_index": end, "context": re.sub(r"\s+", " ", context),
            })
            if len(results) >= limit:
                return results
    return results
