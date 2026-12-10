
import sqlite3
from pathlib import Path

import pandas as pd

from modules.certificate_reconciler import reconcile_certificate


# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"
DB_PATH = PROJECT_DIR / "database" / "mineral_assistant.db"


# Test scenarios
TEST_CASES = [
    ("Normal certificate", "CERT-002", "REV-002",
     "RECONCILED", None, None, False),

    ("Sample ID mismatch", "CERT-006", "REV-006",
     "REQUIRES REVIEW", "Sample ID mismatch", None, False),

    ("Testing method mismatch", "CERT-007", "REV-007",
     "REQUIRES REVIEW", "Testing method mismatch", None, False),

    ("Analyte mismatch", "CERT-002", "REV-002",
     "REQUIRES REVIEW", "Analyte mismatch", "analyte", False),

    ("Unit mismatch", "CERT-002", "REV-002",
     "REQUIRES REVIEW", "Unit mismatch", "unit", False),

    ("Duplicate reported result", "CERT-002", "REV-002",
     "REQUIRES REVIEW", None, "duplicate", True),
]


def main():

    # Load CSV datasets once
    results = pd.read_csv(DATA_DIR / "certificate_results.csv")
    expected_tests = pd.read_csv(DATA_DIR / "expected_tests.csv")
    revisions = pd.read_csv(DATA_DIR / "certificate_revisions.csv")

    # Load certificate-to-expected-test mappings
    with sqlite3.connect(DB_PATH) as connection:
        certificate_expected_tests = pd.read_sql_query(
            """
            SELECT certificate_id, expected_test_id
            FROM certificate_expected_tests
            """,
            connection
        )

    passed = 0
    failed = 0

    # Execute each test scenario
    for name, certificate_id, revision_id, expected_status, expected_issue, mutation, expected_duplicate in TEST_CASES:

        print("\n" + "=" * 55)
        print("TEST:", name)
        print("Certificate:", certificate_id)
        print("Revision:", revision_id)

        # Create a temporary copy for each test
        test_results = results.copy(deep=True)

        # Introduce controlled mismatches for testing
        if mutation:
            target_index = test_results.index[
                test_results["revision_id"] == revision_id
            ][0]

            if mutation == "analyte":
                test_results.loc[target_index, "analyte"] = "TEST_ANALYTE"

            elif mutation == "unit":
                test_results.loc[target_index, "unit"] = "ppm"
            
            elif mutation == "duplicate":
                duplicate_row = test_results.loc[target_index].copy()
                duplicate_row["result_id"] = "TEST-DUPLICATE-001"

                test_results = pd.concat(
                    [test_results, duplicate_row.to_frame().T],
                    ignore_index=True
                )

        report = reconcile_certificate(
            certificate_id,
            revision_id,
            test_results,
            expected_tests,
            certificate_expected_tests,
            revisions
        )

        actual_status = report["reconciliation_status"]
        issues = report["validation_issues"]
        duplicates = report["duplicate_tests"]

        print("Expected status:", expected_status)
        print("Actual status:", actual_status)

        if not duplicates.empty:
            print("\nDuplicate reported tests:")
            print(duplicates.to_string(index=False))

        if not issues.empty:
            print("\nValidation issues:")
            print(issues.to_string(index=False))

        # Check the expected reconciliation status
        status_ok = actual_status == expected_status

        # Check the expected validation issue, if applicable
        issue_ok = (
            expected_issue is None
            or (
                not issues.empty
                and expected_issue in issues["issue"].values
            )
        )

        duplicate_ok = (
            not duplicates.empty
            if expected_duplicate
            else duplicates.empty
        )


        if status_ok and issue_ok and duplicate_ok:
            print("\nTEST RESULT: PASSED")
            passed += 1
        else:
            print("\nTEST RESULT: FAILED")
            failed += 1

    print("\n" + "=" * 55)
    print("TEST SUMMARY")
    print("Total tests:", len(TEST_CASES))
    print("Passed:", passed)
    print("Failed:", failed)


if __name__ == "__main__":
    main()
