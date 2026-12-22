
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .retriever import retrieve_documents


def generate_answer(question):
    question = question.strip()

    if not question:
        return {
            "answer": "Please enter a question.",
            "sources": []
        }

    try:
        search_question = question.lower()



        if any(word in search_question for word in ["submit", "raise", "file"]):
            search_question += (
            " grievance submission title detailed description "
            "accurate information complaints"
        )

        elif "track" in search_question or "status" in search_question:
            search_question += (
            " track submitted grievance current status"
        )

        elif "feedback" in search_question:
            search_question += (
                " feedback after grievance resolution"
        )


        if any(word in search_question for word in [
    "bring", "carry", "documents", "document"
]) and any(word in search_question for word in [
    "exam", "examination", "hall"
]):
            search_question += (
        " valid college identity card examination hall ticket "
        "required documents"
    )




        if "mess" in search_question:
            search_question += (
        " food quality food quantity hygiene "
        "drinking water meal timings dining facilities "
        "grievance system mess administration complaints"
    )

        documents = retrieve_documents(search_question, top_k=4)
    except ValueError:
        documents = []

    if not documents:
        return {
            "answer": (
                "I couldn't find relevant information in the "
                "available policy documents. Please contact "
                "the college administration for clarification."
            ),
            "sources": []
        }

    sentences = []

    for document in documents:
        content = document["content"]

        for sentence in re.split(r"(?<=[.!?])\s+|\n+", content):
            sentence = sentence.strip()

            if len(sentence.split()) >= 6 and not sentence.isupper():
                sentences.append({
                    "text": sentence,
                    "source": document["source"]
                })

    if not sentences:
        return {
            "answer": "No relevant information was found.",
            "sources": []
        }

    try:
        texts = [item["text"] for item in sentences]

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        vectors = vectorizer.fit_transform(texts + [search_question])

        similarities = cosine_similarity(
            vectors[-1], vectors[:-1]
        )[0]

    except ValueError:
        return {
            "answer": "No relevant information was found.",
            "sources": []
        }

    ranked = sorted(
        enumerate(similarities),
        key=lambda item: item[1],
        reverse=True
    )

    selected = []
    sources = []

    for index, score in ranked:
        if score < 0.08:
            continue

        sentence = sentences[index]["text"]

        if sentence not in selected:
            selected.append(sentence)

            source = sentences[index]["source"]

            if source not in sources:
                sources.append(source)

        if len(selected) == 3:
            break

    if not selected:
        return {
            "answer": (
                "I couldn't find sufficiently relevant information "
                "in the available policy documents."
            ),
            "sources": []
        }

    answer = (
        "Based on the available policy documents:\n\n"
        + " ".join(selected)
    )

    return {
        "answer": answer,
        "sources": sources
    }
