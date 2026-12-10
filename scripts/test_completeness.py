
import sqlite3
from pathlib import Path

import pandas as pd

from modules.completeness_checker import detect_missing_tests


# Locate the project and database
PROJECT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_DIR / "database" / "mineral_assistant.db"

# Select a revision to test
REVISION_ID = "REV-002"


def main():

    connection = sqlite3.connect(DB_PATH)

    try:
        # Get the revision and its certificate ID
        revision_info = pd.read_sql_query(
            """
            SELECT revision_id, certificate_id
            FROM certificate_revisions
            WHERE revision_id = ?
            """,
            connection,
            params=(REVISION_ID,)
        )

        if revision_info.empty:
            print(f"Revision not found: {REVISION_ID}")
            return

        certificate_id = revision_info.iloc[0]["certificate_id"]

        # Get all tests expected for this certificate
        expected_df = pd.read_sql_query(
            """
            SELECT expected_test_id
            FROM certificate_expected_tests
            WHERE certificate_id = ?
            """,
            connection,
            params=(certificate_id,)
        )

        expected_test_ids = expected_df["expected_test_id"].tolist()

        # Get tests actually reported in this revision
        reported_results = pd.read_sql_query(
            """
            SELECT *
            FROM certificate_results
            WHERE revision_id = ?
            """,
            connection,
            params=(REVISION_ID,)
        )

        # Simulate one missing test for testing
        #reported_results = reported_results.iloc[:-1].copy()

        # Detect missing tests
        missing = detect_missing_tests(
            reported_results,
            expected_test_ids
        )

        print("\nCERTIFICATE COMPLETENESS CHECK")
        print("==============================")
        print("Certificate:", certificate_id)
        print("Revision:", REVISION_ID)
        print("Expected tests:", len(expected_test_ids))
        print("Reported tests:", len(reported_results))
        print("Missing tests:", len(missing))

        if not missing.empty:
            print("\nMissing test details:")
            print(missing.to_string(index=False))
        else:
            print("\nAll expected tests have been reported.")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
