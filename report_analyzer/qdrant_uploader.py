
from fastembed import TextEmbedding
from qdrant_client.models import PointStruct

from report_analyzer.qdrant_client import (
    create_qdrant_client
)

from report_analyzer.medical_knowledge import (
    MEDICAL_KNOWLEDGE
)


COLLECTION_NAME = "medipredict_knowledge"


def upload_knowledge():

    print("Loading embedding model...")

    model = TextEmbedding(
        model_name="BAAI/bge-small-en-v1.5"
    )

    documents = [
        item["topic"] + ". " + item["content"]
        for item in MEDICAL_KNOWLEDGE
    ]

    print("Generating embeddings...")

    embeddings = list(
        model.embed(documents)
    )

    client = create_qdrant_client()

    points = []

    for index, item in enumerate(MEDICAL_KNOWLEDGE):

        points.append(
            PointStruct(
                id=index + 1,
                vector=embeddings[index].tolist(),
                payload={
                    "topic": item["topic"],
                    "content": item["content"],
                    "source": item["source"]
                }
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    print("\nKnowledge uploaded successfully!")
    print("Total documents:", len(points))

    client.close()


if __name__ == "__main__":

    try:
        upload_knowledge()

    except Exception as error:
        print("\nKnowledge upload failed!")
        print("Error:", str(error))
