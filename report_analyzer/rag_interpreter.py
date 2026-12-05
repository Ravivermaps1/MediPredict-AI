
import json
from pathlib import Path

from report_analyzer.groq_client import create_groq_client
from report_analyzer.qdrant_search import search_knowledge
from report_analyzer.ai_response_validator import validate_ai_response
from report_analyzer.ai_interpreter import prepare_validated_parameters

MODEL_NAME = "openai/gpt-oss-120b"


def generate_rag_explanation(parameters):
    query = (
        "How should laboratory results outside "
        "their reference intervals be explained?"
    )

    knowledge = search_knowledge(query)

    print("Retrieved knowledge:", len(knowledge))

    knowledge_context = json.dumps(
        knowledge,
        indent=4,
        ensure_ascii=False
    )

    parameter_context = json.dumps(
        parameters,
        indent=4,
        ensure_ascii=False
    )

    client = create_groq_client()

    system_prompt = """
You are MediPredict AI.

Explain validated synthetic laboratory report data
in simple professional English only.

STRICT RULES:

1. Use only supplied report values and reference ranges.
2. Do not change any laboratory values.
3. Do not diagnose any disease.
4. Do not recommend medicines or treatments.
5. Do not invent possible causes.
6. Use retrieved educational information only as
   general guidance, not as clinical evidence.
7. Do not claim that retrieved project guidance
   is a verified medical reference.
8. Explain abnormal results without creating alarm.
9. Mention that reference ranges vary between laboratories.
10. Include an informational medical disclaimer.
11. Do not introduce medical conditions or labels
    not present in the supplied information.

Return the explanation in English only.
"""

    user_prompt = f"""
Explain the following validated report data:

REPORT PARAMETERS:
{parameter_context}

RETRIEVED EDUCATIONAL INFORMATION:
{knowledge_context}

Generate a clear explanation in English.
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.2,
        max_tokens=1200
    )

    explanation = response.choices[0].message.content

    if not explanation:
        raise ValueError("AI returned an empty response.")

    explanation = explanation.strip()

    required_disclaimer = (
        "This explanation is informational only. "
        "It is not a medical diagnosis or treatment recommendation."
    )

    if "not a medical diagnosis" not in explanation.lower():
        explanation += "\n\n" + required_disclaimer

    return explanation, knowledge


if __name__ == "__main__":

    BASE_DIR = Path(__file__).resolve().parent.parent

    input_path = (
        BASE_DIR
        / "data"
        / "processed"
        / "interpretations"
        / "SYN-CBC-0001_interpretation.json"
    )

    if not input_path.exists():
        print("Interpretation file not found!")

    else:
        with open(input_path, "r", encoding="utf-8") as file:
            report_data = json.load(file)

        parameters = prepare_validated_parameters(report_data)

        print("Validated parameters:", len(parameters))

        if not parameters:
            print("No validated parameters available.")

        else:
            print("\nGenerating RAG explanation...")

            explanation, knowledge = generate_rag_explanation(parameters)

            print("\nValidating RAG explanation...")

            validation_result = validate_ai_response(
                explanation,
                supporting_references=None
            )

            print(
                "Validation status:",
                validation_result["status"]
            )

            if not validation_result["approved"]:

                print("\nManual review required.")

                for error in validation_result["errors"]:
                    print("-", error)

                print("\nRAG explanation was not approved.")

            else:
                print("\nRAG explanation passed safety screening.")

                print("\nRAG MEDICAL REPORT EXPLANATION")
                print("=" * 50)
                print(explanation)

                # Save approved explanation
                output_dir = (
                    BASE_DIR
                    / "data"
                    / "processed"
                    / "rag_explanations"
                )

                output_dir.mkdir(
                    parents=True,
                    exist_ok=True
                )

                output_path = (
                    output_dir
                    / "SYN-CBC-0001_rag_explanation.json"
                )

                output_data = {
                    "report_id": "SYN-CBC-0001",
                    "model": MODEL_NAME,
                    "validated_parameters": parameters,
                    "retrieved_knowledge": knowledge,
                    "explanation": explanation,
                    "safety_validation": validation_result,
                    "disclaimer": (
                        "This explanation is informational only. "
                        "It is not a medical diagnosis or treatment recommendation."
                    )
                }

                with open(
                    output_path,
                    "w",
                    encoding="utf-8"
                ) as file:
                    json.dump(
                        output_data,
                        file,
                        indent=4,
                        ensure_ascii=False
                    )

                print("\nRAG explanation saved successfully!")
                print("File:", output_path)

                print("\nRAG explanation completed!")

    print("RAG interpreter module loaded successfully!")
