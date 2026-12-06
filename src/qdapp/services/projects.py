from __future__ import annotations

import os
import shutil
import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path

from qdapp.core.textnorm import normalize_metadata
from qdapp.db.connection import (
    ProjectLock, backup_database, connect_db, initialize_schema, quick_check,
)

PROJECT_EXTENSION = ".qdaproj"


def _backup_existing_file(path: Path) -> str:
    """Make a recoverable backup, even when the old SQLite file is damaged."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_path = path.with_name(f"{path.name}.{stamp}.bak")
    try:
        old_conn = connect_db(path)
        try:
            result = backup_database(old_conn, path)
            if result:
                return result
        finally:
            old_conn.close()
    except sqlite3.DatabaseError:
        pass
    shutil.copy2(path, backup_path)
    return str(backup_path)


def create_project(path, title, researcher="", description="", overwrite=False):
    """Create a project in a sibling temp file, then atomically replace target."""
    target = Path(path).expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and not overwrite:
        raise FileExistsError(str(target))

    lock = ProjectLock.for_project(target)
    # Lock both existing and not-yet-created targets to prevent concurrent creation races.
    lock.acquire()
    fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
    os.close(fd)
    temp_path = Path(temp_name)
    try:
        conn = connect_db(temp_path)
        try:
            initialize_schema(conn)
            with conn:
                conn.execute(
                    "INSERT INTO project(id,title,researcher,description) VALUES(1,?,?,?)",
                    (normalize_metadata(title), normalize_metadata(researcher),
                     normalize_metadata(description)),
                )
            ok, detail = quick_check(conn)
            if not ok:
                raise sqlite3.DatabaseError(detail)
        finally:
            conn.close()

        if target.exists():
            _backup_existing_file(target)
        os.replace(temp_path, target)
    finally:
        temp_path.unlink(missing_ok=True)
        lock.release()


def validate_project(path):
    try:
        target = Path(path).expanduser().resolve()
        if not target.is_file():
            return False, "Berkas proyek tidak ditemukan."
        conn = connect_db(target)
        try:
            ok, detail = quick_check(conn)
            project = conn.execute("SELECT title FROM project WHERE id=1").fetchone()
            if not ok or not project:
                return False, "Berkas bukan proyek NFreeVo yang valid atau rusak."
            return True, project["title"]
        finally:
            conn.close()
    except Exception as exc:
        return False, str(exc)


def get_project_properties(conn: sqlite3.Connection) -> dict:
    row = conn.execute(
        "SELECT title,researcher,description,created_at,updated_at FROM project WHERE id=1"
    ).fetchone()
    if row is None:
        raise sqlite3.DatabaseError("Metadata proyek tidak ditemukan.")
    return dict(row)


def update_project_properties(conn: sqlite3.Connection, title: str,
                               researcher: str = "", description: str = "") -> None:
    clean_title = normalize_metadata(title)
    if not clean_title:
        raise ValueError("Judul proyek wajib diisi.")
    with conn:
        conn.execute(
            """UPDATE project SET title=?,researcher=?,description=?,
               updated_at=datetime('now') WHERE id=1""",
            (clean_title, normalize_metadata(researcher), normalize_metadata(description)),
        )


def warn_if_cloud_synced(path: str | os.PathLike[str]) -> bool:
    """Heuristic warning only; it does not claim to detect every sync provider."""
    normalized = str(Path(path).expanduser().resolve()).replace("\\", "/").casefold()
    markers = ("/onedrive/", "/dropbox/", "/google drive/", "/googledrive/",
               "/icloud drive/", "/icloud/", "/box/", "/syncthing/")
    return any(marker in f"{normalized}/" for marker in markers)
