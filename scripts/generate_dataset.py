# Mineral-Assay Assistant
# Synthetic Dataset Generator

import random
from pathlib import Path

import pandas as pd


# Set a fixed random seed for reproducible data
RANDOM_SEED = 42
random.seed(RANDOM_SEED)


# Identify the project and data directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"


# Load the existing base datasets

sample_lots = pd.read_csv(DATA_DIR / "sample_lots.csv")
samples = pd.read_csv(DATA_DIR / "samples.csv")
sample_splits = pd.read_csv(DATA_DIR / "sample_splits.csv")
testing_methods = pd.read_csv(DATA_DIR / "testing_methods.csv")


# Display dataset record counts
print("Existing Dataset Summary")
print("-------------------------")
print(f"Sample Lots: {len(sample_lots)}")
print(f"Samples: {len(samples)}")
print(f"Sample Splits: {len(sample_splits)}")
print(f"Testing Methods: {len(testing_methods)}")


# Generate Expected Tests

# Define expected analytes for each mineral type
MINERAL_ANALYTES = {
    "Iron Ore": ["Fe", "SiO2"],
    "Copper Ore": ["Cu", "Fe"],
    "Bauxite": ["Al2O3", "SiO2"],
    "Limestone": ["CaO", "MgO"],
    "Manganese Ore": ["Mn", "Fe"]
}

# Map analytes to testing methods
ANALYTE_METHODS = {
    "Fe": "METHOD-001",
    "SiO2": "METHOD-001",
    "Cu": "METHOD-002",
    "Al2O3": "METHOD-002",
    "CaO": "METHOD-001",
    "MgO": "METHOD-003",
    "Mn": "METHOD-003"
}

# Generate expected test records
expected_test_records = []

test_counter = 1

for _, split in sample_splits.iterrows():

    # Find the sample associated with this split
    sample = samples.loc[
        samples["sample_id"] == split["sample_id"]
    ].iloc[0]

    # Find the lot associated with this sample
    lot = sample_lots.loc[
        sample_lots["lot_id"] == sample["lot_id"]
    ].iloc[0]

    mineral_type = lot["mineral_type"]

    # Get the expected analytes for this mineral
    analytes = MINERAL_ANALYTES[mineral_type]

    for analyte in analytes:

        expected_test_records.append({
            "expected_test_id": f"EXPECTED-{test_counter:03d}",
            "split_id": split["split_id"],
            "method_id": ANALYTE_METHODS[analyte],
            "analyte": analyte,
            "expected_unit": "%"
        })

        test_counter += 1

# Convert records into a DataFrame
expected_tests = pd.DataFrame(expected_test_records)

# Save expected tests to CSV
expected_tests.to_csv(
    DATA_DIR / "expected_tests.csv",
    index=False
)

print(f"\nExpected Tests Generated: {len(expected_tests)}")


# Generate Certificates

LABORATORIES = [
    "GeoLab Analytics",
    "MineralTest Solutions",
    "TerraAssay Laboratories",
    "OreTech Testing Services"
]

certificate_records = []

for i in range(1, 51):

    laboratory = LABORATORIES[(i - 1) % len(LABORATORIES)]

    certificate_records.append({
        "certificate_id": f"CERT-{i:03d}",
        "laboratory_name": laboratory,
        "certificate_number": f"ASSAY-2026-{i:03d}",
        "created_date": (
            pd.Timestamp("2026-02-01")
            + pd.Timedelta(days=i - 1)
        ).strftime("%Y-%m-%d")
    })

# Convert records into a DataFrame
certificates = pd.DataFrame(certificate_records)

# Save certificates to CSV
certificates.to_csv(
    DATA_DIR / "certificates.csv",
    index=False
)

print(f"\nCertificates Generated: {len(certificates)}")

# Generate Certificate Revisions

revision_records = []

revision_counter = 1

for _, certificate in certificates.iterrows():

    certificate_id = certificate["certificate_id"]
    created_date = pd.to_datetime(certificate["created_date"])

    # Every certificate gets an original revision
    has_revision = int(certificate_id.split("-")[1]) >= 36

    revision_records.append({
        "revision_id": f"REV-{revision_counter:03d}",
        "certificate_id": certificate_id,
        "revision_number": 1,
        "issued_date": created_date.strftime("%Y-%m-%d"),
        "revision_status": "superseded" if has_revision else "current"
    })

    revision_counter += 1

    # Add a second revision for selected certificates
    if has_revision:

        revised_date = created_date + pd.Timedelta(days=5)

        revision_records.append({
            "revision_id": f"REV-{revision_counter:03d}",
            "certificate_id": certificate_id,
            "revision_number": 2,
            "issued_date": revised_date.strftime("%Y-%m-%d"),
            "revision_status": "current"
        })

        revision_counter += 1


# Convert records into a DataFrame
certificate_revisions = pd.DataFrame(revision_records)

# Save revision history to CSV
certificate_revisions.to_csv(
    DATA_DIR / "certificate_revisions.csv",
    index=False
)

print(f"\nCertificate Revisions Generated: {len(certificate_revisions)}")
print(
    "Certificates with revisions:",
    (certificate_revisions["revision_number"] == 2).sum()
)


# Generate Certificate Submissions

submission_records = []
submission_counter = 1

# Create one initial submission for every certificate
for _, certificate in certificates.iterrows():

    submission_records.append({
        "submission_id": f"SUB-{submission_counter:03d}",
        "certificate_id": certificate["certificate_id"],
        "submission_date": certificate["created_date"],
        "submission_status": "accepted"
    })

    submission_counter += 1


# Add five duplicate submissions
duplicate_certificates = certificates.head(5)

for _, certificate in duplicate_certificates.iterrows():

    submission_records.append({
        "submission_id": f"SUB-{submission_counter:03d}",
        "certificate_id": certificate["certificate_id"],
        "submission_date": (
            pd.to_datetime(certificate["created_date"])
            + pd.Timedelta(days=10)
        ).strftime("%Y-%m-%d"),
        "submission_status": "duplicate"
    })

    submission_counter += 1


# Convert records into a DataFrame
certificate_submissions = pd.DataFrame(submission_records)

# Save submissions to CSV
certificate_submissions.to_csv(
    DATA_DIR / "certificate_submissions.csv",
    index=False
)

print(f"\nCertificate Submissions Generated: {len(certificate_submissions)}")
print(
    "Duplicate Submissions:",
    (certificate_submissions["submission_status"] == "duplicate").sum()
)


# ==========================================
# Prepare Data for Certificate Results
# ==========================================

# Load the generated certificate revisions
certificate_revisions = pd.read_csv(
    DATA_DIR / "certificate_revisions.csv"
)

# Load the generated expected tests
expected_tests = pd.read_csv(
    DATA_DIR / "expected_tests.csv"
)

print("\nPreparing Certificate Results")
print("Certificate Revisions:", len(certificate_revisions))
print("Expected Tests:", len(expected_tests))


# ==========================================
# Generate Certificate Assay Results
# ==========================================

result_records = []
certificate_expected_test_records = []
result_counter = 1

# Store original assay values for revision comparison
original_result_values = {}



for _, revision in certificate_revisions.iterrows():

    # Identify the certificate
    certificate_index = int(
        revision["certificate_id"].split("-")[1]
    ) - 1

    # Assign 3 tests to the first 20 certificates
    # Assign 2 tests to the remaining 30 certificates
    if certificate_index < 20:
        tests_for_certificate = 3
        test_start = certificate_index * 3
    else:
        tests_for_certificate = 2
        test_start = 60 + (certificate_index - 20) * 2

    # Select the expected tests assigned to this certificate
    selected_tests = expected_tests.iloc[
        test_start:test_start + tests_for_certificate
    ]

    # Record expected tests for each certificate only once.
    # We use revision 1 to avoid duplicate mappings.
    if revision["revision_number"] == 1:

        for _, test in selected_tests.iterrows():

            certificate_expected_test_records.append({
                "certificate_id": revision["certificate_id"],
                "expected_test_id": test["expected_test_id"]
            })

    for test_position, (_, test) in enumerate(
        selected_tests.iterrows()
    ):

        reported_split_id = test["split_id"]
        reported_method_id = test["method_id"]

        reported_method_name = testing_methods.loc[
            testing_methods["method_id"] == reported_method_id,
            "method_name"
        ].iloc[0]

        expected_test_number = int(
            test["expected_test_id"].split("-")[1]
        )

        # Introduce controlled sample-ID mismatches
        if expected_test_number % 17 == 0:
            split_number = int(reported_split_id.split("-")[1])
            swapped_number = (split_number % len(sample_splits)) + 1
            reported_split_id = f"SPLIT-{swapped_number:03d}"

        # Introduce controlled testing-method mismatches
        if expected_test_number % 19 == 0:
            reported_method_id = "METHOD-004"
            reported_method_name = "Fire Assay"

        # Identify this certificate's expected test
        value_key = (
            revision["certificate_id"],
            test["expected_test_id"]
        )

        if revision["revision_number"] == 1:

            # Generate and store the original assay value
            result_value = round(random.uniform(1.0, 95.0), 2)

            original_result_values[value_key] = result_value

        else:

            # Reuse the original value for the revised certificate
            result_value = original_result_values[value_key]

            # Change only the first assay result in the revised certificate
            if test_position == 0:
                result_value = round(
                    max(0.01, min(100.0, result_value + 1.5)),
                    2
                )

        # Store the certificate result
        result_records.append({
            "result_id": f"RESULT-{result_counter:04d}",
            "revision_id": revision["revision_id"],
            "expected_test_id": test["expected_test_id"],
            "reported_sample_id": reported_split_id,
            "method_id": reported_method_id,
            "reported_method_name": reported_method_name,
            "analyte": test["analyte"],
            "result_value": result_value,
            "unit": test["expected_unit"]
        })

        result_counter += 1


# Convert records into a DataFrame
certificate_results = pd.DataFrame(result_records)

# Save results to CSV
certificate_results.to_csv(
    DATA_DIR / "certificate_results.csv",
    index=False
)

# Convert certificate-to-expected-test mapping into a DataFrame
certificate_expected_tests = pd.DataFrame(
    certificate_expected_test_records
)

# Save mapping to CSV
certificate_expected_tests.to_csv(
    DATA_DIR / "certificate_expected_tests.csv",
    index=False
)

print(
    f"Certificate Expected Tests Generated: "
    f"{len(certificate_expected_tests)}"
)

print(f"\nCertificate Results Generated: {len(certificate_results)}")
print(
    "Sample ID Mismatches:",
    (certificate_results["reported_sample_id"] !=
     certificate_results["expected_test_id"].map(
         expected_tests.set_index("expected_test_id")["split_id"]
     )).sum()
)





