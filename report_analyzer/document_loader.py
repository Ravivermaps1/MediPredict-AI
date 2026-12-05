
# report_analyzer/document_loader.py

from pathlib import Path

import pymupdf
from PIL import Image, UnidentifiedImageError


# Supported file formats
ALLOWED_EXTENSIONS = {
    ".pdf",
    ".jpg",
    ".jpeg",
    ".png",
}

# Maximum allowed file size: 15 MB
MAX_FILE_SIZE = 15 * 1024 * 1024

# Maximum allowed image dimensions
MAX_IMAGE_PIXELS = 25_000_000


def validate_document(file_path):
    """
    Validate an uploaded medical report.

    Supports PDF, JPG, JPEG and PNG files.

    Returns document metadata if valid.
    Raises ValueError if invalid.
    """

    path = Path(file_path)

    # 1. Check file existence
    if not path.exists():
        raise ValueError("File does not exist.")

    if not path.is_file():
        raise ValueError("Provided path is not a file.")

    # 2. Check file extension
    extension = path.suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    # 3. Check file size
    file_size = path.stat().st_size

    if file_size == 0:
        raise ValueError("File is empty.")

    if file_size > MAX_FILE_SIZE:
        raise ValueError(
            "File exceeds the maximum size of 15 MB."
        )

    # 4. Read file signature
    with open(path, "rb") as file:
        signature = file.read(8)

    # 5. Validate PDF
    if extension == ".pdf":

        if not signature.startswith(b"%PDF-"):
            raise ValueError(
                "Invalid PDF file signature."
            )

        try:
            with pymupdf.open(str(path)) as document:

                if document.is_encrypted:
                    raise ValueError(
                        "Password-protected PDFs are not supported."
                    )

                page_count = len(document)

                if page_count == 0:
                    raise ValueError(
                        "PDF contains no pages."
                    )

                if page_count > 50:
                    raise ValueError(
                        "PDF contains too many pages. Maximum: 50."
                    )

        except ValueError:
            raise

        except Exception as error:
            raise ValueError(
                f"Unable to read PDF: {error}"
            ) from error

        return {
            "filename": path.name,
            "format": "PDF",
            "size_bytes": file_size,
            "page_count": page_count,
            "valid": True,
        }

    # 6. Validate image files
    try:
        with Image.open(path) as image:

            actual_format = image.format
            width, height = image.size

            expected_formats = {
                ".jpg": "JPEG",
                ".jpeg": "JPEG",
                ".png": "PNG",
            }

            expected_format = expected_formats[extension]

            if actual_format != expected_format:
                raise ValueError(
                    "File extension does not match image format."
                )

            if width <= 0 or height <= 0:
                raise ValueError(
                    "Invalid image dimensions."
                )

            if width * height > MAX_IMAGE_PIXELS:
                raise ValueError(
                    "Image dimensions exceed the allowed limit."
                )

            image.verify()

        return {
            "filename": path.name,
            "format": actual_format,
            "size_bytes": file_size,
            "width": width,
            "height": height,
            "valid": True,
        }

    except ValueError:
        raise

    except (UnidentifiedImageError, OSError) as error:
        raise ValueError(
            f"Invalid or unreadable image: {error}"
        ) from error


if __name__ == "__main__":

    # Test using an existing synthetic PDF
    project_root = Path(__file__).resolve().parent.parent

    sample_pdf = (
        project_root
        / "data"
        / "synthetic_reports"
        / "pdf"
        / "SYN-CBC-0001.pdf"
    )

    print("=" * 50)
    print("MEDIPREDICT AI - DOCUMENT LOADER TEST")
    print("=" * 50)

    try:
        result = validate_document(sample_pdf)

        print("\nDocument validation successful!")

        for key, value in result.items():
            print(f"{key}: {value}")

    except (ValueError, OSError) as error:
        print("\nDocument validation failed!")
        print("Reason:", error)
