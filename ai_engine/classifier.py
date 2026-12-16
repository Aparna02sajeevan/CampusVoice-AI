
import os
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "saved_models",
    "grievance_classifier.pkl"
)

# Load the trained model
model = joblib.load(MODEL_PATH)


def classify_grievance(description):
    """Predict the category of a grievance."""

    if not description or not description.strip():
        return {
            "category": "other",
            "confidence": 0.0
        }

    probabilities = model.predict_proba([description])[0]

    best_index = probabilities.argmax()

    category = model.classes_[best_index]
    confidence = float(probabilities[best_index])

    if confidence < 0.35:
        category = "other"

    return {
        "category": category,
        "confidence": round(confidence, 3)
    }
