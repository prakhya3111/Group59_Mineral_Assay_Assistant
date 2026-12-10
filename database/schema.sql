PRAGMA foreign_keys = ON;

-- 1. Sample Lots
CREATE TABLE IF NOT EXISTS sample_lots (
    lot_id TEXT PRIMARY KEY,
    lot_name TEXT NOT NULL,
    mineral_type TEXT NOT NULL
);

-- 2. Samples
CREATE TABLE IF NOT EXISTS samples (
    sample_id TEXT PRIMARY KEY,
    lot_id TEXT NOT NULL,
    collection_date TEXT NOT NULL,

    FOREIGN KEY (lot_id)
        REFERENCES sample_lots(lot_id)
);

-- 3. Sample Splits
CREATE TABLE IF NOT EXISTS sample_splits (
    split_id TEXT PRIMARY KEY,
    sample_id TEXT NOT NULL,
    split_type TEXT NOT NULL,

    FOREIGN KEY (sample_id)
        REFERENCES samples(sample_id)
);

-- 4. Testing Methods
CREATE TABLE IF NOT EXISTS testing_methods (
    method_id TEXT PRIMARY KEY,
    method_name TEXT NOT NULL
);

-- 5. Expected Tests
CREATE TABLE IF NOT EXISTS expected_tests (
    expected_test_id TEXT PRIMARY KEY,
    split_id TEXT NOT NULL,
    method_id TEXT NOT NULL,
    analyte TEXT NOT NULL,
    expected_unit TEXT NOT NULL,

    FOREIGN KEY (split_id)
        REFERENCES sample_splits(split_id),

    FOREIGN KEY (method_id)
        REFERENCES testing_methods(method_id)
);

-- 6. Certificates
CREATE TABLE IF NOT EXISTS certificates (
    certificate_id TEXT PRIMARY KEY,
    laboratory_name TEXT NOT NULL,
    certificate_number TEXT NOT NULL,
    created_date TEXT NOT NULL
);

-- Certificate to Expected Tests Mapping
CREATE TABLE IF NOT EXISTS certificate_expected_tests (
    certificate_id TEXT NOT NULL,
    expected_test_id TEXT NOT NULL,

    PRIMARY KEY (certificate_id, expected_test_id),

    FOREIGN KEY (certificate_id)
        REFERENCES certificates(certificate_id),

    FOREIGN KEY (expected_test_id)
        REFERENCES expected_tests(expected_test_id)
);

-- 7. Certificate Revisions
CREATE TABLE IF NOT EXISTS certificate_revisions (
    revision_id TEXT PRIMARY KEY,
    certificate_id TEXT NOT NULL,
    revision_number INTEGER NOT NULL,
    issued_date TEXT NOT NULL,
    revision_status TEXT NOT NULL,

    FOREIGN KEY (certificate_id)
        REFERENCES certificates(certificate_id),

    UNIQUE (certificate_id, revision_number)
);

-- 8. Certificate Submissions
CREATE TABLE IF NOT EXISTS certificate_submissions (
    submission_id TEXT PRIMARY KEY,
    certificate_id TEXT NOT NULL,
    submission_date TEXT NOT NULL,
    submission_status TEXT NOT NULL,

    FOREIGN KEY (certificate_id)
        REFERENCES certificates(certificate_id)
);

-- 9. Certificate Results
CREATE TABLE IF NOT EXISTS certificate_results (
    result_id TEXT PRIMARY KEY,
    revision_id TEXT NOT NULL,
    expected_test_id TEXT NOT NULL,
    reported_sample_id TEXT NOT NULL,
    method_id TEXT,
    reported_method_name TEXT,
    analyte TEXT NOT NULL,
    result_value REAL NOT NULL,
    unit TEXT NOT NULL,

    FOREIGN KEY (revision_id)
        REFERENCES certificate_revisions(revision_id),

    FOREIGN KEY (expected_test_id)
        REFERENCES expected_tests(expected_test_id),

    FOREIGN KEY (method_id)
        REFERENCES testing_methods(method_id)
);
