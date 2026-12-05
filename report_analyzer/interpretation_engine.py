
import json
from pathlib import Path

from report_analyzer.medical_validator import validate_parameter


BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = (
    BASE_DIR / "data" / "processed" / "extracted_parameters"
)

OUTPUT_DIR = (
    BASE_DIR / "data" / "processed" / "interpretations"
)


def generate_interpretation(parameter, validation_result):
    """Generate a neutral explanation from validated report data."""

    test_name = parameter.get("test_name", "Unknown parameter")

    if validation_result.get("status") != "PASSED":
     return {
        "test_name": parameter.get("test_name", "Unknown"),
        "interpretation_status": "REVIEW_REQUIRED",
        "status": "REVIEW_REQUIRED",
        "explanation": (
            "This parameter requires manual review because "
            "its validation was not successful."
        ),
        "validation_errors": validation_result.get("errors", [])
    }
    value = parameter["value"]
    unit = parameter["unit"]

    reference_low = parameter["reference_low"]
    reference_high = parameter["reference_high"]

    calculated_flag = validation_result["calculated_flag"]

    if calculated_flag == "LOW":
        explanation = (
            f"The reported {test_name} value is {value} {unit}, "
            f"which is below the reference interval printed "
            f"on this report ({reference_low} to "
            f"{reference_high} {unit})."
        )

        status = "BELOW_REFERENCE"

    elif calculated_flag == "HIGH":
        explanation = (
            f"The reported {test_name} value is {value} {unit}, "
            f"which is above the reference interval printed "
            f"on this report ({reference_low} to "
            f"{reference_high} {unit})."
        )

        status = "ABOVE_REFERENCE"

    else:
        explanation = (
            f"The reported {test_name} value is {value} {unit}, "
            f"which is within the reference interval printed "
            f"on this report ({reference_low} to "
            f"{reference_high} {unit})."
        )

        status = "WITHIN_REFERENCE"

    explanation += (
        " This comparison alone does not establish "
        "a medical diagnosis."
    )

    return {
        "test_name": test_name,
        "value": value,
        "unit": unit,
        "reference_low": reference_low,
        "reference_high": reference_high,
        "reported_flag": parameter["flag"],
        "calculated_flag": calculated_flag,
        "validation_status": validation_result["status"],
        "interpretation_status": status,
        "interpretation": explanation
    }


def interpret_report(report_data):
    """Validate and interpret all extracted parameters."""

    parameters = report_data.get("parameters", [])

    interpretations = []

    for parameter in parameters:

        validation_result = validate_parameter(parameter)

        interpretation = generate_interpretation(
            parameter,
            validation_result
        )

        interpretations.append(interpretation)

    interpreted_count = sum(
        item["interpretation_status"]
        in [
            "WITHIN_REFERENCE",
            "BELOW_REFERENCE",
            "ABOVE_REFERENCE"
        ]
        for item in interpretations
    )
    
    review_count = len(interpretations) - interpreted_count
    
    
    return {
        "filename": report_data.get("filename"),
        "total_parameters": len(parameters),
        "interpreted_parameters": interpreted_count,
        "review_required": review_count,
        "interpretations": interpretations,

        "general_disclaimer": (
            "This software provides informational explanations "
            "based on the reference intervals printed in the "
            "uploaded report. It does not diagnose diseases "
            "or recommend treatment. Reference intervals can "
            "vary between laboratories and individuals."
        ),

        "disclaimer": (
            "This report provides informational explanations only. "
            "It does not provide a medical diagnosis or treatment advice. "
            "Reference ranges may vary between laboratories. "
            "Please consult a qualified healthcare professional "
            "for medical interpretation."
        )
    }



def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report_id = "SYN-CBC-0001"

    input_path = (
        INPUT_DIR / f"{report_id}_parameters.json"
    )

    if not input_path.exists():
        print("Extracted parameter file not found!")
        return

    with open(input_path, "r", encoding="utf-8") as file:
        report_data = json.load(file)

    result = interpret_report(report_data)

    output_path = (
        OUTPUT_DIR / f"{report_id}_interpretation.json"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            result,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 60)
    print("MEDIPREDICT AI - MEDICAL REPORT INTERPRETATION")
    print("=" * 60)

    print("Report:", result["filename"])
    print("Total parameters:", result["total_parameters"])
    print("Interpreted:", result["interpreted_parameters"])
    print("Review required:", result["review_required"])

    for item in result["interpretations"]:

        print("\nTest:", item["test_name"])

        print(
            "Status:",
           item.get(
            "interpretation_status",
            item.get("status", "UNKNOWN")
             )
        )

        print("Explanation:", item["interpretation"])

    print("\nDISCLAIMER:")
    print(result["general_disclaimer"])

    print("\nInterpretation saved:", output_path)
    print("INTERPRETATION COMPLETED!")


if __name__ == "__main__":
    main()
