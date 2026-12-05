
import pytest

from report_analyzer.interpretation_engine import (
    generate_interpretation,
    interpret_report
)


def create_parameter(value, low=12.0, high=17.0):
    return {
        "test_name": "Hemoglobin",
        "value": value,
        "unit": "g/dL",
        "reference_low": low,
        "reference_high": high,
        "flag": (
            "LOW" if value < low
            else "HIGH" if value > high
            else "NORMAL"
        )
    }


def test_normal_value():
    parameter = create_parameter(15.0)

    result = generate_interpretation(
        parameter,
        {"status": "PASSED", "calculated_flag": "NORMAL"}
    )

    assert result["interpretation_status"] == "WITHIN_REFERENCE"


def test_low_value():
    parameter = create_parameter(10.0)

    result = generate_interpretation(
        parameter,
        {"status": "PASSED", "calculated_flag": "LOW"}
    )

    assert result["interpretation_status"] == "BELOW_REFERENCE"


def test_high_value():
    parameter = create_parameter(19.0)

    result = generate_interpretation(
        parameter,
        {"status": "PASSED", "calculated_flag": "HIGH"}
    )

    assert result["interpretation_status"] == "ABOVE_REFERENCE"


def test_invalid_extraction():
    parameter = create_parameter(15.0)

    result = generate_interpretation(
        parameter,
        {"status": "REVIEW_REQUIRED", "errors": ["Invalid value"]}
    )

    assert result["interpretation_status"] == "REVIEW_REQUIRED"


def test_invalid_reference_range():
    parameter = create_parameter(15.0, low=20.0, high=10.0)

    result = generate_interpretation(
        parameter,
        {"status": "REVIEW_REQUIRED", "errors": ["Invalid reference range"]}
    )

    assert result["interpretation_status"] == "REVIEW_REQUIRED"


def test_interpret_report_disclaimer():
    report_data = {
        "report_id": "TEST-001",
        "filename": "test_report.pdf",
        "parameters": [
            create_parameter(15.0)
        ]
    }

    result = interpret_report(report_data)

    assert "disclaimer" in result
    assert result["interpreted_parameters"] >= 0
