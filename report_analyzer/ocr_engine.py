
from pathlib import Path

import cv2
import numpy as np
import pytesseract
from pytesseract import Output

from report_analyzer.image_processor import preprocess_image


TESSERACT_CONFIG = "--oem 3 --psm 6"


def run_ocr(image):
    """Run Tesseract OCR and calculate average word confidence."""

    extracted_text = pytesseract.image_to_string(
        image,
        lang="eng",
        config=TESSERACT_CONFIG
    )

    ocr_data = pytesseract.image_to_data(
        image,
        lang="eng",
        config=TESSERACT_CONFIG,
        output_type=Output.DICT
    )

    words = []
    confidences = []

    for index, word in enumerate(ocr_data["text"]):
        word = word.strip()

        try:
            confidence = float(ocr_data["conf"][index])
        except (ValueError, TypeError):
            continue

        if word and confidence >= 0:
            words.append({
                "text": word,
                "confidence": round(confidence, 2)
            })
            confidences.append(confidence)

    average_confidence = (
        sum(confidences) / len(confidences)
        if confidences else 0
    )

    return {
        "extracted_text": extracted_text.strip(),
        "average_confidence": round(average_confidence, 2),
        "word_count": len(words),
        "words": words,
    }


def extract_text_from_image_object(image):
    """Extract OCR text from an in-memory PIL image."""

    image_array = np.array(image.convert("RGB"))

    image_bgr = cv2.cvtColor(
        image_array,
        cv2.COLOR_RGB2BGR
    )

    gray = cv2.cvtColor(
        image_bgr,
        cv2.COLOR_BGR2GRAY
    )

    # Resize small images for OCR.
    height, width = gray.shape

    if width < 2000:
        scale = 2000 / width
        gray = cv2.resize(
            gray,
            None,
            fx=scale,
            fy=scale,
            interpolation=cv2.INTER_CUBIC
        )

    # Generate adaptive threshold variant.
    adaptive = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        10
    )

    # Generate Otsu threshold variant.
    _, otsu = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    adaptive_result = run_ocr(adaptive)
    otsu_result = run_ocr(otsu)

    # Keep the result with higher OCR confidence.
    selected = max(
        [adaptive_result, otsu_result],
        key=lambda result: result["average_confidence"]
    )

    return {
        "extracted_text": selected["extracted_text"],
        "average_confidence": selected["average_confidence"],
        "word_count": selected["word_count"],
        "selected_method": (
            "adaptive"
            if selected is adaptive_result
            else "otsu"
        ),
    }


def extract_text_from_image(image_path):
    """
    Extract text using both adaptive and Otsu preprocessing.
    Select the variant with the higher average OCR confidence.
    """

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    processed_results = preprocess_image(image_path)

    adaptive_result = run_ocr(
        processed_results["adaptive"]
    )

    otsu_result = run_ocr(
        processed_results["otsu"]
    )

    selected = max(
        [adaptive_result, otsu_result],
        key=lambda result: result["average_confidence"]
    )

    selected_method = (
        "adaptive"
        if selected is adaptive_result
        else "otsu"
    )

    return {
        "filename": image_path.name,
        "extraction_method": "tesseract_ocr",
        "selected_preprocessing": selected_method,
        "extracted_text": selected["extracted_text"],
        "average_confidence": selected["average_confidence"],
        "word_count": selected["word_count"],
        "words": selected["words"],
    }


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parent.parent

    sample_image = (
        project_root
        / "data"
        / "synthetic_reports"
        / "images"
        / "SYN-CBC-0001.png"
    )

    print("=" * 55)
    print("MEDIPREDICT AI - TESSERACT OCR ENGINE")
    print("=" * 55)

    try:
        result = extract_text_from_image(sample_image)

        print("\nFile:", result["filename"])
        print("Method:", result["extraction_method"])
        print(
            "Selected preprocessing:",
            result["selected_preprocessing"]
        )
        print(
            "Average confidence:",
            result["average_confidence"]
        )
        print("Word count:", result["word_count"])

        print("\nExtracted text:")
        print("-" * 55)
        print(result["extracted_text"])
        print("-" * 55)

        print("\nOCR processing completed!")

    except Exception as error:
        print("\nOCR processing failed!")
        print("Reason:", error)
