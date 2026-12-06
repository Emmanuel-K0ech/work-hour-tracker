import tempfile
from pathlib import Path

from app import database
from app.models import create_tables
from app.services.entry import (
    save_entry,
    get_entries,
    get_entry,
    update_entry,
    get_summary,
)


def run_tests():
    original_database = database.DATABASE

    with tempfile.TemporaryDirectory() as temp_dir:

        database.DATABASE = Path(temp_dir) / "test.db"

        try:
            create_tables()

            passed = 0
            total = 0

            def check(name, condition):
                nonlocal passed, total

                total += 1

                if condition:
                    passed += 1

                print(f"{'PASS' if condition else 'FAIL'}: {name}")

            # 1. Empty database
            result = get_entries()

            check(
                "Empty database",
                result["success"] and result["data"] == []
            )

            # 2. Save first entry
            result = save_entry("2026-12-01", 7, 14)

            check(
                "Save first entry",
                result["success"] is True
            )

            # 3. Save second entry
            result = save_entry("2026-12-02", 8, 15)

            check(
                "Save second entry",
                result["success"] is True
            )

            # 4. Reject duplicate entry
            result = save_entry("2026-12-01", 5, 14)

            check(
                "Reject duplicate entry",
                result["success"] is False
            )

            # 5. Retrieve all entries
            result = get_entries()

            check(
                "Retrieve all entries",
                result["success"] and len(result["data"]) == 2
            )

            # 6. Retrieve a specific entry
            result = get_entry("2026-12-01")

            check(
                "Retrieve specific entry",
                result["success"]
                and result["data"]["hours_worked"] == 7
                and result["data"]["hourly_rate"] == 14
            )

            # 7. Calculate summary
            result = get_summary("2026-12-01", "2026-12-02")

            check(
                "Calculate total hours",
                result["success"]
                and result["data"]["total_hours"] == 15
            )

            check(
                "Calculate total earnings",
                result["success"]
                and result["data"]["total_earnings"] == 218
            )

            # 9. Update existing entry
            result = update_entry("2026-12-01", 10, 14)

            check(
                "Update existing entry",
                result["success"] is True
            )

            # 10. Verify updated entry
            result = get_entry("2026-12-01")

            check(
                "Verify updated entry",
                result["success"]
                and result["data"]["hours_worked"] == 10
            )

            # 11. Verify updated summary
            result = get_summary("2026-12-01", "2026-12-02")

            check(
                "Updated summary hours",
                result["success"]
                and result["data"]["total_hours"] == 18
            )

            check(
                "Updated summary earnings",
                result["success"]
                and result["data"]["total_earnings"] == 260
            )

            # 13. Retrieve nonexistent entry
            result = get_entry("2026-12-03")

            check(
                "Retrieve nonexistent entry",
                result["success"] is False
            )

            # 14. Update nonexistent entry
            result = update_entry("2026-12-03", 7, 14)

            check(
                "Reject nonexistent entry update",
                result["success"] is False
            )

            # 15. Empty date range
            result = get_summary("2026-11-01", "2026-11-30")

            check(
                "Empty summary range",
                result["success"]
                and result["data"]["total_hours"] == 0
                and result["data"]["total_earnings"] == 0
            )

            # 16. Reject invalid entry
            result = save_entry("2026-12-04", 30, 14)

            check(
                "Reject invalid entry",
                result["success"] is False
            )

            # 17. Verify database integrity
            result = get_entries()

            check(
                "Database integrity preserved",
                result["success"] and len(result["data"]) == 2
            )

            print(f"\nTotal: {passed}/{total} tests passed")

            if passed != total:
                raise SystemExit(1)

        finally:
            database.DATABASE = original_database


if __name__ == "__main__":
    run_tests()
