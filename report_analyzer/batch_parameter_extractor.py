
import json
from pathlib import Path
from collections import defaultdict

from report_analyzer.extract_text import (
    extract_document,
    save_extracted_result
)

from report_analyzer.parameter_extractor import (
    extract_parameters
)


BASE_DIR = Path(__file__).resolve().parent.parent

PDF_DIR = BASE_DIR / "data" / "synthetic_reports" / "pdf"

OUTPUT_DIR = (
    BASE_DIR / "data" / "processed" / "extracted_parameters"
)

SUMMARY_DIR = BASE_DIR / "data" / "processed" / "batch_reports"


def process_single_report(pdf_path):
    """Extract text and medical parameters from one PDF."""

    # Step 1: Extract text from PDF.
    extraction_data = extract_document(pdf_path)

    # Step 2: Save extracted text JSON.
    save_extracted_result(extraction_data)

    # Step 3: Extract medical parameters.
    parameters = extract_parameters(
        extraction_data.get("full_text", "")
    )

    extracted_count = sum(
        item.get("extraction_status") == "EXTRACTED"
        for item in parameters
    )

    review_count = sum(
        item.get("extraction_status") == "REVIEW_REQUIRED"
        for item in parameters
    )

    report_result = {
        "report_id": pdf_path.stem,
        "filename": pdf_path.name,
        "extraction_method": extraction_data["extraction_method"],
        "total_parameters_found": len(parameters),
        "extracted_count": extracted_count,
        "review_required_count": review_count,
        "parameters": parameters
    }

    # Step 4: Save structured parameter JSON.
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = (
        OUTPUT_DIR / f"{pdf_path.stem}_parameters.json"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            report_result,
            file,
            indent=4,
            ensure_ascii=False
        )

    return report_result


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_DIR.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDF reports found!")
        return

    category_stats = defaultdict(
        lambda: {
            "reports": 0,
            "parameters_found": 0,
            "extracted": 0,
            "review_required": 0,
            "errors": 0
        }
    )

    all_results = []
    failed_reports = []

    print("\n" + "=" * 60)
    print("MEDIPREDICT AI - BATCH PARAMETER EXTRACTION")
    print("=" * 60)

    for index, pdf_path in enumerate(pdf_files, start=1):

        category = (
            pdf_path.stem.split("-")[1]
            if len(pdf_path.stem.split("-")) > 1
            else "UNKNOWN"
        )

        print(
            f"\n[{index}/{len(pdf_files)}] Processing: "
            f"{pdf_path.name}"
        )

        try:
            result = process_single_report(pdf_path)

            stats = category_stats[category]

            stats["reports"] += 1
            stats["parameters_found"] += (
                result["total_parameters_found"]
            )
            stats["extracted"] += result["extracted_count"]
            stats["review_required"] += (
                result["review_required_count"]
            )

            all_results.append(result)

            print(
                "Parameters:",
                result["total_parameters_found"],
                "| Extracted:",
                result["extracted_count"],
                "| Review:",
                result["review_required_count"]
            )

        except Exception as error:
            category_stats[category]["errors"] += 1

            failed_reports.append({
                "filename": pdf_path.name,
                "error": str(error)
            })

            print("PROCESSING ERROR:", error)

    total_extracted = sum(
        item["extracted_count"]
        for item in all_results
    )

    total_review = sum(
        item["review_required_count"]
        for item in all_results
    )

    summary = {
        "total_reports": len(pdf_files),
        "processed_reports": len(all_results),
        "failed_reports": len(failed_reports),
        "total_parameters_extracted": total_extracted,
        "total_review_required": total_review,
        "category_statistics": dict(category_stats),
        "failed_report_details": failed_reports,
        "report_results": all_results
    }

    summary_path = (
        SUMMARY_DIR / "batch_extraction_summary.json"
    )

    with open(summary_path, "w", encoding="utf-8") as file:
        json.dump(
            summary,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n" + "=" * 60)
    print("BATCH EXTRACTION SUMMARY")
    print("=" * 60)

    print("Total PDF reports:", len(pdf_files))
    print("Successfully processed:", len(all_results))
    print("Failed reports:", len(failed_reports))
    print("Parameters extracted:", total_extracted)
    print("Manual review required:", total_review)

    print("\nCATEGORY-WISE RESULTS")

    for category, stats in sorted(category_stats.items()):
        print(
            category,
            "| Reports:", stats["reports"],
            "| Parameters:", stats["parameters_found"],
            "| Extracted:", stats["extracted"],
            "| Review:", stats["review_required"],
            "| Errors:", stats["errors"]
        )

    print("\nSummary saved:", summary_path)
    print("BATCH EXTRACTION COMPLETED!")


if __name__ == "__main__":
    main()
