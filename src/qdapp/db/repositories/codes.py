def list_codes(conn):
    return conn.execute("SELECT * FROM code ORDER BY position,id").fetchall()

def get_code(conn, code_id):
    return conn.execute("SELECT * FROM code WHERE id=?", (code_id,)).fetchone()

def insert_code(conn, parent_id, name, description, color):
    with conn:
        cur = conn.execute(
            "INSERT INTO code(parent_id,name,description,color) VALUES(?,?,?,?)",
            (parent_id, name, description, color),
        )
    return cur.lastrowid

def code_path(conn, code_id):
    parts, seen = [], set()
    current = get_code(conn, code_id)
    while current:
        if current["id"] in seen:
            raise ValueError("Siklus hierarki kode terdeteksi.")
        seen.add(current["id"])
        parts.append(current["name"])
        current = get_code(conn, current["parent_id"]) if current["parent_id"] else None
    return " / ".join(reversed(parts))
