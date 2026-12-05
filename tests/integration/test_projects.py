from pathlib import Path
from qdapp.services.projects import create_project, validate_project
from qdapp.db.connection import connect_db

def test_overwrite_creates_backup_and_clean_project(tmp_path):
    path = str(tmp_path / "study.qdaproj")
    create_project(path, "Old project")
    conn = connect_db(path)
    with conn:
        conn.execute("INSERT INTO folder(name) VALUES('old folder')")
    conn.close()
    create_project(path, "New project", overwrite=True)
    backups = list(tmp_path.glob("study.qdaproj.*.bak"))
    assert backups, "overwritten project must have a recovery backup"
    ok, title = validate_project(path)
    assert ok and title == "New project"
    conn = connect_db(path)
    assert conn.execute("SELECT COUNT(*) FROM folder").fetchone()[0] == 0
    conn.close()
