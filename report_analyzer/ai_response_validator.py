
import re


# Patterns that may indicate unsafe medical content.
UNSUPPORTED_CAUSE_PATTERNS = [
    r"\bpossible causes include\b",
    r"\bcauses can be\b",
    r"\bmay be caused by\b",
    r"\bcaused by\b",
    r"\bpossible reasons include\b",
    r"\bmay result from\b",
    r"\bdue to\b"
]

DIAGNOSIS_PATTERNS = [
    r"\byou are suffering from\b",
    r"\bthis confirms that you have\b",
    r"\bthis confirms you have\b",
    r"\byou have been diagnosed with\b",
    r"\bdiagnosed with\b",
    r"\bthis means you have\b",
    r"\byou have (?:a|an) [a-z]+ (?:disease|disorder|syndrome|infection)\b",
    r"\bthe patient has (?:a|an) [a-z]+ (?:disease|disorder|syndrome|infection)\b"
]
TREATMENT_PATTERNS = [
    r"\btake this medicine\b",
    r"\bstart taking\b",
    r"\bstop taking\b",
    r"\bincrease your dose\b",
    r"\bdecrease your dose\b",
    r"\byou should take\b",
    r"\bprescribed medication\b",
    r"\btreatment plan\b"
]


def find_matches(text, patterns):
    """Find potentially unsafe phrases."""

    matches = []

    for pattern in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            matches.append(pattern)

    return matches


def validate_ai_response(
    explanation,
    supporting_references=None
):
    """
    Check AI-generated explanation for potentially
    unsafe or unsupported medical statements.

    This is a basic screening layer, not a guarantee
    of medical accuracy or safety.
    """

    if not isinstance(explanation, str) or not explanation.strip():
        return {
            "status": "REVIEW_REQUIRED",
            "approved": False,
            "errors": ["AI explanation is empty or invalid."]
        }

    errors = []

    # Check for possible causes without supplied references.
    if not supporting_references:
        cause_matches = find_matches(
            explanation,
            UNSUPPORTED_CAUSE_PATTERNS
        )

        if cause_matches:
            errors.append(
                "Potential unsupported medical cause or association detected."
            )

    # Check for possible diagnosis claims.
    diagnosis_matches = find_matches(
        explanation,
        DIAGNOSIS_PATTERNS
    )

    if diagnosis_matches:
        errors.append(
            "Potential patient-specific diagnosis claim detected."
        )

    # Check for medicine or treatment recommendations.
    treatment_matches = find_matches(
        explanation,
        TREATMENT_PATTERNS
    )

    if treatment_matches:
        errors.append(
            "Potential medication or treatment recommendation detected."
        )

    # Check for an informational disclaimer.
    if "not a medical diagnosis" not in explanation.lower():
        errors.append(
            "Required medical disclaimer phrase was not found."
        )

    approved = len(errors) == 0

    return {
        "status": "PASSED" if approved else "REVIEW_REQUIRED",
        "approved": approved,
        "errors": errors
    }


if __name__ == "__main__":

    print("\nMEDIPREDICT AI - RESPONSE VALIDATOR")
    print("=" * 50)

    safe_example = """
    The WBC value is below the supplied reference interval.
    This result alone cannot establish a disease.
    Please discuss concerning results with a healthcare professional.

    This is not a medical diagnosis.
    """

    unsafe_example = """
    Your low WBC is caused by an infection.
    You should take this medicine.

    This is not a medical diagnosis.
    """

    safe_result = validate_ai_response(safe_example)
    unsafe_result = validate_ai_response(unsafe_example)

    print("\nSafe example:")
    print("Status:", safe_result["status"])
    print("Errors:", safe_result["errors"])

    print("\nUnsafe example:")
    print("Status:", unsafe_result["status"])
    print("Errors:", unsafe_result["errors"])

    print("\nVALIDATOR TEST COMPLETED!")
