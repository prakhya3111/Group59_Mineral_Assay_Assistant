
import pandas as pd

from modules.certificate_validator import validate_certificate_results
from modules.completeness_checker import (
    detect_missing_tests,
    detect_duplicate_tests
)
from modules.revision_comparator import compare_certificate_revisions


def reconcile_certificate(
    certificate_id,
    revision_id,
    results,
    expected_tests,
    certificate_expected_tests,
    revisions
):
    """
    Run all reconciliation checks for one certificate revision.
    """

    # 1. Retrieve the expected tests assigned to this certificate
    mapping = certificate_expected_tests[
        certificate_expected_tests["certificate_id"] == certificate_id
    ]

    expected_test_ids = mapping["expected_test_id"].tolist()

    expected = expected_tests[
        expected_tests["expected_test_id"].isin(expected_test_ids)
    ].copy()

    # 2. Retrieve the reported results for this revision
    revision_results = results[
        results["revision_id"] == revision_id
    ].copy()

    # 3. Validate sample IDs and testing methods
    validation_issues = validate_certificate_results(
        revision_results,
        expected
    )

    # 4. Check for missing expected tests
    missing_tests = detect_missing_tests(
        revision_results,
        expected_test_ids
    )

    duplicate_tests = detect_duplicate_tests(revision_results)

    # 5. Compare certificate revisions
    certificate_revisions = revisions[
        revisions["certificate_id"] == certificate_id
    ].copy()

    revision_changes = compare_certificate_revisions(
        certificate_revisions,
        results
    )

    # Keep only changes belonging to this certificate
    if not revision_changes.empty:
        revision_changes = revision_changes[
            revision_changes["certificate_id"] == certificate_id
        ]

    # Determine overall reconciliation status
    if (
    not validation_issues.empty
    or not missing_tests.empty
    or not duplicate_tests.empty
    ):
        reconciliation_status = "REQUIRES REVIEW"
    else:
        reconciliation_status = "RECONCILED"

    # 6. Return a consolidated report
    return {
        "certificate_id": certificate_id,
        "revision_id": revision_id,
        "expected_test_count": len(expected_test_ids),
        "reported_test_count": len(revision_results),
        "validation_issues": validation_issues,
        "missing_tests": missing_tests,
        "duplicate_tests": duplicate_tests,
        "revision_changes": revision_changes,
        "reconciliation_status": reconciliation_status
    }
