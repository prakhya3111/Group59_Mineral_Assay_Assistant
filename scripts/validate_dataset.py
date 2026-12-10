
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

required_files = [
    "sample_lots.csv",
    "samples.csv",
    "sample_splits.csv",
    "testing_methods.csv",
    "expected_tests.csv",
    "certificates.csv",
    "certificate_revisions.csv",
    "certificate_submissions.csv",
    "certificate_results.csv"
]

# Load all CSV files
data = {}

print("DATASET FILE CHECK")
print("=" * 40)

for file_name in required_files:
    file_path = DATA_DIR / file_name

    if not file_path.exists():
        raise FileNotFoundError(f"Missing file: {file_name}")

    df = pd.read_csv(file_path)

    if df.empty:
        raise ValueError(f"Empty file: {file_name}")

    data[file_name.replace(".csv", "")] = df

    print(f"OK: {file_name} - {len(df)} records")


# Short names for easier access
lots = data["sample_lots"]
samples = data["samples"]
splits = data["sample_splits"]
methods = data["testing_methods"]
expected = data["expected_tests"]
certificates = data["certificates"]
revisions = data["certificate_revisions"]
submissions = data["certificate_submissions"]
results = data["certificate_results"]


# Check whether child IDs reference existing parent IDs
def check_relationship(child_df, child_column, parent_df, parent_column, relationship):
    invalid = child_df.loc[
        ~child_df[child_column].isin(parent_df[parent_column])
    ]

    if invalid.empty:
        print(f"PASS: {relationship}")
    else:
        print(f"FAIL: {relationship} - {len(invalid)} invalid references")


print("\nRELATIONSHIP CHECKS")
print("=" * 40)

check_relationship(
    samples, "lot_id", lots, "lot_id",
    "Samples -> Sample lots"
)

check_relationship(
    splits, "sample_id", samples, "sample_id",
    "Splits -> Samples"
)

check_relationship(
    expected, "split_id", splits, "split_id",
    "Expected tests -> Splits"
)

check_relationship(
    expected, "method_id", methods, "method_id",
    "Expected tests -> Testing methods"
)

check_relationship(
    revisions, "certificate_id", certificates, "certificate_id",
    "Revisions -> Certificates"
)

check_relationship(
    submissions, "certificate_id", certificates, "certificate_id",
    "Submissions -> Certificates"
)

check_relationship(
    results, "revision_id", revisions, "revision_id",
    "Results -> Revisions"
)

check_relationship(
    results, "expected_test_id", expected, "expected_test_id",
    "Results -> Expected tests"
)


# Check primary key uniqueness
print("\nDUPLICATE ID CHECKS")
print("=" * 40)

primary_keys = {
    "sample_lots": ("lot_id", lots),
    "samples": ("sample_id", samples),
    "sample_splits": ("split_id", splits),
    "testing_methods": ("method_id", methods),
    "expected_tests": ("expected_test_id", expected),
    "certificates": ("certificate_id", certificates),
    "certificate_revisions": ("revision_id", revisions),
    "certificate_submissions": ("submission_id", submissions),
    "certificate_results": ("result_id", results)
}

for table_name, (column, df) in primary_keys.items():
    duplicate_count = df[column].duplicated().sum()

    if duplicate_count == 0:
        print(f"PASS: {table_name} - unique {column}")
    else:
        print(f"FAIL: {table_name} - {duplicate_count} duplicate IDs")


print("\nDATA INTEGRITY CHECKS COMPLETED")


# --------------------------------------------------
# BUSINESS-LEVEL VALIDATION
# --------------------------------------------------

print("\nBUSINESS-LEVEL VALIDATION")
print("=" * 45)


# 1. Check sample ID mismatches
sample_check = results.merge(
    expected[["expected_test_id", "split_id"]],
    on="expected_test_id",
    how="left"
)

sample_mismatches = sample_check[
    sample_check["reported_sample_id"] != sample_check["split_id"]
]

print(
    "Sample ID mismatches:",
    len(sample_mismatches)
)


# 2. Check testing method mismatches
method_check = results.merge(
    expected[["expected_test_id", "method_id"]],
    on="expected_test_id",
    how="left",
    suffixes=("_reported", "_expected")
)

method_mismatches = method_check[
    method_check["method_id_reported"]
    != method_check["method_id_expected"]
]

print(
    "Testing method mismatches:",
    len(method_mismatches)
)


# 3. Check duplicate certificate submissions
submission_counts = submissions.groupby(
    "certificate_id"
).size()

duplicate_certificates = submission_counts[
    submission_counts > 1
]

extra_submissions = (
    submissions.groupby("certificate_id").size() - 1
).clip(lower=0).sum()

print(
    "Certificates with duplicate submissions:",
    len(duplicate_certificates)
)

print(
    "Extra duplicate submissions:",
    int(extra_submissions)
)


# 4. Validate revised certificate results
revision_data = results.merge(
    revisions[
        ["revision_id", "certificate_id", "revision_number"]
    ],
    on="revision_id",
    how="left"
)

revised_certificates = revisions[
    revisions["revision_number"] == 2
]["certificate_id"].unique()

valid_revisions = 0
revision_errors = []

for certificate_id in revised_certificates:

    original = revision_data[
        (revision_data["certificate_id"] == certificate_id)
        & (revision_data["revision_number"] == 1)
    ]

    revised = revision_data[
        (revision_data["certificate_id"] == certificate_id)
        & (revision_data["revision_number"] == 2)
    ]

    comparison = original.merge(
        revised,
        on="expected_test_id",
        suffixes=("_original", "_revised")
    )

    if (
        len(original) != len(revised)
        or len(comparison) != len(original)
    ):
        revision_errors.append(
            (certificate_id, "Different test records")
        )
        continue

    changed_results = (
        comparison["result_value_original"]
        != comparison["result_value_revised"]
    ).sum()

    if changed_results == 1:
        valid_revisions += 1
    else:
        revision_errors.append(
            (certificate_id, f"{changed_results} changed results")
        )


print(
    "Revised certificates checked:",
    len(revised_certificates)
)

print(
    "Certificates with exactly one changed result:",
    valid_revisions
)

print(
    "Revision validation errors:",
    revision_errors
)


print("=" * 45)
print("BUSINESS-LEVEL VALIDATION COMPLETED")

