from __future__ import annotations

import json
import os
import socket
import sqlite3
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

LOCK_SUFFIX = ".lock"


def connect_db(path: str | os.PathLike[str]) -> sqlite3.Connection:
    """Create every SQLite connection with the project's durability settings."""
    conn = sqlite3.connect(str(path), timeout=5.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = DELETE")
    conn.execute("PRAGMA synchronous = FULL")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


def initialize_schema(conn: sqlite3.Connection) -> None:
    schema_path = Path(__file__).parent / "migrations" / "001_init.sql"
    conn.executescript(schema_path.read_text(encoding="utf-8"))
    conn.commit()


def backup_database(conn: sqlite3.Connection, path: str | os.PathLike[str]) -> str | None:
    source = Path(path)
    if not source.exists():
        return None
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_path = source.with_name(f"{source.name}.{stamp}.bak")
    target = sqlite3.connect(str(backup_path))
    try:
        conn.backup(target)
        target.commit()
    finally:
        target.close()
    return str(backup_path)


def quick_check(conn: sqlite3.Connection) -> tuple[bool, str]:
    result = conn.execute("PRAGMA quick_check").fetchone()[0]
    return result == "ok", result


@dataclass
class ProjectLock:
    """Exclusive sidecar lock. The lock is intentionally not auto-stolen."""
    project_path: Path
    lock_path: Path
    acquired: bool = False

    @classmethod
    def for_project(cls, project_path: str | os.PathLike[str]) -> "ProjectLock":
        path = Path(project_path).expanduser().resolve()
        return cls(path, Path(f"{path}{LOCK_SUFFIX}"))

    def acquire(self) -> None:
        payload = {
            "pid": os.getpid(),
            "host": socket.gethostname(),
            "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "project": str(self.project_path),
        }
        try:
            fd = os.open(str(self.lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as exc:
            try:
                details = json.loads(self.lock_path.read_text(encoding="utf-8"))
            except Exception:
                details = {"status": "lock file tidak dapat dibaca"}
            raise ProjectAlreadyLockedError(
                f"Proyek tampaknya sedang dibuka. Lock: {self.lock_path}. Detail: {details}"
            ) from exc
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(payload, stream, ensure_ascii=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            self.acquired = True
        except Exception:
            try:
                self.lock_path.unlink(missing_ok=True)
            finally:
                raise

    def release(self) -> None:
        if not self.acquired:
            return
        try:
            details = json.loads(self.lock_path.read_text(encoding="utf-8"))
            if details.get("pid") == os.getpid() and details.get("host") == socket.gethostname():
                self.lock_path.unlink(missing_ok=True)
        except FileNotFoundError:
            pass
        finally:
            self.acquired = False


class ProjectAlreadyLockedError(RuntimeError):
    pass
