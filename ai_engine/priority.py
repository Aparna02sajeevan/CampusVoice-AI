
def predict_priority(description):
    text = description.lower()

    critical_keywords = [
        "fire", "emergency", "electric shock",
        "gas leak", "building collapse",
        "serious injury", "medical emergency"
    ]

    high_keywords = [
        "no electricity", "water shortage",
        "network completely down", "unsafe",
        "security issue", "class cancelled",
        "multiple students affected"
    ]

    low_keywords = [
        "suggestion", "recommendation",
        "improvement idea", "request for information"
    ]

    if any(word in text for word in critical_keywords):
        return "high"

    if any(word in text for word in high_keywords):
        return "high"

    if any(word in text for word in low_keywords):
        return "low"

    return "medium"
