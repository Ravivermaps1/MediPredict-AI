
import os

from dotenv import load_dotenv
from qdrant_client import QdrantClient

load_dotenv()


def create_qdrant_client():
    """Initialize Qdrant cloud client."""

    api_key = os.getenv("QDRANT_API_KEY")
    url = os.getenv("QDRANT_URL")

    if not api_key:
        raise ValueError("QDRANT_API_KEY not found in .env")

    if not url:
        raise ValueError("QDRANT_URL not found in .env")

    client = QdrantClient(
        url=url,
        api_key=api_key
    )

    return client


def test_qdrant_connection():

    client = create_qdrant_client()

    collections = client.get_collections()

    print("\nQDRANT CONNECTION SUCCESSFUL!")

    print("\nAvailable collections:")

    for collection in collections.collections:
        print("-", collection.name)

    if not collections.collections:
        print("No collections found. Database is empty.")

    client.close()


if __name__ == "__main__":

    try:
        test_qdrant_connection()

    except Exception as error:
        print("\nQdrant connection failed!")
        print("Error:", str(error))
