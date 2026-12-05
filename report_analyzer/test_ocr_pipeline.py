
from pathlib import Path
import json
import pymupdf
import pytest

pytestmark = pytest.mark.skip(
    reason="This is a manually executed OCR pipeline test."
)

from report_analyzer.extract_text import extract_document, save_extracted_result

BASE_DIR = Path(__file__).resolve().parent.parent

PDF_DIR = BASE_DIR / "data" / "synthetic_reports" / "pdf"
IMAGE_DIR = BASE_DIR / "data" / "synthetic_reports" / "images"
TEST_DIR = BASE_DIR / "data" / "processed" / "ocr_tests"


def create_scanned_pdf(source_pdf, output_pdf):
    """Create a scanned-style PDF by converting source pages into images."""

    TEST_DIR.mkdir(parents=True, exist_ok=True)

    source = pymupdf.open(str(source_pdf))
    scanned = pymupdf.open()

    for page in source:
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
        image_bytes = pix.tobytes("png")

        new_page = scanned.new_page(
            width=page.rect.width,
            height=page.rect.height
        )

        new_page.insert_image(
            new_page.rect,
            stream=image_bytes
        )

    scanned.save(str(output_pdf))
    source.close()
    scanned.close()


def test_document(file_path, expected_method):
    print("\n" + "=" * 55)
    print("TEST FILE:", file_path.name)

    result = extract_document(file_path)
    output_path = save_extracted_result(result)

    actual_method = result["extraction_method"]
    extracted_text = result["full_text"]

    print("Expected method:", expected_method)
    print("Actual method:", actual_method)
    print("Text length:", len(extracted_text))
    print("Extraction successful:", bool(extracted_text.strip()))
    print("Output:", output_path)

    passed = (
        actual_method == expected_method
        and bool(extracted_text.strip())
    )

    print("TEST RESULT:", "PASSED" if passed else "FAILED")

    return passed


def main():
    TEST_DIR.mkdir(parents=True, exist_ok=True)

    digital_pdf = PDF_DIR / "SYN-CBC-0001.pdf"
    image_file = IMAGE_DIR / "SYN-CBC-0001.png"
    scanned_pdf = TEST_DIR / "SYN-CBC-0001_scanned.pdf"

    print("Creating scanned PDF sample...")
    create_scanned_pdf(digital_pdf, scanned_pdf)
    print("Scanned PDF created:", scanned_pdf)

    results = []

    results.append(
        test_document(digital_pdf, "digital_pdf_text")
    )

    results.append(
        test_document(scanned_pdf, "scanned_pdf_ocr")
    )

    results.append(
        test_document(image_file, "image_ocr")
    )

    print("\n" + "=" * 55)
    print("OCR PIPELINE TEST SUMMARY")
    print("Total tests:", len(results))
    print("Passed:", sum(results))
    print("Failed:", len(results) - sum(results))

    summary_path = TEST_DIR / "test_summary.json"

    with open(summary_path, "w", encoding="utf-8") as file:
        json.dump(
            {
                "total_tests": len(results),
                "passed": sum(results),
                "failed": len(results) - sum(results),
                "all_passed": all(results),
            },
            file,
            indent=4
        )

    print("Summary saved:", summary_path)


if __name__ == "__main__":
    main()
