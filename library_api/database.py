import os
import sqlite3
from collections.abc import Iterator
from pathlib import Path


DEFAULT_DATABASE_PATH = Path(__file__).resolve().parent.parent / "library.db"
DATABASE_PATH_ENV = "LIBRARY_DATABASE_PATH"


def get_database_path() -> Path:
    configured_path = os.getenv(DATABASE_PATH_ENV)
    return Path(configured_path).expanduser() if configured_path else DEFAULT_DATABASE_PATH


def connect_db(database_path: Path | str | None = None) -> sqlite3.Connection:
    path = Path(database_path) if database_path is not None else get_database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=5.0, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(database_path: Path | str | None = None) -> None:
    connection = connect_db(database_path)
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                isbn TEXT,
                published_year INTEGER,
                genre TEXT,
                available INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        connection.commit()
    finally:
        connection.close()


def get_db() -> Iterator[sqlite3.Connection]:
    connection = connect_db()
    try:
        yield connection
    finally:
        connection.close()