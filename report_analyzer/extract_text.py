
# report_analyzer/extract_text.py

import json

from pathlib import Path

import pymupdf

from report_analyzer.document_loader import validate_document
from report_analyzer.pdf_extractor import extract_pdf_text
from report_analyzer.ocr_engine import (
    extract_text_from_image,
    extract_text_from_image_object,
)

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "data" / "processed" / "extracted_text"


def extract_scanned_pdf(pdf_path):
    """
    Convert PDF pages to images and extract text using OCR.
    """

    page_results = []

    with pymupdf.open(str(pdf_path)) as document:

        for page_number, page in enumerate(document, start=1):

            pixmap = page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2),
                alpha=False
            )

            image = pixmap.pil_image()

            ocr_result = extract_text_from_image_object(image)

            page_results.append({
                "page_number": page_number,
                "text": ocr_result["extracted_text"],
                "confidence": ocr_result["average_confidence"],
            })

    full_text = "\n\n".join(
        page["text"] for page in page_results
    )

    return {
        "filename": Path(pdf_path).name,
        "extraction_method": "scanned_pdf_ocr",
        "pages": page_results,
        "full_text": full_text,
    }


def extract_document(file_path):
    """
    Automatically choose direct PDF extraction or OCR.
    """

    file_path = Path(file_path)

    metadata = validate_document(file_path)

    if metadata["format"] == "PDF":

        direct_result = extract_pdf_text(file_path)

        if not direct_result["ocr_required"]:

            return {
                "filename": file_path.name,
                "extraction_method": "digital_pdf_text",
                "pages": direct_result["pages"],
                "full_text": direct_result["full_text"],
            }

        return extract_scanned_pdf(file_path)

    # Image input: OCR
    result = extract_text_from_image(file_path)

    return {
        "filename": file_path.name,
        "extraction_method": "image_ocr",
        "pages": [{
            "page_number": 1,
            "text": result["extracted_text"],
            "confidence": result["average_confidence"],
        }],
        "full_text": result["extracted_text"],
    }


def save_extracted_result(result):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = OUTPUT_DIR / (
        Path(result["filename"]).stem + "_extracted.json"
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            result,
            file,
            indent=4,
            ensure_ascii=False
        )

    return output_path


if __name__ == "__main__":

    sample_file = (
        BASE_DIR
        / "data"
        / "synthetic_reports"
        / "pdf"
        / "SYN-CBC-0001.pdf"
    )

    print("=" * 55)
    print("MEDIPREDICT AI - UNIFIED EXTRACTION PIPELINE")
    print("=" * 55)

    try:

        result = extract_document(sample_file)

        output_path = save_extracted_result(result)

        print("\nFilename:", result["filename"])

        print(
            "Extraction method:",
            result["extraction_method"]
        )

        print("\nExtracted text:")
        print(result["full_text"])

        print("\nJSON saved:", output_path)

        print("\nUnified extraction completed!")

    except Exception as error:

        print("\nExtraction failed!")
        print("Reason:", error)
