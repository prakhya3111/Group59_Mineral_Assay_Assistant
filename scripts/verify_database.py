
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "mineral_assistant.db"

connection = sqlite3.connect(DB_PATH)

# Enable foreign-key checks for this connection
connection.execute("PRAGMA foreign_keys = ON")

cursor = connection.cursor()

tables = [
    "sample_lots",
    "samples",
    "sample_splits",
    "testing_methods",
    "expected_tests",
    "certificates",
    "certificate_expected_tests",
    "certificate_revisions",
    "certificate_submissions",
    "certificate_results"
]

print("DATABASE VERIFICATION")
print("=====================")

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"{table}: {count} records")

# Check foreign-key integrity
cursor.execute("PRAGMA foreign_key_check")
errors = cursor.fetchall()

print("\nFOREIGN KEY CHECK")

if errors:
    print("FAILED:", errors)
else:
    print("PASSED: No foreign-key violations")

connection.close()
