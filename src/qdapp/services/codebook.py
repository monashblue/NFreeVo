from qdapp.core.textnorm import normalize_metadata
from qdapp.db.repositories.codes import code_path


def codebook_rows(conn):
    rows = conn.execute("SELECT * FROM code ORDER BY position,id").fetchall()
    result = []
    for row in rows:
        stats = conn.execute(
            "SELECT COUNT(DISTINCT document_id),COUNT(*) FROM coding WHERE code_id=?",
            (row["id"],),
        ).fetchone()
        result.append((code_path(conn, row["id"]), row["name"], row["description"], stats[0], stats[1]))
    return result


def _assert_parent_valid(conn, code_id, parent_id):
    if parent_id is None:
        return
    if code_id == parent_id:
        raise ValueError("Kode tidak dapat menjadi induk bagi dirinya sendiri.")
    row = conn.execute("SELECT parent_id FROM code WHERE id=?", (parent_id,)).fetchone()
    if not row:
        raise ValueError("Kode induk tidak ditemukan.")
    current = parent_id
    while current is not None:
        if current == code_id:
            raise ValueError("Pemindahan ditolak karena akan membentuk siklus hierarki.")
        item = conn.execute("SELECT parent_id FROM code WHERE id=?", (current,)).fetchone()
        current = item["parent_id"] if item else None


def create_code(conn, name, parent_id=None, description="", color="#8B7BA8"):
    name = normalize_metadata(name)
    if not name:
        raise ValueError("Nama kode tidak boleh kosong.")
    if parent_id is not None and not conn.execute("SELECT 1 FROM code WHERE id=?", (parent_id,)).fetchone():
        raise ValueError("Kode induk tidak ditemukan.")
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO code(parent_id,name,description,color) VALUES(?,?,?,?)",
                (parent_id, name, normalize_metadata(description), color),
            )
        return cur.lastrowid
    except Exception as exc:
        if "UNIQUE" in str(exc).upper():
            raise ValueError("Nama kode pada tingkat yang sama sudah digunakan.") from exc
        raise


def rename_code(conn, code_id, name, description=None, color=None):
    name = normalize_metadata(name)
    if not name:
        raise ValueError("Nama kode tidak boleh kosong.")
    row = conn.execute("SELECT id FROM code WHERE id=?", (code_id,)).fetchone()
    if not row:
        raise ValueError("Kode tidak ditemukan.")
    fields, values = ["name=?"], [name]
    if description is not None:
        fields.append("description=?"); values.append(normalize_metadata(description))
    if color is not None:
        fields.append("color=?"); values.append(color)
    values.append(code_id)
    try:
        with conn:
            conn.execute(f"UPDATE code SET {','.join(fields)} WHERE id=?", values)
    except Exception as exc:
        if "UNIQUE" in str(exc).upper():
            raise ValueError("Nama kode pada tingkat yang sama sudah digunakan.") from exc
        raise


def move_code(conn, code_id, parent_id):
    if not conn.execute("SELECT 1 FROM code WHERE id=?", (code_id,)).fetchone():
        raise ValueError("Kode tidak ditemukan.")
    _assert_parent_valid(conn, code_id, parent_id)
    try:
        with conn:
            conn.execute("UPDATE code SET parent_id=? WHERE id=?", (parent_id, code_id))
    except Exception as exc:
        if "UNIQUE" in str(exc).upper():
            raise ValueError("Induk tujuan sudah memiliki kode dengan nama yang sama.") from exc
        raise


def delete_code(conn, code_id, delete_branch=False):
    row = conn.execute("SELECT id FROM code WHERE id=?", (code_id,)).fetchone()
    if not row:
        raise ValueError("Kode tidak ditemukan.")
    children = conn.execute("SELECT id FROM code WHERE parent_id=?", (code_id,)).fetchall()
    if children and not delete_branch:
        raise ValueError("Kode masih memiliki sub-kode. Pilih hapus seluruh cabang.")
    # Caller must create a database backup before invoking this destructive operation.
    with conn:
        if delete_branch:
            def descendants(parent):
                ids = []
                for child in conn.execute("SELECT id FROM code WHERE parent_id=?", (parent,)).fetchall():
                    ids.extend(descendants(child["id"]))
                    ids.append(child["id"])
                return ids
            ids = descendants(code_id) + [code_id]
            conn.executemany("DELETE FROM code WHERE id=?", [(item,) for item in ids])
        else:
            conn.execute("DELETE FROM code WHERE id=?", (code_id,))
