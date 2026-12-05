
import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def create_groq_client():
    """Initialize Groq API client."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env")

    return Groq(api_key=api_key)


def test_groq_connection():

    client = create_groq_client()

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": (
                    "Reply exactly: "
                    "MediPredict AI Groq API connected successfully."
                )
            }
        ],
        temperature=0,
        max_tokens=50
    )

    print("\nGROQ API RESPONSE:")
    print(response.choices[0].message.content)


if __name__ == "__main__":

    try:
        test_groq_connection()
        print("\nGroq API connection successful!")

    except Exception as error:
        print("\nGroq API connection failed!")
        print("Error:", str(error))
