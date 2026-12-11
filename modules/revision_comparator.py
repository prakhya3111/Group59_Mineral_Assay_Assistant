
import pandas as pd


def compare_certificate_revisions(revisions, results):
    """
    Compare consecutive revisions of each certificate.

    Returns a DataFrame describing changed, added, or removed
    assay results.
    """

    changes = []

    # Process each certificate separately
    for certificate_id, certificate_revisions in revisions.groupby(
        "certificate_id"
    ):

        # Sort revisions in chronological/version order
        certificate_revisions = certificate_revisions.sort_values(
            "revision_number"
        )

        # Compare each revision with the previous one
        for i in range(1, len(certificate_revisions)):

            previous_revision = certificate_revisions.iloc[i - 1]
            current_revision = certificate_revisions.iloc[i]

            previous_results = results[
                results["revision_id"] == previous_revision["revision_id"]
            ]

            current_results = results[
                results["revision_id"] == current_revision["revision_id"]
            ]

            # Match assay results using expected_test_id
            comparison = previous_results.merge(
                current_results,
                on="expected_test_id",
                how="outer",
                suffixes=("_previous", "_current"),
                indicator=True
            )

            for _, row in comparison.iterrows():

                changed_fields = []

                if row["_merge"] == "left_only":
                    changed_fields.append("Result missing in current revision")

                elif row["_merge"] == "right_only":
                    changed_fields.append("New result in current revision")

                else:
                    fields_to_compare = [
                        "result_value",
                        "reported_sample_id",
                        "method_id",
                        "analyte",
                        "unit"
                    ]

                    for field in fields_to_compare:
                        previous_value = row[f"{field}_previous"]
                        current_value = row[f"{field}_current"]

                        if pd.isna(previous_value) and pd.isna(current_value):
                            continue

                        if previous_value != current_value:
                            changed_fields.append(field)

                if changed_fields:
                    changes.append({
                        "certificate_id": certificate_id,
                        "previous_revision": previous_revision["revision_id"],
                        "current_revision": current_revision["revision_id"],
                        "expected_test_id": row["expected_test_id"],
                        "changed_fields": ", ".join(changed_fields)
                    })

    return pd.DataFrame(changes)
