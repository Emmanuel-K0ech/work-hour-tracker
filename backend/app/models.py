from app.database import get_db_connection


def create_tables():
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS work_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                hours_worked REAL NOT NULL,
                hourly_rate REAL NOT NULL
            )
        """)

        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_work_entries_date
            ON work_entries(date)
        """)

        conn.commit()

    finally:
        conn.close()
