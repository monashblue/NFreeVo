import sqlite3

import pytest

from qdapp.db.connection import (
    ProjectAlreadyLockedError, ProjectLock, connect_db, quick_check,
)
from qdapp.services.projects import (
    create_project, get_project_properties, update_project_properties,
    validate_project, warn_if_cloud_synced,
)


def test_connection_pragmas(tmp_path):
    path = tmp_path / "pragma.qdaproj"
    conn = connect_db(path)
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    assert conn.execute("PRAGMA synchronous").fetchone()[0] == 2
    assert conn.execute("PRAGMA journal_mode").fetchone()[0].lower() == "delete"
    conn.close()


def test_project_create_validate_and_properties(tmp_path):
    path = tmp_path / "study.qdaproj"
    create_project(path, "Studi awal", "Peneliti", "Deskripsi")
    ok, properties = validate_project(path)
    assert ok and properties == "Studi awal"
    conn = connect_db(path)
    update_project_properties(conn, "Studi revisi", "Nama", "Catatan")
    assert get_project_properties(conn)["title"] == "Studi revisi"
    assert quick_check(conn) == (True, "ok")
    conn.close()


def test_overwrite_creates_backup_and_replaces_contents(tmp_path):
    path = tmp_path / "study.qdaproj"
    create_project(path, "Lama")
    conn = connect_db(path)
    with conn:
        conn.execute("INSERT INTO folder(name) VALUES('folder lama')")
    conn.close()
    create_project(path, "Baru", overwrite=True)
    assert list(tmp_path.glob("study.qdaproj.*.bak"))
    conn = connect_db(path)
    assert conn.execute("SELECT title FROM project").fetchone()[0] == "Baru"
    assert conn.execute("SELECT COUNT(*) FROM folder").fetchone()[0] == 0
    conn.close()


def test_lock_prevents_second_open_and_releases(tmp_path):
    path = tmp_path / "locked.qdaproj"
    first = ProjectLock.for_project(path)
    second = ProjectLock.for_project(path)
    first.acquire()
    with pytest.raises(ProjectAlreadyLockedError):
        second.acquire()
    first.release()
    second.acquire()
    second.release()


def test_cloud_sync_detection_is_heuristic(tmp_path):
    assert warn_if_cloud_synced(tmp_path / "OneDrive" / "project.qdaproj")
    assert not warn_if_cloud_synced(tmp_path / "local" / "project.qdaproj")
