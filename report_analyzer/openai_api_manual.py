
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def test_openai_api():

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY missing in .env")

    client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model="gpt-4.1-mini",
        input="Reply with exactly: MediPredict AI API connection successful."
    )

    print("\nAPI RESPONSE:")
    print(response.output_text)

    assert response.output_text.strip()


if __name__ == "__main__":
    test_openai_api()
