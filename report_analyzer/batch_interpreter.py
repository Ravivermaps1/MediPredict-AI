
import json
from pathlib import Path

from report_analyzer.interpretation_engine import interpret_report

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_DIR = (
    BASE_DIR / "data" / "processed" / "extracted_parameters"
)

OUTPUT_DIR = (
    BASE_DIR / "data" / "processed" / "interpretations"
)

SUMMARY_DIR = (
    BASE_DIR / "data" / "processed" / "batch_reports"
)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)

    input_files = sorted(
        INPUT_DIR.glob("*_parameters.json")
    )

    if not input_files:
        print("No extracted parameter files found!")
        return

    total_reports = 0
    total_interpreted = 0
    total_review = 0
    failed_reports = []

    print("\n" + "=" * 60)
    print("MEDIPREDICT AI - BATCH MEDICAL INTERPRETATION")
    print("=" * 60)

    for index, input_path in enumerate(input_files, start=1):

        try:
            with open(input_path, "r", encoding="utf-8") as file:
                report_data = json.load(file)

            result = interpret_report(report_data)

            output_path = (
                OUTPUT_DIR /
                f"{input_path.stem.replace('_parameters', '')}_interpretation.json"
            )

            with open(output_path, "w", encoding="utf-8") as file:
                json.dump(
                    result,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            total_reports += 1
            total_interpreted += result["interpreted_parameters"]
            total_review += result["review_required"]

            print(
                f"[{index}/{len(input_files)}] "
                f"{input_path.name} | "
                f"Interpreted: {result['interpreted_parameters']} | "
                f"Review: {result['review_required']}"
            )

        except Exception as error:
            failed_reports.append({
                "filename": input_path.name,
                "error": str(error)
            })

            print("FAILED:", input_path.name, error)

    summary = {
        "total_input_reports": len(input_files),
        "successfully_processed": total_reports,
        "failed_reports": len(failed_reports),
        "total_interpreted_parameters": total_interpreted,
        "total_review_required": total_review,
        "failed_report_details": failed_reports
    }

    summary_path = (
        SUMMARY_DIR / "batch_interpretation_summary.json"
    )

    with open(summary_path, "w", encoding="utf-8") as file:
        json.dump(
            summary,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 60)
    print("BATCH INTERPRETATION SUMMARY")
    print("=" * 60)

    print("Total reports:", len(input_files))
    print("Successfully processed:", total_reports)
    print("Failed reports:", len(failed_reports))
    print("Parameters interpreted:", total_interpreted)
    print("Manual review required:", total_review)

    print("\nSummary saved:", summary_path)
    print("BATCH INTERPRETATION COMPLETED!")


if __name__ == "__main__":
    main()
