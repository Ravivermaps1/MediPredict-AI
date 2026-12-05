
from pathlib import Path

import cv2
import numpy as np


def preprocess_image(image_path):
    """
    Preprocess a medical report image for OCR.

    Processing steps:
    1. Load image
    2. Convert to grayscale
    3. Resize small images
    4. Apply light denoising
    5. Generate adaptive and Otsu threshold variants

    Multiple variants are returned so OCR can be tested
    against different preprocessing approaches.
    """

    image_path = Path(image_path)

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError(
            "Unable to read image. Invalid image file."
        )

    # Convert BGR to grayscale
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # Resize small images while preserving aspect ratio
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

    # Light denoising to preserve decimal points and thin characters
    denoised = cv2.fastNlMeansDenoising(
        gray,
        None,
        10,
        7,
        21
    )

    # Adaptive thresholding
    adaptive = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        10
    )

    # Otsu thresholding as an alternative OCR input
    _, otsu = cv2.threshold(
        denoised,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    return {
        "original": image,
        "grayscale": gray,
        "denoised": denoised,
        "adaptive": adaptive,
        "otsu": otsu,
    }


def save_processed_image(processed_image, output_path):
    """Save a processed image."""

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    success = cv2.imwrite(
        str(output_path),
        processed_image
    )

    if not success:
        raise ValueError(
            "Unable to save processed image."
        )

    return output_path


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parent.parent

    sample_image = (
        project_root
        / "data"
        / "synthetic_reports"
        / "images"
        / "SYN-CBC-0001.png"
    )

    output_dir = (
        project_root
        / "data"
        / "processed"
        / "image_preprocessing"
    )

    print("=" * 55)
    print("MEDIPREDICT AI - IMAGE PROCESSING")
    print("=" * 55)

    try:
        results = preprocess_image(sample_image)

        for name, image in results.items():
            print(
                f"{name}: "
                f"{image.shape[1]} x {image.shape[0]}"
            )

        for name in ["adaptive", "otsu"]:
            saved_path = save_processed_image(
                results[name],
                output_dir / f"SYN-CBC-0001_{name}.png"
            )

            print(f"\n{name} image saved:")
            print(saved_path)

        print("\nImage preprocessing completed!")

    except (ValueError, FileNotFoundError) as error:
        print("\nImage processing failed!")
        print("Reason:", error)
