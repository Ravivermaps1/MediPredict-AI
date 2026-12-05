
from qdrant_client.models import (
    Distance,
    VectorParams
)

from report_analyzer.qdrant_client import (
    create_qdrant_client
)


COLLECTION_NAME = "medipredict_knowledge"

# BAAI/bge-small-en-v1.5 embedding dimension
VECTOR_SIZE = 384


def create_knowledge_collection():

    client = create_qdrant_client()

    if client.collection_exists(COLLECTION_NAME):
        print("Collection already exists!")

    else:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE
            )
        )

        print("Qdrant collection created successfully!")

    print("Collection name:", COLLECTION_NAME)
    print("Vector size:", VECTOR_SIZE)

    client.close()


if __name__ == "__main__":

    try:
        create_knowledge_collection()

    except Exception as error:
        print("Qdrant setup failed!")
        print("Error:", str(error))
