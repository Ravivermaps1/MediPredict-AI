
import json
from pathlib import Path

report_ids = [
    "SYN-LIVER-0003",
    "SYN-LIVER-0005",
    "SYN-THYROID-0006",
    "SYN-THYROID-0007"
]

extracted_dir = Path("data/processed/extracted_text")

for report_id in report_ids:
    file_path = extracted_dir / f"{report_id}_extracted.json"

    print("\n" + "=" * 60)
    print("REPORT:", report_id)
    print("=" * 60)

    if not file_path.exists():
        print("File not found!")
        continue

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    print(data.get("full_text", "No extracted text found"))
