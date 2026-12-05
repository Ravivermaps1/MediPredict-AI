
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

GROUND_TRUTH_DIR = (
    BASE_DIR / "data" / "synthetic_reports" / "ground_truth"
)

EXTRACTED_DIR = (
    BASE_DIR / "data" / "processed" / "extracted_text"
)

OUTPUT_DIR = BASE_DIR / "data" / "processed" / "evaluation"


def normalize_text(text):
    """Normalize text for case-insensitive comparison."""
    return re.sub(r"\s+", "", str(text)).lower()


def normalize_unit(unit):
    """Normalize common OCR unit variations."""
    unit = normalize_text(unit)
    return (
        unit.replace("°", "^")
        .replace("³", "^3")
        .replace("⁶", "^6")
        .replace("μ", "u")
        .replace("µ", "u")
    )


def find_ground_truth(report_id):
    """Load the original synthetic ground-truth JSON."""
    json_path = GROUND_TRUTH_DIR / f"{report_id}.json"

    if not json_path.exists():
        raise FileNotFoundError(
            f"Ground truth not found: {json_path}"
        )

    with open(json_path, "r", encoding="utf-8") as file:
        return json.load(file)


def find_parameter_text(extracted_text, parameter):
    """Find the text segment associated with a parameter."""
    lines = extracted_text.splitlines()

    for index, line in enumerate(lines):
        if re.search(
            rf"\b{re.escape(parameter)}\b",
            line,
            re.IGNORECASE
        ):
            return " ".join(lines[index:index + 5])

    return ""



def compare_numeric(expected, text):
    """Compare numeric values by numeric equivalence."""
    if expected is None:
        return None

    try:
        expected_number = float(expected)
    except (TypeError, ValueError):
        return False

    numbers = re.findall(
        r"(?<![\d.])[-+]?\d+(?:\.\d+)?(?![\d.])",
        text
    )

    for number in numbers:
        try:
            extracted_number = float(number)

            if extracted_number == expected_number:
                return True

        except ValueError:
            continue

    return False



def compare_field(expected, text, field_type="text"):
    """Compare an expected field with extracted parameter text."""
    if expected is None:
        return None

    if field_type == "numeric":
        return compare_numeric(expected, text)

    if field_type == "unit":
        return normalize_unit(expected) in normalize_unit(text)

    return normalize_text(expected) in normalize_text(text)


def evaluate_report(extracted_data, ground_truth):
    """Evaluate extracted values against synthetic ground truth."""
    extracted_text = extracted_data.get("full_text", "")

    test_results = []

    fields = {
        "value": "numeric",
        "unit": "unit",
        "reference_low": "numeric",
        "reference_high": "numeric",
        "flag": "text"
    }

    for test in ground_truth.get("tests", []):
        parameter = test.get("test_name", "")
        parameter_text = find_parameter_text(
            extracted_text,
            parameter
        )

        field_results = {}

        for field, field_type in fields.items():
            expected = test.get(field)

            if expected is None:
                field_results[field] = {
                    "expected": None,
                    "matched": None,
                    "status": "NOT_AVAILABLE"
                }
                continue

            matched = compare_field(
                expected,
                parameter_text,
                field_type
            )

            field_results[field] = {
                "expected": expected,
                "matched": matched,
                "status": "MATCH" if matched else "MISMATCH"
            }

        checked_fields = [
            result for result in field_results.values()
            if result["matched"] is not None
        ]

        matched_fields = sum(
            result["matched"] is True
            for result in checked_fields
        )

        total_fields = len(checked_fields)

        test_results.append({
            "parameter": parameter,
            "parameter_found": bool(parameter_text),
            "field_results": field_results,
            "matched_fields": matched_fields,
            "total_fields_checked": total_fields,
            "status": (
                "MATCH"
                if total_fields > 0 and matched_fields == total_fields
                else "MISMATCH"
            )
        })

    total_fields = sum(
        item["total_fields_checked"]
        for item in test_results
    )

    matched_fields = sum(
        item["matched_fields"]
        for item in test_results
    )

    accuracy = (
        round(matched_fields / total_fields * 100, 2)
        if total_fields else 0
    )

    return {
        "report_id": ground_truth.get("report_id"),
        "filename": extracted_data.get("filename"),
        "total_parameters": len(test_results),
        "total_fields_checked": total_fields,
        "matched_fields": matched_fields,
        "mismatched_fields": total_fields - matched_fields,
        "field_match_rate_percent": accuracy,
        "results": test_results
    }




def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    extracted_files = sorted(
        EXTRACTED_DIR.glob("*_extracted.json")
    )

    if not extracted_files:
        print("No extracted JSON files found!")
        return

    batch_results = []
    total_fields = 0
    total_matched = 0
    failed_reports = []
    skipped_reports = []

    print("\n" + "=" * 55)
    print("BATCH EXTRACTION EVALUATION")
    print("=" * 55)

    for extracted_path in extracted_files:
        report_id = extracted_path.stem.replace(
            "_extracted", ""
        )

        try:
            ground_truth = find_ground_truth(report_id)

        except FileNotFoundError:
            skipped_reports.append(report_id)
            print(
                report_id,
                "| SKIPPED: Ground truth file unavailable"
            )
            continue

        try:
            with open(
                extracted_path, "r", encoding="utf-8"
            ) as file:
                extracted_data = json.load(file)

            evaluation = evaluate_report(
                extracted_data,
                ground_truth
            )

            batch_results.append(evaluation)

            total_fields += evaluation["total_fields_checked"]
            total_matched += evaluation["matched_fields"]

            print(
                report_id,
                "|",
                evaluation["matched_fields"],
                "/",
                evaluation["total_fields_checked"],
                "|",
                evaluation["field_match_rate_percent"],
                "%"
            )

        except Exception as error:
            failed_reports.append({
                "report_id": report_id,
                "error": str(error)
            })

            print(report_id, "| ERROR:", error)

    overall_accuracy = (
        round(total_matched / total_fields * 100, 2)
        if total_fields else 0
    )

    batch_summary = {
        "total_reports_found": len(extracted_files),
        "successfully_evaluated": len(batch_results),
        "skipped_reports": skipped_reports,
        "failed_reports": failed_reports,
        "total_fields_checked": total_fields,
        "matched_fields": total_matched,
        "mismatched_fields": total_fields - total_matched,
        "overall_field_match_rate_percent": overall_accuracy,
        "report_results": batch_results
    }

    output_path = OUTPUT_DIR / "batch_evaluation.json"

    with open(
        output_path, "w", encoding="utf-8"
    ) as file:
        json.dump(
            batch_summary,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 55)
    print("BATCH EVALUATION SUMMARY")
    print("=" * 55)

    print("Reports found:", len(extracted_files))
    print("Successfully evaluated:", len(batch_results))
    print("Skipped reports:", len(skipped_reports))
    print("Failed reports:", len(failed_reports))
    print("Fields checked:", total_fields)
    print("Fields matched:", total_matched)
    print("Fields mismatched:", total_fields - total_matched)
    print("Overall field match rate:", str(overall_accuracy) + "%")
    print("\nSaved:", output_path)


if __name__ == "__main__":
    main()
