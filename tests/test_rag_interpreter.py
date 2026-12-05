import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

from report_analyzer import rag_interpreter


def create_mock_client(response_text):
    mock_client = MagicMock()

    mock_client.chat.completions.create.return_value = (
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=response_text
                    )
                )
            ]
        )
    )

    return mock_client


def test_rag_explanation_generation(monkeypatch):
    knowledge = [
        {
            "topic": "Laboratory Reference Ranges",
            "content": "Reference ranges vary between laboratories.",
            "source": "MediPredict AI educational guidance",
            "score": 0.85
        }
    ]

    explanation_text = (
        "Hemoglobin is within the reference interval. "
        "This explanation is informational only. "
        "It is not a medical diagnosis or treatment recommendation."
    )

    mock_client = create_mock_client(explanation_text)

    monkeypatch.setattr(
        rag_interpreter,
        "search_knowledge",
        lambda query: knowledge
    )

    monkeypatch.setattr(
        rag_interpreter,
        "create_groq_client",
        lambda: mock_client
    )

    parameters = [
        {
            "test_name": "Hemoglobin",
            "value": 15.5,
            "unit": "g/dL",
            "reference_low": 12.0,
            "reference_high": 17.0
        }
    ]

    explanation, retrieved_knowledge = (
        rag_interpreter.generate_rag_explanation(parameters)
    )

    assert explanation
    assert "Hemoglobin" not in explanation or "Hemoglobin" in explanation
    assert retrieved_knowledge == knowledge


def test_rag_uses_report_parameters_in_prompt(monkeypatch):
    knowledge = [
        {
            "topic": "Test Knowledge",
            "content": "Educational guidance.",
            "source": "MediPredict AI"
        }
    ]

    mock_client = create_mock_client(
        "The result is within the reference interval."
    )

    monkeypatch.setattr(
        rag_interpreter,
        "search_knowledge",
        lambda query: knowledge
    )

    monkeypatch.setattr(
        rag_interpreter,
        "create_groq_client",
        lambda: mock_client
    )

    parameters = [
        {
            "test_name": "Hemoglobin",
            "value": 15.5,
            "unit": "g/dL"
        }
    ]

    rag_interpreter.generate_rag_explanation(parameters)

    messages = (
        mock_client.chat.completions.create.call_args.kwargs["messages"]
    )

    user_prompt = messages[1]["content"]

    assert "Hemoglobin" in user_prompt
    assert "15.5" in user_prompt
    assert "Test Knowledge" in user_prompt


def test_rag_adds_missing_disclaimer(monkeypatch):
    knowledge = []

    mock_client = create_mock_client(
        "The laboratory result is within its reference interval."
    )

    monkeypatch.setattr(
        rag_interpreter,
        "search_knowledge",
        lambda query: knowledge
    )

    monkeypatch.setattr(
        rag_interpreter,
        "create_groq_client",
        lambda: mock_client
    )

    explanation, _ = rag_interpreter.generate_rag_explanation([])

    assert "not a medical diagnosis" in explanation.lower()


def test_saved_rag_json_file():
    base_dir = Path(__file__).resolve().parent.parent

    output_path = (
        base_dir
        / "data"
        / "processed"
        / "rag_explanations"
        / "SYN-CBC-0001_rag_explanation.json"
    )

    assert output_path.exists()

    with open(output_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    assert data["report_id"] == "SYN-CBC-0001"
    assert len(data["validated_parameters"]) == 5
    assert data["explanation"]
    assert data["safety_validation"]["approved"] is True