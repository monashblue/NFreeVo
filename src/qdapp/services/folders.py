from __future__ import annotations

import sqlite3
from qdapp.core.textnorm import normalize_metadata


def list_folders(conn):
    return conn.execute("SELECT id,parent_id,name,position FROM folder ORDER BY position,id").fetchall()


def create_folder(conn, name: str, parent_id: int | None = None) -> int:
    clean = normalize_metadata(name)
    if not clean:
        raise ValueError("Nama folder wajib diisi.")
    if parent_id is not None and not conn.execute("SELECT 1 FROM folder WHERE id=?", (parent_id,)).fetchone():
        raise ValueError("Folder induk tidak ditemukan.")
    with conn:
        cur = conn.execute("INSERT INTO folder(parent_id,name) VALUES(?,?)", (parent_id, clean))
    return int(cur.lastrowid)


def rename_folder(conn, folder_id: int, name: str) -> None:
    clean = normalize_metadata(name)
    if not clean:
        raise ValueError("Nama folder wajib diisi.")
    with conn:
        cur = conn.execute("UPDATE folder SET name=? WHERE id=?", (clean, folder_id))
        if not cur.rowcount:
            raise ValueError("Folder tidak ditemukan.")


def _is_descendant(conn, candidate_id: int, ancestor_id: int) -> bool:
    row = conn.execute("SELECT parent_id FROM folder WHERE id=?", (candidate_id,)).fetchone()
    seen = set()
    while row and row[0] is not None:
        parent = int(row[0])
        if parent == ancestor_id:
            return True
        if parent in seen:
            return True
        seen.add(parent)
        row = conn.execute("SELECT parent_id FROM folder WHERE id=?", (parent,)).fetchone()
    return False


def move_folder(conn, folder_id: int, new_parent_id: int | None) -> None:
    if not conn.execute("SELECT 1 FROM folder WHERE id=?", (folder_id,)).fetchone():
        raise ValueError("Folder tidak ditemukan.")
    if new_parent_id is not None:
        if not conn.execute("SELECT 1 FROM folder WHERE id=?", (new_parent_id,)).fetchone():
            raise ValueError("Folder tujuan tidak ditemukan.")
        if new_parent_id == folder_id or _is_descendant(conn, new_parent_id, folder_id):
            raise ValueError("Folder tidak dapat dipindahkan ke dalam dirinya sendiri atau turunannya.")
    with conn:
        conn.execute("UPDATE folder SET parent_id=? WHERE id=?", (new_parent_id, folder_id))


def delete_folder(conn, folder_id: int) -> int:
    """Delete an empty leaf folder; documents inside move to project root."""
    if conn.execute("SELECT 1 FROM folder WHERE parent_id=? LIMIT 1", (folder_id,)).fetchone():
        raise ValueError("Folder tidak dapat dihapus karena masih memiliki subfolder.")
    with conn:
        moved = conn.execute("UPDATE document SET folder_id=NULL WHERE folder_id=?", (folder_id,)).rowcount
        cur = conn.execute("DELETE FROM folder WHERE id=?", (folder_id,))
        if not cur.rowcount:
            raise ValueError("Folder tidak ditemukan.")
    return moved
