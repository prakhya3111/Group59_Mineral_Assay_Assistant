
import sqlite3
from pathlib import Path
import pandas as pd

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# File paths
DATA_DIR = BASE_DIR / "data"
DATABASE_DIR = BASE_DIR / "database"
SCHEMA_FILE = DATABASE_DIR / "schema.sql"
DATABASE_FILE = DATABASE_DIR / "mineral_assistant.db"

# CSV files and their corresponding database tables
TABLE_FILES = {
    "sample_lots": "sample_lots.csv",
    "samples": "samples.csv",
    "sample_splits": "sample_splits.csv",
    "testing_methods": "testing_methods.csv",
    "expected_tests": "expected_tests.csv",
    "certificates": "certificates.csv",
    "certificate_expected_tests": "certificate_expected_tests.csv",
    "certificate_revisions": "certificate_revisions.csv",
    "certificate_submissions": "certificate_submissions.csv",
    "certificate_results": "certificate_results.csv"
}


def setup_database():

    DATABASE_DIR.mkdir(exist_ok=True)

    # Connect to SQLite database
    connection = sqlite3.connect(DATABASE_FILE)

    try:
        # Enable foreign-key enforcement
        connection.execute("PRAGMA foreign_keys = ON")

        cursor = connection.cursor()

        # Create all tables using schema.sql
        with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
            schema = file.read()

        cursor.executescript(schema)

        # Clear old records before importing fresh data.
        # Delete child tables before parent tables.
        delete_order = [
            "certificate_results",
            "certificate_submissions",
            "certificate_revisions",
            "certificate_expected_tests",
            "expected_tests",
            "sample_splits",
            "samples",
            "certificates",
            "testing_methods",
            "sample_lots"
        ]

        for table in delete_order:
            cursor.execute(f"DELETE FROM {table}")

        # Import CSV records into database tables
        for table, filename in TABLE_FILES.items():

            csv_path = DATA_DIR / filename

            dataframe = pd.read_csv(csv_path)

            dataframe.to_sql(
                table,
                connection,
                if_exists="append",
                index=False
            )

            print(f"Imported {len(dataframe)} records into {table}")

        # Verify foreign-key relationships
        foreign_key_errors = cursor.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if foreign_key_errors:
            raise RuntimeError(
                f"Foreign-key validation failed: {foreign_key_errors}"
            )

        connection.commit()

        print("\nDatabase created successfully!")
        print(f"Database location: {DATABASE_FILE}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    setup_database()
