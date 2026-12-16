
import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(
    BASE_DIR, "dataset", "grievance_dataset.csv"
)

MODEL_DIR = os.path.join(BASE_DIR, "saved_models")
MODEL_PATH = os.path.join(
    MODEL_DIR, "grievance_classifier.pkl"
)

# Load dataset
data = pd.read_csv(DATASET_PATH)

# Clean data
data = data.dropna(subset=["complaint_text", "category"])

data["complaint_text"] = (
    data["complaint_text"].astype(str).str.strip()
)

data["category"] = (
    data["category"].astype(str).str.strip()
)

data = data[
    (data["complaint_text"] != "") &
    (data["category"] != "")
]

print("Dataset size:", len(data))
print("\nCategory distribution:")
print(data["category"].value_counts())

# Training and testing split
X_train, X_test, y_train, y_test = train_test_split(
    data["complaint_text"],
    data["category"],
    test_size=0.2,
    random_state=42,
    stratify=data["category"]
)

# Lightweight ML pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        max_features=5000
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ))
])

# Train
model.fit(X_train, y_train)

# Evaluate
predictions = model.predict(X_test)

print("\nAccuracy:", accuracy_score(y_test, predictions))

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    zero_division=0
))

# Save model
os.makedirs(MODEL_DIR, exist_ok=True)

joblib.dump(model, MODEL_PATH)

print("\nModel saved successfully!")
print(MODEL_PATH)
