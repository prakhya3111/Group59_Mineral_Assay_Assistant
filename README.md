# Mineral-Assay Assistant
### Certificate Validation and Sample-Lot Reconciliation

**Course:** Conversational AI  
**Assignment:** Phase I  
**Group:** 59

## 1. Project Overview

The Mineral-Assay Assistant is a conversational AI-based application designed to support mineral assay certificate validation and sample-lot reconciliation.

Mineral assay certificates contain analytical results used to determine the composition and quality of mineral samples. Manually checking these certificates against expected sample records can be time-consuming and may lead to inconsistencies going unnoticed.

This project provides a data-driven assistant that helps users retrieve sample-lot information, validate certificate results, identify missing or duplicate tests, and track changes across certificate revisions.

## 2. Objectives

The primary objectives of the project are to:

- Simplify sample-lot information retrieval.
- Validate reported certificate results against expected testing records.
- Identify inconsistencies in sample references, testing methods, analytes, and units.
- Detect missing and duplicate test results.
- Compare certificate revisions and identify changes.
- Provide conversational responses to user queries using a Gemini-based language model.

## 3. Key Features

### Sample Management
- Retrieve sample-lot details.
- View samples associated with a lot.
- Retrieve sample splits.
- Identify certificates associated with a sample lot.

### Certificate Validation
- Validate reported sample references.
- Verify testing methods, analytes, and units.
- Identify inconsistencies between expected and reported test information.
- Display reconciliation status.

### Completeness Checking
- Identify expected tests that are missing from a certificate revision.

### Duplicate Detection
- Identify multiple reported results associated with the same expected test.

### Certificate Revision Tracking
- View certificate revision history.
- Compare consecutive revisions.
- Identify added, removed, or modified test results.

### Conversational Assistant
- Accept natural-language queries.
- Retrieve relevant information from the database.
- Maintain conversational context for follow-up questions.
- Use the Gemini API to generate conversational responses.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Database | SQLite |
| Data Processing | Pandas |
| Conversational AI | Google Gemini API |
| Environment Configuration | python-dotenv |
| Testing | Python test scripts |

## 5. Project Structure

```text
Group59_Mineral_Assistant/
│
├── data/
│   ├── certificate_expected_tests.csv
│   ├── certificate_results.csv
│   ├── certificate_revisions.csv
│   ├── certificate_submissions.csv
│   ├── certificates.csv
│   ├── dataset_schema.md
│   ├── expected_tests.csv
│   ├── sample_lots.csv
│   ├── sample_splits.csv
│   ├── samples.csv
│   └── testing_methods.csv
│
├── database/
│   └── schema.sql
│
├── modules/
│   ├── certificate_reconciler.py
│   ├── certificate_validator.py
│   ├── completeness_checker.py
│   ├── database.py
│   ├── gemini_client.py
│   ├── revision_comparator.py
│   └── sample_lot_queries.py
│
├── scripts/
│   ├── generate_dataset.py
│   ├── setup_database.py
│   ├── test_completeness.py
│   ├── test_gemini.py
│   ├── test_reconciliation.py
│   ├── test_revision_comparison.py
│   ├── validate_dataset.py
│   └── verify_database.py
│
├── .env.example
├── .gitignore
├── app.py
├── requirements.txt
└── README.md
```

## 6. Installation and Setup

### Prerequisites

- Python 3.10 or above
- pip
- Git
- A Google Gemini API key

### Step 1: Clone the repository

```bash
git clone <repository-url>
cd Group59_Mineral_Assistant
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the Gemini API key

Create a `.env` file in the project root directory.

Add the following:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with your own Gemini API key.

**Important:** Do not commit the `.env` file or expose your API key in the repository.

### Step 5: Set up the database

The application uses SQLite for storing sample, testing, certificate, and revision information.

The database schema is available in:

```text
database/schema.sql
```

To create and populate the database from the CSV datasets, run:

```bash
python scripts/setup_database.py
```

### Step 6: Run the application

Start the Streamlit application using:

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

## 7. Application Modules

| Module | Responsibility |
|---|---|
| `database.py` | Establishes SQLite database connections. |
| `sample_lot_queries.py` | Retrieves sample-lot details, sample splits, and associated certificates. |
| `certificate_validator.py` | Validates reported certificate results against expected testing information. |
| `completeness_checker.py` | Identifies missing expected tests. |
| `certificate_reconciler.py` | Combines validation and completeness checks to determine reconciliation status. |
| `revision_comparator.py` | Compares consecutive certificate revisions. |
| `gemini_client.py` | Integrates the Gemini API for conversational response generation. |
| `app.py` | Implements the Streamlit interface and application workflow. |

## 8. Testing

The project includes individual test scripts to verify database setup, dataset integrity, certificate validation, completeness checking, revision comparison, and Gemini API integration.

Run the following commands from the project root directory after activating the virtual environment and installing the dependencies.

### 8.1 Database Verification

```bash
python scripts/verify_database.py
```

Verifies database tables, record counts, and foreign-key integrity.

### 8.2 Dataset Validation

```bash
python scripts/validate_dataset.py
```

Checks dataset record counts, unique identifiers, and relationships between related records.

### 8.3 Certificate Completeness Checking

```bash
python scripts/test_completeness.py
```

Tests whether missing expected test results are correctly identified.

### 8.4 Certificate Reconciliation

```bash
python scripts/test_reconciliation.py
```

Tests certificate validation and reconciliation using normal and discrepancy scenarios.

### 8.5 Revision Comparison

```bash
python scripts/test_revision_comparison.py
```

Tests the identification of changes between successive certificate revisions.

### 8.6 Gemini API Integration

```bash
python scripts/test_gemini.py
```

Tests the Gemini API connection and natural-language response generation. A valid Gemini API key must be configured in the `.env` file.

The application is also evaluated using sample-lot queries, invalid inputs, and multi-turn conversational interactions.

## 9. Dataset

The project uses a synthetic mineral-assay dataset containing sample lots, samples, sample splits, testing methods, expected tests, certificates, certificate revisions, submissions, and reported certificate results.

The synthetic dataset supports testing of normal scenarios as well as selected data inconsistencies.

## 10. Limitations

- The application uses synthetic data rather than live laboratory records.
- Validation focuses on consistency between expected testing records and reported certificate information.
- The application does not independently verify the scientific accuracy of laboratory measurements.
- Gemini-generated responses depend on the context provided by the application and may require user verification.

## 11. Future Enhancements

Potential extensions include:

- Automated certificate document ingestion using OCR.
- More comprehensive certificate comparison and audit history.
- Reviewer approval workflows.
- Integration with external laboratory information systems.

## 12. Team

**Group 59 – BITS Pilani WILP**

| Team Member | Area of Contribution |
|---|---|
| Mahalakshmi Prakhya (2025aa05818) | Streamlit application, revision history and technical report |
| Aman Pachwari (2025ab05059) | Certificate validation functionality |
| Akshatha S (2025ab05164) | Dataset and database management |
| Vikrant Yashavant Mahantare (2025ab05202) | Chat assistant and conversational interface |

**Project:** Mineral-Assay Certificate Validation and Sample-Lot Reconciliation Assistant
