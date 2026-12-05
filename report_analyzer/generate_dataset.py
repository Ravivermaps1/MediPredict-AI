
# report_analyzer/generate_dataset.py

import argparse
import csv
import json
import random

from datetime import date
from pathlib import Path

import pymupdf

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from report_analyzer.report_config import REPORT_CONFIG


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Output directories
DATA_DIR = BASE_DIR / "data"
PDF_DIR = DATA_DIR / "synthetic_reports" / "pdf"
IMAGE_DIR = DATA_DIR / "synthetic_reports" / "images"
GROUND_TRUTH_DIR = DATA_DIR / "synthetic_reports" / "ground_truth"
PROCESSED_DIR = DATA_DIR / "processed"


def create_directories():
    """Create all required dataset folders."""

    for folder in [
        PDF_DIR,
        IMAGE_DIR,
        GROUND_TRUTH_DIR,
        PROCESSED_DIR,
    ]:
        folder.mkdir(parents=True, exist_ok=True)


def generate_value(spec, rng):
    """
    Generate a synthetic laboratory value.

    Values may be inside or outside the illustrative
    software-testing reference interval.
    """

    low = spec["low"]
    high = spec["high"]

    span = high - low

    minimum = max(0, low - (span * 0.25))
    maximum = high + (span * 0.25)

    value = rng.uniform(minimum, maximum)

    return round(value, spec["decimals"])


def determine_flag(value, spec):
    """Determine LOW, HIGH or NORMAL test flag."""

    if value < spec["low"]:
        return "LOW"

    if value > spec["high"]:
        return "HIGH"

    return "NORMAL"


def generate_report_data(category, report_number, rng):
    """Generate one synthetic medical report."""

    category_config = REPORT_CONFIG[category]

    report_id = f"SYN-{category}-{report_number:04d}"

    tests = []

    for test_name, spec in category_config["tests"].items():

        value = generate_value(spec, rng)

        flag = determine_flag(value, spec)

        test_record = {
            "test_name": test_name,
            "value": value,
            "unit": spec["unit"],
            "reference_low": spec["low"],
            "reference_high": spec["high"],
            "flag": flag,
            "display_value": f"{value:.{spec['decimals']}f}",
        }

        tests.append(test_record)

    report_data = {
        "report_id": report_id,
        "subject_id": f"SUB-{category}-{report_number:04d}",
        "patient_name": "SYNTHETIC TEST SUBJECT",
        "age": rng.randint(18, 75),
        "gender": rng.choice(["Male", "Female"]),
        "report_type": category,
        "report_title": category_config["title"],
        "report_date": date.today().isoformat(),
        "synthetic": True,
        "tests": tests,
    }

    return report_data


def create_pdf(report_data, output_path):
    """Create a formatted synthetic medical report PDF."""

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=17,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=8,
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=9,
        textColor=colors.grey,
    )

    story = []

    # Report heading
    story.append(Paragraph("MEDIPREDICT AI", title_style))

    story.append(
        Paragraph(
            "SYNTHETIC MEDICAL LABORATORY REPORT",
            subtitle_style,
        )
    )

    story.append(Spacer(1, 8 * mm))

    story.append(
        Paragraph(
            report_data["report_title"],
            styles["Heading2"],
        )
    )

    story.append(Spacer(1, 4 * mm))

    # Patient information
    patient_data = [
        ["Report ID", report_data["report_id"]],
        ["Patient Name", report_data["patient_name"]],
        ["Subject ID", report_data["subject_id"]],
        ["Age", str(report_data["age"])],
        ["Gender", report_data["gender"]],
        ["Report Date", report_data["report_date"]],
    ]

    patient_table = Table(
        patient_data,
        colWidths=[45 * mm, 110 * mm],
    )

    patient_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (0, -1),
             colors.HexColor("#E8EEF5")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ])
    )

    story.append(patient_table)
    story.append(Spacer(1, 8 * mm))

    # Laboratory test results
    table_data = [
        [
            "Test Name",
            "Result",
            "Unit",
            "Reference Range",
            "Flag",
        ]
    ]

    for test in report_data["tests"]:

        reference_range = (
            f"{test['reference_low']} - "
            f"{test['reference_high']}"
        )

        table_data.append([
            test["test_name"],
            test["display_value"],
            test["unit"],
            reference_range,
            test["flag"],
        ])

    results_table = Table(
        table_data,
        colWidths=[
            36 * mm,
            24 * mm,
            25 * mm,
            38 * mm,
            22 * mm,
        ],
        repeatRows=1,
    )

    results_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (1, 1), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ])
    )

    story.append(results_table)
    story.append(Spacer(1, 10 * mm))

    # Synthetic data disclaimer
    disclaimer = (
        "<b>IMPORTANT:</b> This is a completely synthetic "
        "report generated for software development and testing. "
        "It does not represent a real patient or clinical result. "
        "Reference intervals are illustrative testing values only."
    )

    story.append(Paragraph(disclaimer, styles["Normal"]))

    # Build PDF
    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    document.build(story)


def create_png(pdf_path, image_path):
    """Convert the first PDF page into a PNG image."""

    pdf_document = pymupdf.open(str(pdf_path))

    try:
        page = pdf_document[0]

        # Render at 2x resolution
        pixmap = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))

        pixmap.save(str(image_path))

    finally:
        pdf_document.close()


def save_json(report_data, output_path):
    """Save ground-truth report data as JSON."""

    with open(output_path, "w", encoding="utf-8") as file:

        json.dump(
            report_data,
            file,
            indent=4,
            ensure_ascii=False,
        )


def generate_dataset(per_category=10, seed=42):
    """Generate the complete synthetic medical report dataset."""

    create_directories()

    rng = random.Random(seed)

    manifest_rows = []

    category_counts = {}

    print("\n" + "=" * 55)
    print("MEDIPREDICT AI - SYNTHETIC DATASET GENERATOR")
    print("=" * 55)

    for category in REPORT_CONFIG:

        print(f"\nGenerating {category} reports...")

        category_counts[category] = 0

        for report_number in range(1, per_category + 1):

            report_data = generate_report_data(
                category,
                report_number,
                rng,
            )

            report_id = report_data["report_id"]

            # Output file paths
            pdf_path = PDF_DIR / f"{report_id}.pdf"

            image_path = IMAGE_DIR / f"{report_id}.png"

            json_path = (
                GROUND_TRUTH_DIR / f"{report_id}.json"
            )

            # Generate all three formats
            create_pdf(report_data, pdf_path)

            create_png(pdf_path, image_path)

            save_json(report_data, json_path)

            # Save relative paths in manifest
            manifest_rows.append({
                "report_id": report_id,
                "category": category,
                "pdf_path": pdf_path.relative_to(
                    BASE_DIR
                ).as_posix(),
                "image_path": image_path.relative_to(
                    BASE_DIR
                ).as_posix(),
                "ground_truth_path": json_path.relative_to(
                    BASE_DIR
                ).as_posix(),
                "synthetic": True,
            })

            category_counts[category] += 1

            print(f"  Created: {report_id}")

    # Create manifest CSV
    manifest_path = PROCESSED_DIR / "manifest.csv"

    fieldnames = [
        "report_id",
        "category",
        "pdf_path",
        "image_path",
        "ground_truth_path",
        "synthetic",
    ]

    with open(
        manifest_path,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(manifest_rows)

    # Create dataset summary
    total_reports = len(manifest_rows)

    summary = {
        "project": "MediPredict AI",
        "dataset_type": "Synthetic Medical Reports",
        "total_reports": total_reports,
        "reports_per_category": per_category,
        "total_categories": len(REPORT_CONFIG),
        "category_counts": category_counts,
        "pdf_files": total_reports,
        "png_files": total_reports,
        "json_files": total_reports,
        "random_seed": seed,
        "synthetic_only": True,
        "reference_ranges": (
            "Illustrative software-testing intervals only"
        ),
    }

    summary_path = PROCESSED_DIR / "dataset_summary.json"

    with open(
        summary_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(summary, file, indent=4)

    # Final output
    print("\n" + "=" * 55)
    print("DATASET GENERATION COMPLETED")
    print("=" * 55)

    print(f"Total reports: {total_reports}")
    print(f"PDF files: {total_reports}")
    print(f"PNG files: {total_reports}")
    print(f"JSON files: {total_reports}")

    print("\nCategory-wise report count:")

    for category, count in category_counts.items():
        print(f"{category}: {count}")

    print("\nManifest:", manifest_path)
    print("Summary:", summary_path)

    print("\nAll reports are synthetic test data only.")


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Generate synthetic medical reports"
    )

    parser.add_argument(
        "--per-category",
        type=int,
        default=10,
        help="Number of reports per category",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducible data",
    )

    args = parser.parse_args()

    if args.per_category < 1:
        parser.error("--per-category must be at least 1")

    generate_dataset(
        per_category=args.per_category,
        seed=args.seed,
    )
