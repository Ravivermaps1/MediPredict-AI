
import json
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "interpretations"
    / "SYN-CBC-0001_interpretation.json"
)

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "ai_explanations"
    / "SYN-CBC-0001_ai_explanation.json"
)


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def test_ai_output_file_exists():
    assert OUTPUT_FILE.exists()


def test_ai_explanation_not_empty():
    result = load_json(OUTPUT_FILE)

    explanation = result.get("ai_explanation", "")

    assert isinstance(explanation, str)
    assert len(explanation.strip()) > 0


def test_report_values_are_preserved():
    source = load_json(INPUT_FILE)
    result = load_json(OUTPUT_FILE)

    explanation = result["ai_explanation"]

    for item in source.get("interpretations", []):

        if item.get("validation_status") != "PASSED":
            continue

        value = str(item.get("value"))

        assert value in explanation, (
            f"Report value missing: {value}"
        )

        low = str(item.get("reference_low"))
        high = str(item.get("reference_high"))

        assert low in explanation, (
            f"Reference low missing: {low}"
        )

        assert high in explanation, (
            f"Reference high missing: {high}"
        )


def test_english_output():
    result = load_json(OUTPUT_FILE)

    explanation = result["ai_explanation"]

    # Detect Devanagari characters.
    hindi_characters = re.search(
        r"[\u0900-\u097F]",
        explanation
    )

    assert hindi_characters is None, (
        "Hindi characters detected in AI explanation."
    )


def test_medical_disclaimer_present():
    result = load_json(OUTPUT_FILE)

    explanation = result.get("ai_explanation", "")

    assert "not a medical diagnosis" in explanation.lower()

    assert result.get("disclaimer"), (
        "Medical disclaimer missing from JSON."
    )
