"""Service functions for managing work entries."""

from datetime import date as calendar_date
from pydantic import ValidationError

from app.schemas import EntryCreate
from app.database import get_db_connection
import sqlite3


# Validate entry data using the existing Pydantic schema
def validate_entry(date, hours_worked, hourly_rate):
    try:
        return EntryCreate(
            date=date,
            hours_worked=hours_worked,
            hourly_rate=hourly_rate
        )
    except ValidationError:
        return None


# Validate calendar dates
def is_valid_date(value):
    if not isinstance(value, str):
        return False

    try:
        return calendar_date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


# Save a new work entry
def save_entry(date, hours_worked, hourly_rate):

    entry = validate_entry(date, hours_worked, hourly_rate)

    if entry is None:
        return {
            "success": False,
            "message": "Invalid date, working hours or hourly rate"
        }

    date = entry.date
    hours_worked = entry.hours_worked
    hourly_rate = entry.hourly_rate

    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        # Check for duplicate entries
        cursor.execute("""
            SELECT * FROM work_entries
            WHERE date = ?
        """, (date,))

        rows = cursor.fetchall()

        if rows:
            return {
                "success": False,
                "message": "An entry already exists for this date"
            }

        cursor.execute("""
            INSERT INTO work_entries
            (date, hours_worked, hourly_rate)
            VALUES (?, ?, ?)
        """, (date, hours_worked, hourly_rate))

        conn.commit()

        return {
            "success": True,
            "message": "Entry saved successfully",
            "data": {
                "date": date,
                "hours_worked": hours_worked,
                "hourly_rate": hourly_rate
            }
        }

    except sqlite3.IntegrityError as exc:
        conn.rollback()

        if exc.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            return {
                "success": False,
                "message": "An entry already exists for this date"
            }

        raise

    finally:
        conn.close()


# Retrieve all work entries
def get_entries():

    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM work_entries
        """)

        rows = cursor.fetchall()

        entries = [dict(row) for row in rows]

        return {
            "success": True,
            "message": "Entries retrieved successfully",
            "data": entries
        }

    finally:
        conn.close()


# Retrieve a single entry by its date
def get_entry(date: str):

    if not is_valid_date(date):
        return {
            "success": False,
            "message": "Invalid date. Use YYYY-MM-DD format"
        }

    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM work_entries
            WHERE date = ?
        """, (date,))

        row = cursor.fetchone()

        if row:
            return {
                "success": True,
                "message": "Entry retrieved successfully",
                "data": dict(row)
            }

        return {
            "success": False,
            "message": "Entry not found"
        }

    finally:
        conn.close()


# Retrieve a summary within a specified date range
def get_summary(start_date: str, end_date: str):

    if not is_valid_date(start_date) or not is_valid_date(end_date):
        return {
            "success": False,
            "message": "Invalid date. Use YYYY-MM-DD format"
        }

    if start_date > end_date:
        return {
            "success": False,
            "message": "Start date cannot be after end date"
        }

    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM work_entries
            WHERE date BETWEEN ? AND ?
        """, (start_date, end_date))

        rows = cursor.fetchall()

        total_hours = 0
        total_earnings = 0

        # Calculate total hours and earnings
        for row in rows:
            total_hours += row["hours_worked"]
            total_earnings += (
                row["hours_worked"] * row["hourly_rate"]
            )

        return {
            "success": True,
            "message": "Summary generated successfully",
            "data": {
                "start_date": start_date,
                "end_date": end_date,
                "total_hours": round(total_hours, 2),
                "total_earnings": round(total_earnings, 2)
            }
        }

    finally:
        conn.close()


# Update an existing work entry
def update_entry(date: str, hours_worked: float, hourly_rate: float):

    entry = validate_entry(date, hours_worked, hourly_rate)

    if entry is None:
        return {
            "success": False,
            "message": "Invalid date, working hours or hourly rate"
        }

    date = entry.date
    hours_worked = entry.hours_worked
    hourly_rate = entry.hourly_rate

    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        # Check whether the entry exists
        cursor.execute("""
            SELECT * FROM work_entries
            WHERE date = ?
        """, (date,))

        row = cursor.fetchone()

        if not row:
            return {
                "success": False,
                "message": "Entry not found"
            }

        cursor.execute("""
            UPDATE work_entries
            SET hours_worked = ?, hourly_rate = ?
            WHERE date = ?
        """, (hours_worked, hourly_rate, date))

        conn.commit()

        return {
            "success": True,
            "message": "Entry updated successfully",
            "data": {
                "date": date,
                "hours_worked": hours_worked,
                "hourly_rate": hourly_rate
            }
        }

    finally:
        conn.close()
