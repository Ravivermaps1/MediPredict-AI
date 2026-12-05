
import re
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

EXTRACTED_DIR = BASE_DIR / "data" / "processed" / "extracted_text"
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "extracted_parameters"

# Known test names supported by our synthetic dataset.
KNOWN_PARAMETERS = [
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
    "T3",
    "T4",
    "Creatinine",
    "Urea",
    "BUN",
    "ALT",
    "AST",
    "Bilirubin",
    "Albumin",
]


def extract_parameters(text):
    extracted_parameters = []

    sorted_parameters = sorted(
        KNOWN_PARAMETERS,
        key=len,
        reverse=True
    )

    for parameter in sorted_parameters:
        pattern = (
            rf"(?<![A-Za-z]){re.escape(parameter)}\s+"
            rf"([-+]?\d+(?:\.\d+)?)\s+"
            rf"(\S+)\s+"
            rf"([-+]?\d+(?:\.\d+)?)\s*-\s*"
            rf"([-+]?\d+(?:\.\d+)?)\s+"
            rf"(NORMAL|LOW|HIGH)\b"
        )

        match = re.search(
            pattern,
            text,
            flags=re.IGNORECASE
        )

        if match:
            extracted_parameters.append({
                "test_name": parameter,
                "value": float(match.group(1)),
                "unit": match.group(2),
                "reference_low": float(match.group(3)),
                "reference_high": float(match.group(4)),
                "flag": match.group(5).upper(),
                "extraction_status": "EXTRACTED"
            })

        else:
            # Match rows where OCR places each field on a separate line.
            multiline_pattern = (
                rf"(?<![A-Za-z]){re.escape(parameter)}\s+"
                rf"([-+]?\d+(?:\.\d+)?)\s+"
                rf"(\S+)\s+"
                rf"([-+]?\d+(?:\.\d+)?)\s*-\s*"
                rf"([-+]?\d+(?:\.\d+)?)\s+"
                rf"(NORMAL|LOW|HIGH)\b"
            )

            multiline_match = re.search(
                multiline_pattern,
                text,
                flags=re.IGNORECASE | re.MULTILINE
            )

            if multiline_match:
                extracted_parameters.append({
                    "test_name": parameter,
                    "value": float(multiline_match.group(1)),
                    "unit": multiline_match.group(2),
                    "reference_low": float(multiline_match.group(3)),
                    "reference_high": float(multiline_match.group(4)),
                    "flag": multiline_match.group(5).upper(),
                    "extraction_status": "EXTRACTED"
                })

            elif re.search(
                rf"(?<![A-Za-z]){re.escape(parameter)}\b",
                text,
                flags=re.IGNORECASE
            ):
                extracted_parameters.append({
                    "test_name": parameter,
                    "extraction_status": "REVIEW_REQUIRED"
                })

    parameter_order = {
        name: index
        for index, name in enumerate(KNOWN_PARAMETERS)
    }

    extracted_parameters.sort(
        key=lambda item: parameter_order[item["test_name"]]
    )

    return extracted_parameters


def process_extracted_file(json_path):
    with open(json_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    text = data.get("full_text", "")

    parameters = extract_parameters(text)

    return {
        "filename": data.get("filename"),
        "extraction_method": data.get("extraction_method"),
        "total_parameters_found": len(parameters),
        "parameters": parameters
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report_id = "SYN-CBC-0001"

    input_path = EXTRACTED_DIR / f"{report_id}_extracted.json"

    if not input_path.exists():
        print("Extracted JSON not found!")
        return

    result = process_extracted_file(input_path)

    output_path = OUTPUT_DIR / f"{report_id}_parameters.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            result,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 50)
    print("MEDICAL PARAMETER EXTRACTION")
    print("=" * 50)

    print("Report:", result["filename"])
    print("Parameters found:", result["total_parameters_found"])

    for parameter in result["parameters"]:
        print("\nTest:", parameter["test_name"])
        print("Status:", parameter["extraction_status"])

        if parameter["extraction_status"] == "EXTRACTED":
            print("Value:", parameter["value"])
            print("Unit:", parameter["unit"])
            print(
                "Reference range:",
                parameter["reference_low"],
                "-",
                parameter["reference_high"]
            )
            print("Flag:", parameter["flag"])

    print("\nStructured JSON saved:", output_path)


if __name__ == "__main__":
    main()
