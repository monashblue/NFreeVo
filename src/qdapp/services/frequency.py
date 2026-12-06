import re


def word_frequency(text, stopwords=(), limit=100):
    if limit < 0:
        raise ValueError("limit tidak boleh negatif.")
    blocked = {str(w).casefold() for w in stopwords}
    tokens = re.findall(r"[^\W_]+(?:-[^\W_]+)*", (text or "").casefold(), flags=re.UNICODE)
    counts = {}
    for token in tokens:
        if len(token) > 1 and token not in blocked:
            counts[token] = counts.get(token, 0) + 1
    return sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:limit]


def coding_frequency(conn, document_id=None):
    sql = """SELECT k.id AS code_id,k.name AS code_name,COUNT(c.id) AS references_count,
                    COUNT(DISTINCT c.document_id) AS documents_count,
                    COALESCE(SUM(c.end_index-c.start_index),0) AS coded_characters
             FROM code k LEFT JOIN coding c ON c.code_id=k.id"""
    params = ()
    if document_id is not None:
        sql += " AND c.document_id=?"
        params = (document_id,)
    sql += " GROUP BY k.id,k.name ORDER BY references_count DESC,k.name COLLATE NOCASE"
    return conn.execute(sql, params).fetchall()
