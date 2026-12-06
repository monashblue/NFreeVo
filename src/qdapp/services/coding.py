from qdapp.core.intervals import merge_intervals, subtract_interval
<<<<<<< HEAD
from qdapp.core.textnorm import normalize_metadata
from qdapp.services.codebook import create_code

IN_VIVO_MAX_NAME = 80
=======
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b


class CodingUndoManager:
    """In-session undo for coding/uncoding; snapshots only the affected document."""
    def __init__(self):
        self._history = []

    def capture(self, conn, document_id, label):
        rows = conn.execute(
            "SELECT code_id,start_index,end_index FROM coding WHERE document_id=? ORDER BY code_id,start_index",
            (document_id,),
        ).fetchall()
        self._history.append((document_id, label, [(r["code_id"], r["start_index"], r["end_index"]) for r in rows]))

    def undo(self, conn):
        if not self._history:
            return None
        document_id, label, rows = self._history.pop()
        with conn:
            conn.execute("DELETE FROM coding WHERE document_id=?", (document_id,))
            conn.executemany(
                "INSERT INTO coding(document_id,code_id,start_index,end_index) VALUES(?,?,?,?)",
                [(document_id, code_id, start, end) for code_id, start, end in rows],
            )
        return document_id, label


def add_coding(conn, document_id, code_id, start, end):
    doc = conn.execute("SELECT content_length FROM document WHERE id=?", (document_id,)).fetchone()
    code = conn.execute("SELECT id FROM code WHERE id=?", (code_id,)).fetchone()
    if not doc or not code or not isinstance(start, int) or not isinstance(end, int):
        raise ValueError("Dokumen atau kode tidak ditemukan.")
    if start < 0 or end <= start or end > doc["content_length"]:
        raise ValueError("Rentang seleksi tidak valid.")
    with conn:
        rows = conn.execute(
            "SELECT start_index,end_index FROM coding WHERE document_id=? AND code_id=?",
            (document_id, code_id),
        ).fetchall()
        merged = merge_intervals([(r["start_index"], r["end_index"]) for r in rows] + [(start, end)])
        conn.execute("DELETE FROM coding WHERE document_id=? AND code_id=?", (document_id, code_id))
        conn.executemany(
            "INSERT INTO coding(document_id,code_id,start_index,end_index) VALUES(?,?,?,?)",
            [(document_id, code_id, a, b) for a, b in merged],
        )


<<<<<<< HEAD
def code_in_vivo(conn, document_id, start, end, color="#8B7BA8"):
    """Code [start, end) with a top-level code named after the selected text.

    Spaces and line breaks in the name collapse to single spaces and the name is
    cut at IN_VIVO_MAX_NAME characters. A top-level code with the same name
    (any letter case) is reused. Returns (code_id, created).
    """
    doc = conn.execute("SELECT content FROM document WHERE id=?", (document_id,)).fetchone()
    if not doc or start < 0 or end <= start or end > len(doc["content"]):
        raise ValueError("Rentang seleksi tidak valid.")
    name = normalize_metadata(" ".join(doc["content"][start:end].split())[:IN_VIVO_MAX_NAME])
    if not name:
        raise ValueError("Seleksi hanya berisi spasi.")
    row = conn.execute(
        "SELECT id FROM code WHERE parent_id IS NULL AND name=? COLLATE NOCASE", (name,)
    ).fetchone()
    code_id = row["id"] if row else create_code(conn, name, None, "", color)
    add_coding(conn, document_id, code_id, start, end)
    return code_id, row is None


=======
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
def uncode(conn, document_id, code_id, start, end):
    if end <= start or start < 0:
        raise ValueError("Rentang uncode tidak valid.")
    with conn:
        rows = conn.execute(
            "SELECT start_index,end_index FROM coding WHERE document_id=? AND code_id=?",
            (document_id, code_id),
        ).fetchall()
        remaining = []
        for row in rows:
            remaining.extend(subtract_interval([(row["start_index"], row["end_index"])], start, end))
        conn.execute("DELETE FROM coding WHERE document_id=? AND code_id=?", (document_id, code_id))
        conn.executemany(
            "INSERT INTO coding(document_id,code_id,start_index,end_index) VALUES(?,?,?,?)",
            [(document_id, code_id, a, b) for a, b in merge_intervals(remaining)],
        )


def overlapping_code_ids(conn, document_id, start, end):
    return conn.execute(
        """SELECT DISTINCT k.id,k.name,k.parent_id FROM coding c
           JOIN code k ON k.id=c.code_id
           WHERE c.document_id=? AND c.start_index<? AND c.end_index>?
           ORDER BY k.name COLLATE NOCASE,k.id""",
        (document_id, end, start),
    ).fetchall()
