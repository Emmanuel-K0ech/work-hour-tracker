import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATABASE = Path(
    os.getenv(
        "DATABASE_PATH",
        str(BASE_DIR / "timetracker.db")
    )
).expanduser().resolve()


def get_db_connection():
    DATABASE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DATABASE,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    return connection
