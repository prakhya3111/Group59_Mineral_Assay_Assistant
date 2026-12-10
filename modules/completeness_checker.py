
import pandas as pd


def detect_missing_tests(revision_results, expected_test_ids):
    """
    Identify expected tests that are absent from certificate results.
    """
    expected_ids = set(expected_test_ids)

    reported_ids = set(
        revision_results["expected_test_id"].dropna()
    )

    missing_ids = expected_ids - reported_ids

    return pd.DataFrame({
        "expected_test_id": sorted(missing_ids),
        "issue": ["Missing expected test"] * len(missing_ids)
    })


def detect_duplicate_tests(revision_results):
    """
    Identify expected test IDs reported more than once
    within the same certificate revision.
    """
    duplicate_counts = (
        revision_results["expected_test_id"]
        .dropna()
        .value_counts()
    )

    duplicates = duplicate_counts[duplicate_counts > 1]

    return pd.DataFrame({
        "expected_test_id": duplicates.index,
        "duplicate_count": duplicates.values,
        "issue": ["Duplicate reported test"] * len(duplicates)
    })
