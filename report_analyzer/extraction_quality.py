
import json
import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = BASE_DIR / "data" / "processed" / "extracted_text"
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "quality_reports"

# Common medical parameters used for extraction checks.
MEDICAL_PARAMETERS = [
    "Hemoglobin",
    "WBC",
    "RBC",
    "Platelets",
    "Hematocrit",
    "Fasting Glucose",
    "HbA1c",
    "Total Cholesterol",
    "HDL",
    "LDL",
    "Triglycerides",
    "TSH",
    "Creatinine",
    "Urea",
    "ALT",
    "AST",
]


def check_extraction_quality(extraction_data):
    text = extraction_data.get("full_text", "")
    method = extraction_data.get("extraction_method", "unknown")
    pages = extraction_data.get("pages", [])

    detected_parameters = []
    missing_parameters = []

    # Case-insensitive parameter detection.
    for parameter in MEDICAL_PARAMETERS:
        pattern = re.escape(parameter)

        if re.search(pattern, text, flags=re.IGNORECASE):
            detected_parameters.append(parameter)

    # Empty extraction check.
    if not text.strip():
        status = "FAILED"
        reason = "No text extracted."

    else:
        # OCR confidence is available for OCR-based extraction.
        confidence_values = [
            page.get("confidence")
            for page in pages
            if isinstance(page.get("confidence"), (int, float))
        ]

        average_confidence = (
            sum(confidence_values) / len(confidence_values)
            if confidence_values else None
        )

        # Low confidence means manual review is required.
        if average_confidence is not None and average_confidence < 60:
            status = "REVIEW_REQUIRED"
            reason = "OCR confidence is low."

        elif len(detected_parameters) == 0:
            status = "REVIEW_REQUIRED"
            reason = "No known medical parameters detected."

        else:
            status = "PASSED"
            reason = "Basic extraction checks passed."

    # Calculate confidence for reporting.
    confidence_values = [
        page.get("confidence")
        for page in pages
        if isinstance(page.get("confidence"), (int, float))
    ]

    average_confidence = (
        round(sum(confidence_values) / len(confidence_values), 2)
        if confidence_values else None
    )

    missing_parameters = [
        parameter
        for parameter in MEDICAL_PARAMETERS
        if parameter not in detected_parameters
    ]

    return {
        "filename": extraction_data.get("filename"),
        "extraction_method": method,
        "status": status,
        "reason": reason,
        "text_length": len(text),
        "page_count": len(pages),
        "average_ocr_confidence": average_confidence,
        "detected_parameters": detected_parameters,
        "missing_parameters": missing_parameters,
        "manual_review_required": status != "PASSED",
    }


def process_quality_check(json_path):
    with open(json_path, "r", encoding="utf-8") as file:
        extraction_data = json.load(file)

    return check_extraction_quality(extraction_data)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    json_files = list(INPUT_DIR.glob("*_extracted.json"))

    if not json_files:
        print("No extracted JSON files found.")
        return

    all_results = []

    for json_path in json_files:
        result = process_quality_check(json_path)
        all_results.append(result)

        print("\n" + "=" * 50)
        print("FILE:", result["filename"])
        print("METHOD:", result["extraction_method"])
        print("STATUS:", result["status"])
        print("REASON:", result["reason"])
        print("TEXT LENGTH:", result["text_length"])
        print("DETECTED PARAMETERS:", result["detected_parameters"])
        print("OCR CONFIDENCE:", result["average_ocr_confidence"])
        print("MANUAL REVIEW:", result["manual_review_required"])

    output_path = OUTPUT_DIR / "quality_report.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(all_results, file, indent=4, ensure_ascii=False)

    print("\n" + "=" * 50)
    print("QUALITY CHECK COMPLETED!")
    print("Files checked:", len(all_results))
    print("Quality report saved:", output_path)


if __name__ == "__main__":
    main()
