import sqlite3
import pandas as pd


def validate_certificate_results(results, expected_tests):
    """
    Compare reported certificate results against expected tests
    and provide expected versus reported values for discrepancies.
    """

    validation_issues = []

    for _, result in results.iterrows():

        expected = expected_tests[
            expected_tests["expected_test_id"] == result["expected_test_id"]
        ]

        if expected.empty:
            validation_issues.append({
                "result_id": result["result_id"],
                "expected_test_id": result["expected_test_id"],
                "issue": "Unknown expected test ID",
                "expected_value": "Valid expected test ID",
                "reported_value": result["expected_test_id"]
            })
            continue

        expected = expected.iloc[0]

        checks = [
            (
                "Sample ID mismatch",
                expected["split_id"],
                result["reported_sample_id"]
            ),
            (
                "Testing method mismatch",
                expected["method_id"],
                result["method_id"]
            ),
            (
                "Analyte mismatch",
                expected["analyte"],
                result["analyte"]
            ),
            (
                "Unit mismatch",
                expected["expected_unit"],
                result["unit"]
            )
        ]

        for issue, expected_value, reported_value in checks:

            if expected_value != reported_value:
                validation_issues.append({
                    "result_id": result["result_id"],
                    "expected_test_id": result["expected_test_id"],
                    "issue": issue,
                    "expected_value": expected_value,
                    "reported_value": reported_value
                })

    return pd.DataFrame(
        validation_issues,
        columns=[
            "result_id",
            "expected_test_id",
            "issue",
            "expected_value",
            "reported_value"
        ]
    )


def detect_missing_tests(results, expected_test_ids):
    """
    Identify expected tests that are absent from a certificate revision.
    """

    reported_test_ids = set(results["expected_test_id"].dropna())

    expected_test_ids = set(expected_test_ids)

    missing_test_ids = expected_test_ids - reported_test_ids

    missing_tests = []

    for test_id in sorted(missing_test_ids):
        missing_tests.append({
            "expected_test_id": test_id,
            "issue": "Expected test missing from certificate"
        })

    return pd.DataFrame(
        missing_tests,
        columns=["expected_test_id", "issue"]
    )