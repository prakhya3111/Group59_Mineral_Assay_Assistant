# Dataset Schema
## Project: Mineral-Assay Certificate Validation and Sample-Lot Reconciliation Assistant

All records in this dataset are synthetically generated for academic project testing. No real laboratory or mineral-assay records are used.

## 1. sample_lots.csv
Stores information about mineral sample lots.

| Column | Description |
|---|---|
| lot_id | Unique identifier for the lot |
| lot_name | Name or description of the lot |
| mineral_type | Type of mineral |

## 2. samples.csv
Stores individual samples collected from each lot.

| Column | Description |
|---|---|
| sample_id | Unique sample identifier |
| lot_id | Lot to which the sample belongs |
| collection_date | Date the sample was collected |

## 3. sample_splits.csv
Stores splits created from individual samples.

| Column | Description |
|---|---|
| split_id | Unique split identifier |
| sample_id | Parent sample identifier |
| split_type | Type or label of the split |

## 4. testing_methods.csv
Stores laboratory testing methods.

| Column | Description |
|---|---|
| method_id | Unique method identifier |
| method_name | Name of the testing method |

## 5. expected_tests.csv
Stores tests expected for each sample split.

| Column | Description |
|---|---|
| expected_test_id | Unique expected-test identifier |
| split_id | Split expected to be tested |
| method_id | Expected testing method |
| analyte | Mineral component or element being measured |
| expected_unit | Expected unit of measurement |

## 6. certificates.csv
Stores assay certificate information.

| Column | Description |
|---|---|
| certificate_id | Internal unique certificate identifier |
| laboratory_name | Name of the laboratory |
| certificate_number | Certificate number assigned by the laboratory |
| created_date | Certificate creation date |

## 7. certificate_revisions.csv
Stores certificate revision history.

| Column | Description |
|---|---|
| revision_id | Unique revision identifier |
| certificate_id | Certificate to which the revision belongs |
| revision_number | Revision sequence number |
| issued_date | Date the revision was issued |
| revision_status | Status of the revision, such as original, revised, or superseded |

## 8. certificate_results.csv
Stores the results reported in each certificate revision.

| Column | Description |
|---|---|
| result_id | Unique result identifier |
| revision_id | Certificate revision containing the result |
| expected_test_id | Expected test this result is intended to address |
| reported_sample_id | Sample or split identifier printed on the certificate |
| method_id | Recognized testing method, if available |
| reported_method_name | Method name exactly as reported |
| analyte | Analyte reported by the laboratory |
| result_value | Reported measurement value |
| unit | Unit reported by the laboratory |

## Data validation scenarios

The synthetic dataset will include examples of:

1. Correct certificate-to-sample matching.
2. Incorrect or swapped sample/split identifiers.
3. Testing method mismatches.
4. Certificates with multiple revisions.
5. Duplicate certificate submissions.
6. Missing or incomplete certificate information.
7. Changed results between certificate revisions.

The original reported values and identifiers must be preserved. The application should flag discrepancies rather than silently correcting source data.
