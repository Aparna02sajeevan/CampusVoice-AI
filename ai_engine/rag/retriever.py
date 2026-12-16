
import os

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCUMENT_DIR = os.path.join(BASE_DIR, "documents")


def load_documents():
    documents = []

    for filename in os.listdir(DOCUMENT_DIR):
        if filename.endswith(".txt"):
            path = os.path.join(DOCUMENT_DIR, filename)

            with open(path, "r", encoding="utf-8") as file:
                content = file.read().strip()

            if content:
                documents.append({
                    "source": filename,
                    "content": content
                })

    return documents


def retrieve_documents(question, top_k=2):
    documents = load_documents()

    if not documents or not question.strip():
        return []

    contents = [doc["content"] for doc in documents]

    vectorizer = TfidfVectorizer(stop_words="english")

    vectors = vectorizer.fit_transform(contents + [question])

    similarities = cosine_similarity(
        vectors[-1],
        vectors[:-1]
    )[0]

    ranked_indices = similarities.argsort()[::-1][:top_k]

    results = []

    for index in ranked_indices:
        score = float(similarities[index])

        if score >= 0.15:
            results.append({
                "source": documents[index]["source"],
                "content": documents[index]["content"],
                "similarity": round(score, 3)
            })

    return results
