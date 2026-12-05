
from report_analyzer.parameter_extractor import extract_parameters


def test_extract_hemoglobin():
    text = """
    Hemoglobin
    15.5
    g/dL
    12.0 - 17.0
    NORMAL
    """

    results = extract_parameters(text)

    assert len(results) == 1
    assert results[0]["test_name"] == "Hemoglobin"
    assert results[0]["value"] == 15.5
    assert results[0]["unit"] == "g/dL"
    assert results[0]["extraction_status"] == "EXTRACTED"


def test_extract_wbc():
    text = """
    WBC
    2.5
    10^3/uL
    4.0 - 11.0
    LOW
    """

    results = extract_parameters(text)

    assert len(results) == 1
    assert results[0]["test_name"] == "WBC"
    assert results[0]["value"] == 2.5
    assert results[0]["flag"] == "LOW"


def test_extract_multiple_parameters():
    text = """
    Hemoglobin
    15.5
    g/dL
    12.0 - 17.0
    NORMAL

    WBC
    2.5
    10^3/uL
    4.0 - 11.0
    LOW
    """

    results = extract_parameters(text)

    assert len(results) == 2


def test_empty_text():
    results = extract_parameters("")

    assert results == []
