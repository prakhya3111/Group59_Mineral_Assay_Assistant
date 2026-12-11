
from pathlib import Path
import pandas as pd

from modules.revision_comparator import compare_certificate_revisions


PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"


def main():
    revisions = pd.read_csv(DATA_DIR / "certificate_revisions.csv")
    results = pd.read_csv(DATA_DIR / "certificate_results.csv")

    certificate_id = "CERT-036"

    certificate_revisions = revisions[
        revisions["certificate_id"] == certificate_id
    ].copy()

    changes = compare_certificate_revisions(
        certificate_revisions,
        results
    )

    print("=" * 60)
    print("CERTIFICATE REVISION COMPARISON")
    print("=" * 60)
    print("Certificate:", certificate_id)
    print("Number of revisions:", len(certificate_revisions))

    if changes.empty:
        print("\nNo changes detected between revisions.")
        print("TEST RESULT: FAILED")
    else:
        print("\nChanges detected:")
        print(changes.to_string(index=False))

        caO_changes = changes[
            changes["changed_fields"].str.contains(
                "result_value", case=False, na=False
            )
        ]

        if caO_changes.empty:
            print("\nExpected result-value change was not detected.")
            print("TEST RESULT: FAILED")
        else:
            print("\nResult-value changes were detected.")
            print("TEST RESULT: PASSED")


if __name__ == "__main__":
    main()
