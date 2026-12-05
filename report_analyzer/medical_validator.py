
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = BASE_DIR / "data" / "processed" / "extracted_parameters"
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "validation_results"

# Illustrative unit expectations for synthetic dataset testing.
# These are software validation rules, not clinical standards.
EXPECTED_UNITS = {
    "Hemoglobin": ["g/dL"],
    "WBC": ["10^3/uL"],
    "RBC": ["10^6/uL"],
    "Platelets": ["10^3/uL"],
    "Hematocrit": ["%"],
}


def normalize_unit(unit):
    """Normalize common OCR variations without changing the stored source value."""

    if not isinstance(unit, str):
        return unit

    normalized = unit.strip()
    normalized = normalized.replace(" ", "")
    normalized = normalized.replace("°", "^")
    normalized = normalized.replace("³", "^3")
    normalized = normalized.replace("⁶", "^6")
    normalized = normalized.replace("μ", "u")
    normalized = normalized.replace("µ", "u")

    return normalized


def calculate_flag(value, reference_low, reference_high):
    """Calculate flag using the report's own reference interval."""

    if value < reference_low:
        return "LOW"
    elif value > reference_high:
        return "HIGH"

    return "NORMAL"


def validate_parameter(parameter):
    errors = []
    warnings = []

    test_name = parameter.get("test_name")
    extraction_status = parameter.get("extraction_status")

    if extraction_status != "EXTRACTED":
        return {
            "test_name": test_name,
            "status": "REVIEW_REQUIRED",
            "errors": ["Parameter extraction is incomplete."]
        }

    value = parameter.get("value")
    unit = parameter.get("unit")
    reference_low = parameter.get("reference_low")
    reference_high = parameter.get("reference_high")
    reported_flag = parameter.get("flag")

    # Numeric validation
    numeric_fields = {
        "value": value,
        "reference_low": reference_low,
        "reference_high": reference_high,
    }

    for field_name, field_value in numeric_fields.items():
        if (
            isinstance(field_value, bool)
            or not isinstance(field_value, (int, float))
        ):
            errors.append(f"{field_name} must be numeric.")

    if errors:
        return {
            "test_name": test_name,
            "status": "FAILED",
            "errors": errors
        }

    # Reference range validation
    if reference_low > reference_high:
        errors.append("Reference low is greater than reference high.")

    # Unit validation using normalized comparison
    allowed_units = EXPECTED_UNITS.get(test_name)
    normalized_unit = normalize_unit(unit)

    if allowed_units:
        normalized_allowed_units = [
            normalize_unit(expected_unit)
            for expected_unit in allowed_units
        ]

        if normalized_unit not in normalized_allowed_units:
            errors.append(
                f"Unexpected unit: {unit}. Expected: {allowed_units}"
            )

    # Flag validation
    expected_flag = calculate_flag(
        value,
        reference_low,
        reference_high
    )

    if reported_flag not in ["LOW", "NORMAL", "HIGH"]:
        errors.append("Invalid reported flag.")

    elif reported_flag != expected_flag:
        errors.append(
            f"Flag mismatch: reported {reported_flag}, "
            f"calculated {expected_flag}."
        )

    # Zero or negative values should be reviewed.
    if value <= 0:
        warnings.append(
            "Zero or negative value requires manual review."
        )

    # Determine final status
    if errors:
        status = "FAILED"
    elif warnings:
        status = "REVIEW_REQUIRED"
    else:
        status = "PASSED"

    return {
        "test_name": test_name,
        "value": value,
        "unit": unit,
        "normalized_unit": normalized_unit,
        "reference_low": reference_low,
        "reference_high": reference_high,
        "reported_flag": reported_flag,
        "calculated_flag": expected_flag,
        "status": status,
        "errors": errors,
        "warnings": warnings,
    }


def validate_report(report_data):
    parameters = report_data.get("parameters", [])

    results = [
        validate_parameter(parameter)
        for parameter in parameters
    ]

    passed = sum(
        item["status"] == "PASSED"
        for item in results
    )

    failed = sum(
        item["status"] == "FAILED"
        for item in results
    )

    review_required = sum(
        item["status"] == "REVIEW_REQUIRED"
        for item in results
    )

    return {
        "filename": report_data.get("filename"),
        "total_parameters": len(results),
        "passed": passed,
        "failed": failed,
        "review_required": review_required,
        "all_passed": (
            len(results) > 0
            and passed == len(results)
        ),
        "results": results,
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report_id = "SYN-CBC-0001"

    input_path = INPUT_DIR / f"{report_id}_parameters.json"

    if not input_path.exists():
        print("Extracted parameter JSON not found!")
        return

    with open(input_path, "r", encoding="utf-8") as file:
        report_data = json.load(file)

    validation = validate_report(report_data)

    output_path = OUTPUT_DIR / f"{report_id}_validation.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            validation,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 55)
    print("MEDICAL DATA VALIDATION")
    print("=" * 55)

    print("Report:", validation["filename"])
    print("Total parameters:", validation["total_parameters"])
    print("Passed:", validation["passed"])
    print("Failed:", validation["failed"])
    print("Review required:", validation["review_required"])

    print("\nPARAMETER VALIDATION RESULTS")

    for result in validation["results"]:
        print(
            result["test_name"],
            "| Status:",
            result["status"]
        )

        if "calculated_flag" in result:
            print(
                "Reported flag:",
                result["reported_flag"],
                "| Calculated flag:",
                result["calculated_flag"]
            )

        for error in result.get("errors", []):
            print("ERROR:", error)

        for warning in result.get("warnings", []):
            print("WARNING:", warning)

    print("\nValidation JSON saved:", output_path)


if __name__ == "__main__":
    main()
