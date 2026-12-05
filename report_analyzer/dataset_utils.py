
# report_analyzer/dataset_utils.py

import json
import pandas as pd

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"

MANIFEST_PATH = PROCESSED_DIR / "manifest.csv"


def load_manifest():
    """Load the dataset manifest."""

    if not MANIFEST_PATH.exists():
        raise FileNotFoundError(
            "Manifest file not found. Generate dataset first."
        )

    return pd.read_csv(MANIFEST_PATH)


def get_dataset_summary():
    """Generate category-wise dataset summary."""

    manifest = load_manifest()

    summary = {
        "total_reports": int(len(manifest)),
        "synthetic_reports": int(
            manifest["synthetic"].astype(str)
            .str.lower().eq("true").sum()
        ),
        "category_counts": {
            str(category): int(count)
            for category, count in
            manifest["category"].value_counts().items()
        }
    }

    return summary


def load_ground_truth(report_id):
    """Load ground truth JSON for a specific report."""

    manifest = load_manifest()

    matching_rows = manifest[
        manifest["report_id"] == report_id
    ]

    if matching_rows.empty:
        raise ValueError(
            f"Report ID not found: {report_id}"
        )

    json_path = BASE_DIR / matching_rows.iloc[0][
        "ground_truth_path"
    ]

    with open(json_path, "r", encoding="utf-8") as file:
        return json.load(file)


if __name__ == "__main__":

    print("\nMEDIPREDICT AI - DATASET UTILITIES")

    print("\n1. Dataset Summary")

    summary = get_dataset_summary()

    print(json.dumps(summary, indent=4))

    print("\n2. Sample Ground Truth")

    sample_report = load_ground_truth("SYN-CBC-0001")

    print(json.dumps(sample_report, indent=4))

    print("\nDataset utilities working successfully!")
