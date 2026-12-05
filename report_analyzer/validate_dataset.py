
# report_analyzer/validate_dataset.py

import csv
import json

from pathlib import Path

import pymupdf
from PIL import Image
from pydantic import BaseModel, ValidationError

from report_analyzer.report_config import REPORT_CONFIG


# Project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset paths
PROCESSED_DIR = BASE_DIR / "data" / "processed"
MANIFEST_PATH = PROCESSED_DIR / "manifest.csv"
VALIDATION_PATH = PROCESSED_DIR / "validation_report.json"


# -----------------------------------------
# 1. Pydantic data models
# -----------------------------------------

class TestRecord(BaseModel):
    test_name: str
    value: float
    unit: str
    reference_low: float
    reference_high: float
    flag: str
    display_value: str


class ReportRecord(BaseModel):
    report_id: str
    subject_id: str
    patient_name: str
    age: int
    gender: str
    report_type: str
    report_title: str
    report_date: str
    synthetic: bool
    tests: list[TestRecord]


# -----------------------------------------
# 2. Expected flag calculation
# -----------------------------------------

def expected_flag(value, spec):
    """Calculate the expected test flag."""

    if value < spec["low"]:
        return "LOW"

    if value > spec["high"]:
        return "HIGH"

    return "NORMAL"


# -----------------------------------------
# 3. Validate one report
# -----------------------------------------

def validate_report(row):
    """Validate PDF, PNG and JSON for one report."""

    errors = []

    report_id = row["report_id"]
    category = row["category"]

    # Resolve file paths from manifest
    pdf_path = BASE_DIR / row["pdf_path"]
    image_path = BASE_DIR / row["image_path"]
    json_path = BASE_DIR / row["ground_truth_path"]

    # Check category
    if category not in REPORT_CONFIG:
        return [
            f"Unknown report category: {category}"
        ]

    # Check all files exist
    for file_path in [pdf_path, image_path, json_path]:

        if not file_path.is_file():
            errors.append(
                f"Missing file: {file_path}"
            )

    if errors:
        return errors

    # -------------------------------------
    # Validate JSON and Pydantic structure
    # -------------------------------------

    try:
        with open(json_path, "r", encoding="utf-8") as file:
            raw_data = json.load(file)

        report = ReportRecord.model_validate(raw_data)

    except (json.JSONDecodeError, ValidationError, OSError) as error:
        return [
            f"Invalid JSON or report structure: {error}"
        ]

    # -------------------------------------
    # Validate report metadata
    # -------------------------------------

    if report.report_id != report_id:
        errors.append("Report ID mismatch")

    if report.report_type != category:
        errors.append("Report category mismatch")

    if report.synthetic is not True:
        errors.append("Report is not marked synthetic")

    # -------------------------------------
    # Validate test records
    # -------------------------------------

    category_tests = REPORT_CONFIG[category]["tests"]

    expected_test_names = set(category_tests.keys())

    actual_test_names = {
        test.test_name for test in report.tests
    }

    if actual_test_names != expected_test_names:
        errors.append(
            "Test names do not match report configuration"
        )

    for test in report.tests:

        if test.test_name not in category_tests:
            continue

        spec = category_tests[test.test_name]

        # Validate units
        if test.unit != spec["unit"]:
            errors.append(
                f"{test.test_name}: Unit mismatch"
            )

        # Validate reference ranges
        if test.reference_low != spec["low"]:
            errors.append(
                f"{test.test_name}: Lower reference mismatch"
            )

        if test.reference_high != spec["high"]:
            errors.append(
                f"{test.test_name}: Upper reference mismatch"
            )

        # Validate LOW, HIGH and NORMAL flag
        correct_flag = expected_flag(
            test.value,
            spec,
        )

        if test.flag != correct_flag:
            errors.append(
                f"{test.test_name}: Incorrect flag"
            )

        # Validate display formatting
        expected_display = (
            f"{test.value:.{spec['decimals']}f}"
        )

        if test.display_value != expected_display:
            errors.append(
                f"{test.test_name}: Display value mismatch"
            )

    # -------------------------------------
    # Validate PDF content
    # -------------------------------------

    try:
        with pymupdf.open(str(pdf_path)) as pdf:

            if len(pdf) == 0:
                errors.append("PDF has no pages")

            else:
                pdf_text = "\n".join(
                    page.get_text()
                    for page in pdf
                )

                if report_id not in pdf_text:
                    errors.append(
                        "Report ID missing from PDF"
                    )

                for test in report.tests:

                    if test.test_name not in pdf_text:
                        errors.append(
                            f"{test.test_name} missing from PDF"
                        )

                    if test.display_value not in pdf_text:
                        errors.append(
                            f"{test.test_name}: Value missing from PDF"
                        )

    except Exception as error:
        errors.append(f"PDF validation error: {error}")

    # -------------------------------------
    # Validate PNG image
    # -------------------------------------

    try:
        with Image.open(image_path) as image:

            image.verify()

        # Reopen after verify to inspect dimensions
        with Image.open(image_path) as image:

            if image.format != "PNG":
                errors.append("Image is not a PNG file")

            if image.width <= 0 or image.height <= 0:
                errors.append("Invalid image dimensions")

    except Exception as error:
        errors.append(f"PNG validation error: {error}")

    return errors


# -----------------------------------------
# 4. Validate complete dataset
# -----------------------------------------

def validate_dataset():

    print("\n" + "=" * 55)
    print("MEDIPREDICT AI - DATASET VALIDATION")
    print("=" * 55)

    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(
            f"Manifest not found: {MANIFEST_PATH}"
        )

    # Read manifest
    with open(
        MANIFEST_PATH,
        "r",
        newline="",
        encoding="utf-8",
    ) as file:

        reader = csv.DictReader(file)

        required_columns = {
            "report_id",
            "category",
            "pdf_path",
            "image_path",
            "ground_truth_path",
            "synthetic",
        }

        actual_columns = set(reader.fieldnames or [])

        if not required_columns.issubset(actual_columns):
            raise ValueError(
                "Manifest is missing required columns"
            )

        rows = list(reader)

    if not rows:
        raise ValueError("Manifest contains no reports")

    passed = 0
    failed = 0

    validation_results = []

    seen_ids = set()

    for row in rows:

        report_id = row["report_id"]

        errors = []

        # Check duplicate report IDs
        if report_id in seen_ids:
            errors.append("Duplicate report ID")

        seen_ids.add(report_id)

        # Check manifest synthetic flag
        if row["synthetic"].strip().lower() != "true":
            errors.append(
                "Manifest synthetic flag is not true"
            )

        # Validate individual report
        errors.extend(validate_report(row))

        if errors:
            failed += 1

            status = "FAILED"

            print(f"[FAILED] {report_id}")

            for error in errors:
                print(f"    - {error}")

        else:
            passed += 1

            status = "PASSED"

            print(f"[PASSED] {report_id}")

        validation_results.append({
            "report_id": report_id,
            "status": status,
            "errors": errors,
        })

    # -------------------------------------
    # Save validation report
    # -------------------------------------

    total = len(rows)

    accuracy = (passed / total) * 100

    result_summary = {
        "project": "MediPredict AI",
        "total_reports": total,
        "passed": passed,
        "failed": failed,
        "validation_percentage": round(accuracy, 2),
        "results": validation_results,
    }

    with open(
        VALIDATION_PATH,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            result_summary,
            file,
            indent=4,
        )

    # -------------------------------------
    # Final summary
    # -------------------------------------

    print("\n" + "=" * 55)
    print("VALIDATION SUMMARY")
    print("=" * 55)

    print(f"Total reports: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")

    print(
        f"Validation success: {accuracy:.2f}%"
    )

    print(f"\nValidation report saved: {VALIDATION_PATH}")

    if failed == 0:
        print("\nALL REPORTS VALIDATED SUCCESSFULLY!")

    else:
        print("\nSOME REPORTS FAILED VALIDATION.")

    return failed


# -----------------------------------------
# 5. Main execution
# -----------------------------------------

if __name__ == "__main__":

    failed_count = validate_dataset()

    if failed_count > 0:
        raise SystemExit(1)
