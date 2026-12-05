
from pathlib import Path
import pymupdf

BASE_DIR = Path(__file__).resolve().parent.parent

PDF_PATH = (
    BASE_DIR
    / "data"
    / "synthetic_reports"
    / "pdf"
    / "SYN-CBC-0001.pdf"
)


def debug_pdf():
    print("Opening PDF:", PDF_PATH)

    with pymupdf.open(str(PDF_PATH)) as document:

        print("\nTotal pages:", len(document))

        for page_number, page in enumerate(document, start=1):

            print("\n" + "=" * 60)
            print("PAGE:", page_number)
            print("=" * 60)

            # Method 1: Normal text extraction
            normal_text = page.get_text("text")

            print("\n--- NORMAL TEXT EXTRACTION ---")
            print(normal_text)

            # Method 2: Block-based extraction
            blocks = page.get_text("blocks")

            print("\n--- BLOCK EXTRACTION ---")

            for block in blocks:
                block_text = block[4].strip()

                if block_text:
                    print(block_text)

            # Method 3: Word-based extraction
            words = page.get_text("words")

            print("\n--- WORD EXTRACTION ---")
            print("Total words:", len(words))

            for word in words:
                print(word[4], end=" | ")

            print()


if __name__ == "__main__":
    debug_pdf()
