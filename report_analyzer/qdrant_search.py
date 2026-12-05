
from fastembed import TextEmbedding

from report_analyzer.qdrant_client import (
    create_qdrant_client
)


COLLECTION_NAME = "medipredict_knowledge"
MODEL_NAME = "BAAI/bge-small-en-v1.5"


def search_knowledge(query, limit=3):
    """Search Qdrant and return matching knowledge."""

    model = TextEmbedding(model_name=MODEL_NAME)

    query_vector = list(
        model.query_embed(query)
    )[0].tolist()

    client = create_qdrant_client()

    try:
        results = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=limit
        ).points

        knowledge = []

        for result in results:
            knowledge.append({
                "topic": result.payload.get("topic"),
                "content": result.payload.get("content"),
                "source": result.payload.get("source"),
                "score": result.score
            })

        return knowledge

    finally:
        client.close()


if __name__ == "__main__":

    query = (
        "Can an abnormal laboratory result "
        "confirm a disease?"
    )

    results = search_knowledge(query)

    print("\nQDRANT SEARCH RESULTS")
    print("=" * 45)

    for item in results:
        print("\nTopic:", item["topic"])
        print("Content:", item["content"])
        print("Score:", round(item["score"], 4))

    print("\nKnowledge search completed!")
