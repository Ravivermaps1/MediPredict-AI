MEDICAL_KNOWLEDGE = [
    {
        "topic": "Laboratory Reference Ranges",
        "content": (
            "Laboratory reference ranges may vary "
            "between laboratories. Results should "
            "be interpreted using the reference "
            "interval printed on the report."
        ),
        "source": "MediPredict AI educational guidance"
    },
    {
        "topic": "Abnormal Laboratory Results",
        "content": (
            "A laboratory result outside its "
            "reference interval does not by itself "
            "establish a medical diagnosis."
        ),
        "source": "MediPredict AI educational guidance"
    },
    {
        "topic": "Medical Report Interpretation",
        "content": (
            "Laboratory results should be considered "
            "in the context of the complete clinical "
            "picture by a qualified healthcare professional."
        ),
        "source": "MediPredict AI educational guidance"
    }
]


if __name__ == "__main__":

    print("MEDIPREDICT AI - MEDICAL KNOWLEDGE")
    print("=" * 45)

    for item in MEDICAL_KNOWLEDGE:
        print("\nTopic:", item["topic"])
        print("Content:", item["content"])
        print("Source:", item["source"])

    print("\nTotal knowledge entries:", len(MEDICAL_KNOWLEDGE))
    print("\nKnowledge file working successfully!")