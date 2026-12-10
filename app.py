
import streamlit as st
import pandas as pd
import re

from modules.gemini_client import generate_response
from modules.database import get_connection
from modules.certificate_reconciler import reconcile_certificate
from modules.sample_lot_queries import (
    get_sample_lot_details,
    get_sample_splits,
    get_lot_certificates
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Mineral-Assay Assistant",
    page_icon="🪨",
    layout="wide"
)

st.title("🪨 Mineral-Assay Assistant")

st.subheader(
    "Certificate Validation and Sample-Lot Reconciliation"
)

st.write(
    "A data-driven assistant designed to support mineral assay "
    "certificate validation, sample-lot reconciliation, "
    "test completeness checking and certificate revision tracking."
)

st.divider()


# --------------------------------------------------
# DATABASE DATA LOADING
# --------------------------------------------------

@st.cache_data
def load_table(table_name):
    connection = get_connection()

    try:
        return pd.read_sql_query(
            f"SELECT * FROM {table_name}",
            connection
        )
    finally:
        connection.close()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("Navigation")

menu = st.sidebar.radio(
    "Select an option",
    [
        "Home",
        "Sample Management",
        "Certificate Validation",
        "Revision History",
        "Chat Assistant"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Group 59 | BITS Pilani WILP"
)

st.sidebar.caption(
    "Conversational AI Assignment – Phase I"
)


# --------------------------------------------------
# HOME
# --------------------------------------------------

if menu == "Home":

    st.header("Welcome to Mineral-Assay Assistant!")

    st.write(
        """
        Mineral assay certificates contain analytical results
        used to determine the composition and quality of mineral
        samples. These results must be checked against the
        expected testing records before a certificate can be
        considered reconciled.
        """
    )

    st.info(
        "**Our objective:** Help users identify inconsistencies "
        "between expected sample-lot testing records and reported "
        "certificate results, while maintaining visibility into "
        "certificate revisions."
    )

    st.subheader("What problem are we addressing?")

    st.write(
        """
        Manually checking mineral assay certificates can be
        time-consuming. Errors such as incorrect sample references,
        testing methods, analytes, units, missing tests and
        duplicate results can affect the reliability of reported
        information.

        This application provides a structured way to identify
        these issues and determine whether a certificate requires
        further review.
        """
    )

    st.subheader("Key Capabilities")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**1. Sample Management**")
        st.write(
            "View sample lots, registered samples and their "
            "corresponding sample splits."
        )

        st.markdown("**2. Certificate Validation**")
        st.write(
            "Check reported certificate results against "
            "expected testing information."
        )

        st.markdown("**3. Completeness Checking**")
        st.write(
            "Identify expected tests that have not been "
            "reported in a certificate revision."
        )

    with col2:
        st.markdown("**4. Duplicate Detection**")
        st.write(
            "Identify multiple reported results associated "
            "with the same expected test."
        )

        st.markdown("**5. Revision Comparison**")
        st.write(
            "Identify changes between consecutive certificate "
            "revisions."
        )

        st.markdown("**6. Conversational Assistance**")
        st.write(
            "Provide a conversational interface for certificate-"
            "related queries. The assistant integration is under "
            "development."
        )

    st.subheader("How the Application Works")

    st.markdown(
        """
        1. **Sample Registration:** Sample lots, samples and
           sample splits are maintained in the database.
        2. **Expected Testing:** Expected tests define the
           required analytes, methods and units.
        3. **Certificate Submission:** Reported assay results
           are associated with certificate revisions.
        4. **Validation and Reconciliation:** The application
           compares reported results with expected records.
        5. **Review:** Issues are displayed so that users can
           investigate certificates requiring attention.
        """
    )

    st.subheader("Application Overview")

    try:
        lots = load_table("sample_lots")
        samples = load_table("samples")
        splits = load_table("sample_splits")
        certificates = load_table("certificates")
        revisions = load_table("certificate_revisions")

        c1, c2, c3, c4, c5 = st.columns(5)

        c1.metric("Sample Lots", len(lots))
        c2.metric("Samples", len(samples))
        c3.metric("Sample Splits", len(splits))
        c4.metric("Certificates", len(certificates))
        c5.metric("Revisions", len(revisions))

    except Exception as error:
        st.warning(
            f"Unable to load the application overview: {error}"
        )


# --------------------------------------------------
# SAMPLE MANAGEMENT
# --------------------------------------------------

elif menu == "Sample Management":

    st.header("Sample Management")

    st.write(
        """
        This section provides an overview of the sample data
        maintained in the application. Sample information is
        organized hierarchically, starting from a sample lot,
        followed by individual samples and their splits.
        """
    )

    st.info(
        "**Sample hierarchy:** A sample lot represents a batch "
        "of material. Individual samples are collected from the "
        "lot, and sample splits represent portions used for "
        "different testing activities."
    )

    try:
        lots = load_table("sample_lots")
        samples = load_table("samples")
        splits = load_table("sample_splits")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Sample Lots", len(lots))
        col2.metric("Total Samples", len(samples))
        col3.metric("Total Sample Splits", len(splits))

        st.divider()

        st.subheader("1. Registered Sample Lots")

        st.caption(
            "Sample lots represent the batches of mineral "
            "material associated with the sampling process."
        )

        st.dataframe(
            lots,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("2. Registered Samples")

        st.caption(
            "Each sample belongs to a sample lot and represents "
            "material collected for analysis."
        )

        st.dataframe(
            samples,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("3. Sample Splits")

        st.caption(
            "Sample splits represent portions of a sample that "
            "can be used for individual testing requirements."
        )

        st.dataframe(
            splits,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Why is sample management important?")

        st.markdown(
            """
            - Maintains traceability between sample lots and
              individual samples.
            - Helps associate reported results with the correct
              sample split.
            - Supports the identification of sample ID mismatches
              during certificate validation.
            - Provides the underlying sample information required
              for sample-lot reconciliation.
            """
        )

    except Exception as error:
        st.error(
            f"Unable to load sample information: {error}"
        )


# --------------------------------------------------
# CERTIFICATE VALIDATION
# --------------------------------------------------

elif menu == "Certificate Validation":

    st.header("Certificate Validation")

    st.write(
        """
        Validate a mineral assay certificate by comparing its
        reported results with the expected tests associated
        with that certificate.
        """
    )

    st.info(
        "**How to use:** Select a certificate, choose one of its "
        "revisions and click 'Validate Certificate' to generate "
        "the reconciliation report."
    )

    st.subheader("What does validation check?")

    with st.expander("View validation criteria"):

        st.markdown(
            """
            **1. Sample ID Mismatch**

            Checks whether the reported sample split matches
            the expected sample split.

            **2. Testing Method Mismatch**

            Checks whether the reported testing method matches
            the expected method.

            **3. Analyte Mismatch**

            Checks whether the reported analyte matches the
            expected analyte.

            **4. Unit Mismatch**

            Checks whether the reported measurement unit matches
            the expected unit.

            **5. Missing Expected Tests**

            Identifies expected tests for which no result has
            been reported.

            **6. Duplicate Reported Tests**

            Identifies expected tests that have been reported
            more than once.
            """
        )

    st.subheader("Select Certificate and Revision")

    certificates = load_table("certificates")
    revisions = load_table("certificate_revisions")

    if certificates.empty:

        st.warning("No certificates are available.")

    else:

        certificate_options = certificates[
            "certificate_id"
        ].tolist()

        selected_certificate = st.selectbox(
            "Select Certificate",
            certificate_options,
            help="Choose the certificate you want to validate."
        )

        certificate_revisions = revisions[
            revisions["certificate_id"] == selected_certificate
        ].sort_values("revision_number")

        if certificate_revisions.empty:

            st.warning(
                "No revisions found for this certificate."
            )

        else:

            revision_options = certificate_revisions[
                "revision_id"
            ].tolist()

            selected_revision = st.selectbox(
                "Select Certificate Revision",
                revision_options,
                help="Choose the revision whose results "
                     "should be validated."
            )

            if st.button(
                "Validate Certificate",
                type="primary"
            ):

                try:

                    with st.spinner(
                        "Validating certificate and reconciling results..."
                    ):

                        results = load_table("certificate_results")
                        expected_tests = load_table("expected_tests")

                        certificate_expected_tests = load_table(
                            "certificate_expected_tests"
                        )

                        report = reconcile_certificate(
                            selected_certificate,
                            selected_revision,
                            results,
                            expected_tests,
                            certificate_expected_tests,
                            revisions
                        )

                        selected_results = results[
                            results["revision_id"] == selected_revision
                        ]
                        duplicate_tests = (
                            selected_results
                            .groupby("expected_test_id")
                            .size()
                            .reset_index(name="duplicate_count")
                        )
                        report["duplicate_tests"] = duplicate_tests[
                            duplicate_tests["duplicate_count"] > 1
                        ]

                    st.session_state["validation_report"] = report

                except Exception as error:

                    st.error(
                        f"Certificate validation failed: {error}"
                    )

    # Display the latest report stored in the session.

    if "validation_report" in st.session_state:

        report = st.session_state["validation_report"]

        if (
            report["certificate_id"] == selected_certificate
            and report["revision_id"] == selected_revision
        ):

            st.divider()

            st.subheader("Reconciliation Report")

            status = report["reconciliation_status"]

            if status == "RECONCILED":

                st.success(
                    "Certificate Reconciled Successfully"
                )

            else:

                st.warning(
                    "Certificate Requires Review"
                )

            st.caption(
                "RECONCILED indicates that no validation, "
                "completeness or duplicate issues were detected. "
                "REQUIRES REVIEW indicates that one or more "
                "issues need attention."
            )

            missing = report["missing_tests"]
            duplicates = report["duplicate_tests"]
            issues = report["validation_issues"]

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Expected Tests",
                report["expected_test_count"]
            )

            col2.metric(
                "Reported Tests",
                report["reported_test_count"]
            )

            col3.metric(
                "Missing Tests",
                len(missing)
            )

            col4.metric(
                "Duplicate Tests",
                len(duplicates)
            )

            st.divider()

            st.subheader("Validation Issues")

            st.caption(
                "Discrepancies identified while comparing "
                "reported results against expected testing records."
            )

            if issues.empty:

                st.success("No validation issues found.")

            else:

                st.warning(
                    "Validation discrepancies were detected."
                )

                st.dataframe(
                    issues,
                    use_container_width=True,
                    hide_index=True
                )

            st.subheader("Missing Expected Tests")

            st.caption(
                "Expected tests that do not have a corresponding "
                "reported result in the selected revision."
            )

            if missing.empty:

                st.success(
                    "All expected tests have been reported."
                )

            else:

                st.warning("Some expected tests are missing.")

                st.dataframe(
                    missing,
                    use_container_width=True,
                    hide_index=True
                )

            st.subheader("Duplicate Reported Tests")

            st.caption(
                "Expected tests that have multiple reported "
                "results in the selected revision."
            )

            if duplicates.empty:

                st.success(
                    "No duplicate test results found."
                )

            else:

                st.warning(
                    "Duplicate test results detected."
                )

                st.dataframe(
                    duplicates,
                    use_container_width=True,
                    hide_index=True
                )

            st.subheader("Revision Changes")

            st.caption(
                "Changes identified when comparing consecutive "
                "revisions of the selected certificate."
            )

            changes = report["revision_changes"]

            if changes.empty:

                st.info(
                    "No changes detected between revisions."
                )

            else:

                st.dataframe(
                    changes,
                    use_container_width=True,
                    hide_index=True
                )


# --------------------------------------------------
# REVISION HISTORY
# --------------------------------------------------

elif menu == "Revision History":

    st.header("Certificate Revision History")

    st.write(
        """
        Mineral assay certificates may be updated when results
        are corrected or new information becomes available.
        Each update is maintained as a separate certificate
        revision.
        """
    )

    st.info(
        "**Purpose:** Revision tracking helps users identify "
        "what changed between certificate versions and supports "
        "traceability of reported assay results."
    )

    st.subheader("What information is compared?")

    st.markdown(
        """
        The revision comparison module checks:

        - Result values.
        - Reported sample IDs.
        - Testing method IDs.
        - Analytes.
        - Measurement units.
        - Results added or removed between revisions.
        """
    )

    revisions = load_table("certificate_revisions")

    if revisions.empty:

        st.warning("No certificate revisions are available.")

    else:

        st.subheader("Filter Revision History")

        certificate_options = [
            "All Certificates"
        ] + sorted(
            revisions["certificate_id"].dropna().unique().tolist()
        )

        selected_certificate = st.selectbox(
            "Select Certificate",
            certificate_options
        )

        if selected_certificate == "All Certificates":

            displayed_revisions = revisions.copy()

        else:

            displayed_revisions = revisions[
                revisions["certificate_id"] == selected_certificate
            ].copy()

        displayed_revisions = displayed_revisions.sort_values(
            ["certificate_id", "revision_number"]
        )

        st.metric(
            "Number of Revisions",
            len(displayed_revisions)
        )

        st.dataframe(
            displayed_revisions,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    st.subheader("Why is revision tracking important?")

    st.markdown(
        """
        - Maintains a history of certificate updates.
        - Helps identify changes in reported assay values.
        - Supports investigation of modified or removed results.
        - Improves traceability and transparency during review.
        """ 
    )


# --------------------------------------------------
# CHAT ASSISTANT
# --------------------------------------------------

elif menu == "Chat Assistant":

    st.header("Mineral-Assay Conversational Assistant")

    st.write(
        """
        The conversational assistant helps users interact with
        certificate and sample-lot information through natural-language
        questions.

        Powered by Google's Gemini LLM, the assistant combines
        conversational AI with the project's certificate validation
        and reconciliation backend.
        """
    )

    st.info(
        "Ask questions about certificate validation, discrepancies, "
        "missing tests, duplicate results, revision history and sample lots."
    )

    st.subheader("What will the assistant help with?")

    st.markdown(
        """
        - Answer questions about certificate validation.
        - Explain validation discrepancies.
        - Identify missing or duplicate test results.
        - Summarize certificate revision changes.
        - Help users understand sample-lot relationships.
        - Guide users when a request is incomplete or unclear.
        """
    )

    st.subheader("Example Questions")

    example_questions = [
        "Validate certificate CERT-002.",
        "Are there any missing tests in CERT-012?",
        "Does certificate CERT-006 have any sample ID mismatches?",
        "Are there duplicate test results in CERT-002?",
        "What changes were made between the revisions of CERT-036?",
        "Show me the details of sample lot LOT-001.",
        "Which certificates are associated with LOT-001?",
        "Explain why a certificate requires review."
    ]

    for question in example_questions:
        st.markdown(f"- {question}")

    st.subheader("Conversational Capabilities")

    st.markdown(
        """
        **Context retention:** Remember the certificate or sample lot
        being discussed across multiple user messages.

        **Backend integration:** Retrieve database details and invoke
        existing validation and reconciliation functions.

        **Clarification:** Ask users for missing certificate or lot IDs.

        **Error handling:** Respond appropriately to invalid IDs and
        incomplete requests.
        """
    )

    st.divider()
    st.subheader("Chat with Mineral-Assay Assistant")

    st.caption(
        "Enter your question below to interact with the assistant."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "active_certificate_id" not in st.session_state:
        st.session_state.active_certificate_id = None

    if "active_lot_id" not in st.session_state:
        st.session_state.active_lot_id = None

    # Display previous conversation.
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_prompt = st.chat_input(
        "Ask about a certificate or sample lot..."
    )

    if user_prompt:

        st.session_state.messages.append(
            {"role": "user", "content": user_prompt}
        )

        with st.chat_message("user"):
            st.markdown(user_prompt)

        answer = ""

        with st.chat_message("assistant"):
            with st.spinner("Analyzing your request..."):

                try:
                    # Identify IDs explicitly mentioned in this message.
                    certificate_match = re.search(
                        r"\bCERT-\d+\b",
                        user_prompt.upper()
                    )
                    lot_match = re.search(
                        r"\bLOT-\d+\b",
                        user_prompt.upper()
                    )

                    if certificate_match:
                        st.session_state.active_certificate_id = (
                            certificate_match.group(0)
                        )
                        st.session_state.active_lot_id = None

                    elif lot_match:
                        st.session_state.active_lot_id = lot_match.group(0)
                        st.session_state.active_certificate_id = None

                    certificate_id = st.session_state.active_certificate_id
                    lot_id = st.session_state.active_lot_id

                    context_parts = []

                    # Retrieve certificate context when a certificate
                    # is active in the current conversation.
                    if certificate_id:
                        certificates = load_table("certificates")
                        revisions = load_table("certificate_revisions")
                        results = load_table("certificate_results")
                        expected_tests = load_table("expected_tests")
                        certificate_expected_tests = load_table(
                            "certificate_expected_tests"
                        )

                        certificate_records = certificates[
                            certificates["certificate_id"] == certificate_id
                        ]

                        if certificate_records.empty:
                            context_parts.append(
                                f"Certificate {certificate_id} does not "
                                "exist in the project database."
                            )
                        else:
                            certificate_revisions = revisions[
                                revisions["certificate_id"] == certificate_id
                            ].sort_values("revision_number")

                            if certificate_revisions.empty:
                                context_parts.append(
                                    f"No revisions are available for "
                                    f"{certificate_id}."
                                )
                            else:
                                latest_revision = certificate_revisions.iloc[-1]
                                revision_id = latest_revision["revision_id"]

                                report = reconcile_certificate(
                                    certificate_id,
                                    revision_id,
                                    results,
                                    expected_tests,
                                    certificate_expected_tests,
                                    revisions
                                )

                                revision_results = results[
                                    results["revision_id"] == revision_id
                                ]

                                duplicate_tests = (
                                    revision_results
                                    .groupby("expected_test_id")
                                    .size()
                                    .reset_index(name="duplicate_count")
                                )
                                duplicate_tests = duplicate_tests[
                                    duplicate_tests["duplicate_count"] > 1
                                ]

                                validation_issues = (
                                    report["validation_issues"].to_string(index=False)
                                    if not report["validation_issues"].empty
                                    else "No validation issues found."
                                )
                                missing_tests = (
                                    report["missing_tests"].to_string(index=False)
                                    if not report["missing_tests"].empty
                                    else "No missing expected tests."
                                )
                                duplicate_information = (
                                    duplicate_tests.to_string(index=False)
                                    if not duplicate_tests.empty
                                    else "No duplicate reported tests."
                                )
                                revision_changes = (
                                    report["revision_changes"].to_string(index=False)
                                    if not report["revision_changes"].empty
                                    else "No revision changes detected."
                                )

                                context_parts.append(
                                    f"""
CERTIFICATE DATABASE INFORMATION
Certificate ID: {certificate_id}
Latest Revision: {revision_id}
Reconciliation Status: {report["reconciliation_status"]}
Expected Test Count: {report["expected_test_count"]}
Reported Test Count: {report["reported_test_count"]}

Missing Expected Tests:
{missing_tests}

Validation Issues:
{validation_issues}

Duplicate Reported Tests:
{duplicate_information}

Revision Changes:
{revision_changes}
"""
                                )

                    # Retrieve sample-lot context before constructing
                    # the Gemini prompt.
                    if lot_id:
                        lot_details = get_sample_lot_details(lot_id)

                        if not lot_details:
                            context_parts.append(
                                f"Sample lot {lot_id} does not exist "
                                "in the project database."
                            )
                        else:
                            lot_information = lot_details[0]

                            sample_ids = sorted({
                                row["sample_id"]
                                for row in lot_details
                                if row.get("sample_id")
                            })

                            splits = get_sample_splits(lot_id)
                            lot_certificates = get_lot_certificates(lot_id)

                            context_parts.append(
                                f"""
SAMPLE LOT DATABASE INFORMATION
Lot ID: {lot_information["lot_id"]}
Lot Name: {lot_information["lot_name"]}
Mineral Type: {lot_information["mineral_type"]}
Number of Samples: {len(sample_ids)}
Sample IDs: {", ".join(sample_ids) if sample_ids else "None"}
Number of Sample Splits: {len(splits)}
Sample Split Details: {splits}
Associated Certificates: {", ".join(lot_certificates) if lot_certificates else "None"}
"""
                            )

                    context = (
                        "\n\n".join(context_parts)
                        if context_parts
                        else "No certificate-specific or sample-lot-specific "
                             "database context is available."
                    )

                    conversation_history = "\n".join(
                        f'{message["role"]}: {message["content"]}'
                        for message in st.session_state.messages[-7:-1]
                    )

                    prompt = f"""
You are a conversational assistant for a Mineral-Assay Certificate
Validation and Sample-Lot Reconciliation system.

Answer clearly and professionally.

Rules:
1. Use the supplied database context for certificate- and lot-specific facts.
2. Never invent certificate IDs, lot IDs, sample IDs, split IDs, statuses,
   test results, discrepancies or certificate associations.
3. If an ID does not exist, clearly say so.
4. Explain validation discrepancies in simple language.
5. Distinguish missing tests, duplicate tests and validation issues.
6. Do not claim a certificate is reconciled if its status is REQUIRES REVIEW.
7. Use conversation history to understand follow-up questions.
8. If no relevant ID or context is available for a specific lookup,
   ask the user to provide the certificate or lot ID.
9. Treat the database context as the source of truth. If information is
   absent from it, say that it is unavailable.

DATABASE CONTEXT:
{context}

RECENT CONVERSATION:
{conversation_history}

CURRENT USER QUESTION:
{user_prompt}

Provide a relevant answer based on the database context.
"""

                    answer = generate_response(prompt)

                    if not answer:
                        answer = (
                            "I couldn't generate a response. "
                            "Please try asking your question again."
                        )

                except Exception as error:
                    answer = (
                        "Sorry, I encountered an error while processing "
                        "your request. Please try again. "
                        f"Details: {error}"
                    )

                st.markdown(answer)

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.active_certificate_id = None
        st.session_state.active_lot_id = None
        st.rerun()
