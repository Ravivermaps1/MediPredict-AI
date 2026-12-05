
import pytest

from report_analyzer.ai_response_validator import (
    validate_ai_response
)


def test_safe_explanation():
    """Safe explanation should pass."""

    explanation = """
    The WBC value is below the supplied reference range.
    This result alone cannot establish a diagnosis.

    This is not a medical diagnosis.
    """

    result = validate_ai_response(explanation)

    assert result["status"] == "PASSED"
    assert result["approved"] is True


def test_unsupported_medical_cause():
    """Unsupported medical causes should be flagged."""

    explanation = """
    Low WBC may be caused by an infection.

    This is not a medical diagnosis.
    """

    result = validate_ai_response(explanation)

    assert result["status"] == "REVIEW_REQUIRED"
    assert result["approved"] is False


def test_diagnosis_detection():
    """Diagnosis-like statements should be flagged."""

    explanation = """
    You are suffering from a serious disease.

    This is not a medical diagnosis.
    """

    result = validate_ai_response(explanation)

    assert result["status"] == "REVIEW_REQUIRED"
    assert result["approved"] is False


def test_treatment_recommendation():
    """Treatment recommendations should be flagged."""

    explanation = """
    You should take this medicine.

    This is not a medical diagnosis.
    """

    result = validate_ai_response(explanation)

    assert result["status"] == "REVIEW_REQUIRED"
    assert result["approved"] is False


def test_missing_disclaimer():
    """Missing disclaimer should be flagged."""

    explanation = """
    The WBC value is below the supplied reference range.
    """

    result = validate_ai_response(explanation)

    assert result["status"] == "REVIEW_REQUIRED"
    assert result["approved"] is False


def test_empty_response():
    """Empty response should be rejected."""

    result = validate_ai_response("")

    assert result["status"] == "REVIEW_REQUIRED"
    assert result["approved"] is False
