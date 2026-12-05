
# report_analyzer/pdf_extractor.py

from pathlib import Path

import pymupdf

from report_analyzer.document_loader import validate_document


def extract_pdf_text(pdf_path):
    """
    Extract digital text from a PDF.

    Returns extracted text page by page.
    """

    pdf_path = Path(pdf_path)

    # Validate PDF before extraction
    metadata = validate_document(pdf_path)

    if metadata["format"] != "PDF":
        raise ValueError("Input must be a PDF file.")

    extracted_pages = []

    with pymupdf.open(str(pdf_path)) as document:

        for page_number, page in enumerate(document, start=1):

            text = page.get_text("text")

            extracted_pages.append({
                "page_number": page_number,
                "text": text.strip(),
                "character_count": len(text.strip()),
            })

    full_text = "\n\n".join(
        page["text"] for page in extracted_pages
    )

    return {
        "filename": pdf_path.name,
        "total_pages": len(extracted_pages),
        "total_characters": len(full_text),
        "extraction_method": "digital_pdf_text",
        "pages": extracted_pages,
        "full_text": full_text,
        "ocr_required": len(full_text.strip()) < 30,
    }


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parent.parent

    sample_pdf = (
        project_root
        / "data"
        / "synthetic_reports"
        / "pdf"
        / "SYN-CBC-0001.pdf"
    )

    print("=" * 55)
    print("MEDIPREDICT AI - PDF TEXT EXTRACTION")
    print("=" * 55)

    try:

        result = extract_pdf_text(sample_pdf)

        print("\nFile:", result["filename"])
        print("Total pages:", result["total_pages"])
        print("Total characters:", result["total_characters"])

        print("\nExtraction method:")
        print(result["extraction_method"])

        print("\nExtracted text:")
        print("-" * 55)

        print(result["full_text"])

        print("-" * 55)

        print("\nOCR required:", result["ocr_required"])

        if result["ocr_required"]:
            print("This PDF may need OCR processing.")
        else:
            print("Digital PDF text extracted successfully.")

    except (ValueError, OSError) as error:

        print("\nPDF extraction failed!")
        print("Reason:", error)
