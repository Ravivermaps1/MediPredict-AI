
import pytest

from report_analyzer.medical_validator import validate_parameter


@pytest.fixture
def valid_parameter():
    return {
        "test_name": "Hemoglobin",
        "value": 15.5,
        "unit": "g/dL",
        "reference_low": 12.0,
        "reference_high": 17.0,
        "flag": "NORMAL",
        "extraction_status": "EXTRACTED"
    }


def test_valid_parameter(valid_parameter):
    result = validate_parameter(valid_parameter)

    assert result["status"] == "PASSED"


def test_incorrect_unit(valid_parameter):
    valid_parameter["unit"] = "mg/L"

    result = validate_parameter(valid_parameter)

    assert result["status"] == "FAILED"


def test_incorrect_flag(valid_parameter):
    valid_parameter["flag"] = "LOW"

    result = validate_parameter(valid_parameter)

    assert result["status"] == "FAILED"


def test_invalid_reference_range(valid_parameter):
    valid_parameter["reference_low"] = 20.0
    valid_parameter["reference_high"] = 10.0

    result = validate_parameter(valid_parameter)

    assert result["status"] == "FAILED"


def test_missing_value(valid_parameter):
    valid_parameter["value"] = None

    result = validate_parameter(valid_parameter)

    assert result["status"] == "FAILED"


def test_negative_value():
    parameter = {
        "test_name": "WBC",
        "value": -1.0,
        "unit": "10^3/uL",
        "reference_low": 0.0,
        "reference_high": 11.0,
        "flag": "LOW",
        "extraction_status": "EXTRACTED"
    }

    result = validate_parameter(parameter)

    assert result["status"] == "REVIEW_REQUIRED"


def test_missing_extraction():
    parameter = {
        "test_name": "Hemoglobin",
        "extraction_status": "REVIEW_REQUIRED"
    }

    result = validate_parameter(parameter)

    assert result["status"] == "REVIEW_REQUIRED"
