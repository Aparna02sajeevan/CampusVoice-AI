
from ai_engine.rag.retriever import retrieve_documents


def generate_answer(question):
    results = retrieve_documents(question)

    if not results:
        return {
            "answer": (
                "I could not find relevant information "
                "in the available college policies."
            ),
            "sources": []
        }

    best_result = results[0]

    answer = (
        "According to the available college policy:\n\n"
        + best_result["content"]
    )

    return {
        "answer": answer,
        "sources": [
            best_result["source"]
        ]
    }
