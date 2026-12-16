
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def find_duplicate_grievance(new_description, existing_grievances, threshold=0.65):
    if not existing_grievances:
        return None

    descriptions = [
        grievance.description
        for grievance in existing_grievances
    ]

    all_descriptions = descriptions + [new_description]

    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform(all_descriptions)

    similarities = cosine_similarity(
        vectors[-1],
        vectors[:-1]
    )[0]

    best_index = similarities.argmax()
    best_score = float(similarities[best_index])

    if best_score >= threshold:
        return {
            "duplicate": True,
            "grievance_id": existing_grievances[int(best_index)].id,
            "similarity": round(best_score, 3)
        }

    return {
        "duplicate": False,
        "grievance_id": None,
        "similarity": round(best_score, 3)
    }
