
import json
import math
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parent.parent

GROUND_TRUTH_DIR = (
    BASE_DIR / "data" / "synthetic_reports" / "ground_truth"
)

EXTRACTED_DIR = (
    BASE_DIR / "data" / "processed" / "extracted_parameters"
)

OUTPUT_DIR = (
    BASE_DIR / "data" / "processed" / "evaluation"
)


def values_match(actual, expected):
    """Compare numeric values with a small floating-point tolerance."""

    if actual is None or expected is None:
        return actual is expected

    if isinstance(actual, bool) or isinstance(expected, bool):
        return actual == expected

    try:
        return math.isclose(
            float(actual),
            float(expected),
            rel_tol=1e-9,
            abs_tol=1e-6
        )
    except (TypeError, ValueError):
        return False


def evaluate_parameter(extracted, original):
    """Compare one extracted parameter with its ground truth."""

    fields = [
        "value",
        "unit",
        "reference_low",
        "reference_high",
        "flag"
    ]

    differences = []

    for field in fields:
        actual = extracted.get(field)
        expected = original.get(field)

        if field in [
            "value",
            "reference_low",
            "reference_high"
        ]:
            matched = values_match(actual, expected)
        else:
            matched = actual == expected

        if not matched:
            differences.append({
                "field": field,
                "expected": expected,
                "actual": actual
            })

    return {
        "test_name": original.get("test_name"),
        "status": "MATCH" if not differences else "MISMATCH",
        "differences": differences
    }


def evaluate_report(report_id):
    """Compare all parameters in one report."""

    ground_truth_path = (
        GROUND_TRUTH_DIR / f"{report_id}.json"
    )

    extracted_path = (
        EXTRACTED_DIR / f"{report_id}_parameters.json"
    )

    if not ground_truth_path.exists():
        raise FileNotFoundError(
            f"Ground truth missing: {ground_truth_path}"
        )

    if not extracted_path.exists():
        raise FileNotFoundError(
            f"Extracted report missing: {extracted_path}"
        )

    with open(ground_truth_path, "r", encoding="utf-8") as file:
        original_data = json.load(file)

    with open(extracted_path, "r", encoding="utf-8") as file:
        extracted_data = json.load(file)

    original_tests = original_data.get("tests", [])
    extracted_tests = extracted_data.get("parameters", [])

    original_map = {
        item["test_name"]: item
        for item in original_tests
    }

    extracted_map = {
        item["test_name"]: item
        for item in extracted_tests
    }

    results = []

    # Compare original parameters with extracted parameters.
    for test_name, original in original_map.items():

        extracted = extracted_map.get(test_name)

        if extracted is None:
            results.append({
                "test_name": test_name,
                "status": "MISSING",
                "differences": [
                    {"field": "parameter", "expected": test_name,
                     "actual": None}
                ]
            })
            continue

        if extracted.get("extraction_status") != "EXTRACTED":
            results.append({
                "test_name": test_name,
                "status": "REVIEW_REQUIRED",
                "differences": []
            })
            continue

        results.append(
            evaluate_parameter(extracted, original)
        )

    # Detect unexpected extra parameters.
    for test_name in extracted_map:
        if test_name not in original_map:
            results.append({
                "test_name": test_name,
                "status": "UNEXPECTED",
                "differences": []
            })

    matched = sum(
        item["status"] == "MATCH"
        for item in results
    )

    mismatched = sum(
        item["status"] == "MISMATCH"
        for item in results
    )

    missing = sum(
        item["status"] in ["MISSING", "UNEXPECTED"]
        for item in results
    )

    review_required = sum(
        item["status"] == "REVIEW_REQUIRED"
        for item in results
    )

    total = len(original_tests)

    match_rate = (
        round(matched / total * 100, 2)
        if total else 0
    )

    return {
        "report_id": report_id,
        "category": original_data.get("report_type"),
        "total_ground_truth_parameters": total,
        "matched": matched,
        "mismatched": mismatched,
        "missing_or_unexpected": missing,
        "review_required": review_required,
        "match_rate_percent": match_rate,
        "all_matched": (
            total > 0 and matched == total
        ),
        "results": results
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    ground_truth_files = sorted(
        GROUND_TRUTH_DIR.glob("SYN-*.json")
    )

    if not ground_truth_files:
        print("No ground truth files found!")
        return

    category_stats = defaultdict(
        lambda: {
            "reports": 0,
            "parameters": 0,
            "matched": 0,
            "mismatched": 0,
            "missing": 0,
            "review_required": 0
        }
    )

    report_results = []
    failed_reports = []

    print("\n" + "=" * 60)
    print("MEDIPREDICT AI - BATCH ACCURACY EVALUATION")
    print("=" * 60)

    for index, ground_truth_path in enumerate(
        ground_truth_files, start=1
    ):
        report_id = ground_truth_path.stem

        print(
            f"\n[{index}/{len(ground_truth_files)}] "
            f"Evaluating: {report_id}"
        )

        try:
            result = evaluate_report(report_id)
            report_results.append(result)

            stats = category_stats[result["category"]]

            stats["reports"] += 1
            stats["parameters"] += (
                result["total_ground_truth_parameters"]
            )
            stats["matched"] += result["matched"]
            stats["mismatched"] += result["mismatched"]
            stats["missing"] += (
                result["missing_or_unexpected"]
            )
            stats["review_required"] += (
                result["review_required"]
            )

            print(
                "Matched:", result["matched"],
                "| Mismatched:", result["mismatched"],
                "| Missing:", result["missing_or_unexpected"],
                "| Match rate:", result["match_rate_percent"], "%"
            )

        except Exception as error:
            failed_reports.append({
                "report_id": report_id,
                "error": str(error)
            })
            print("EVALUATION ERROR:", error)

    total_parameters = sum(
        item["total_ground_truth_parameters"]
        for item in report_results
    )

    total_matched = sum(
        item["matched"] for item in report_results
    )

    total_mismatched = sum(
        item["mismatched"] for item in report_results
    )

    total_missing = sum(
        item["missing_or_unexpected"]
        for item in report_results
    )

    total_review = sum(
        item["review_required"]
        for item in report_results
    )

    overall_rate = (
        round(total_matched / total_parameters * 100, 2)
        if total_parameters else 0
    )

    summary = {
        "total_reports": len(ground_truth_files),
        "evaluated_reports": len(report_results),
        "failed_reports": failed_reports,
        "total_parameters": total_parameters,
        "matched": total_matched,
        "mismatched": total_mismatched,
        "missing_or_unexpected": total_missing,
        "review_required": total_review,
        "overall_match_rate_percent": overall_rate,
        "category_statistics": dict(category_stats),
        "report_results": report_results
    }

    output_path = (
        OUTPUT_DIR / "batch_accuracy_report.json"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            summary,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 60)
    print("BATCH ACCURACY SUMMARY")
    print("=" * 60)

    print("Total reports:", summary["total_reports"])
    print("Evaluated reports:", summary["evaluated_reports"])
    print("Failed evaluations:", len(failed_reports))
    print("Total parameters:", total_parameters)
    print("Matched:", total_matched)
    print("Mismatched:", total_mismatched)
    print("Missing/Unexpected:", total_missing)
    print("Review required:", total_review)
    print("Overall match rate:", str(overall_rate) + "%")

    print("\nCATEGORY-WISE ACCURACY")

    for category, stats in sorted(category_stats.items()):
        rate = (
            round(
                stats["matched"] / stats["parameters"] * 100,
                2
            )
            if stats["parameters"] else 0
        )

        print(
            category,
            "| Reports:", stats["reports"],
            "| Parameters:", stats["parameters"],
            "| Matched:", stats["matched"],
            "| Accuracy:", str(rate) + "%"
        )

    print("\nAccuracy report saved:", output_path)
    print("BATCH EVALUATION COMPLETED!")


if __name__ == "__main__":
    main()
