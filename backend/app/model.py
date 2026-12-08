"""
Training and inference for the WellSense AI symptom checker.

Model: a scikit-learn Pipeline of TfidfVectorizer -> MultinomialNB,
trained on the mock dataset in app/data/mock_dataset.py. Naive Bayes
is used (rather than Logistics Regression, SVM or Random Forest) 
specifically because it gives calibrated-enough predict_proba scores to use as the
"confidence score" the brief asks for, while staying simple enough
to train in milliseconds on a tiny dataset.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from app.data.mock_dataset import DATASET

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model_artifacts", "model.joblib")

# Below this confidence (as a fraction, 0-1) a prediction is treated as
# too unreliable to show, triggering the "no predictions can be made"
# fallback instead of a misleadingly confident-looking guess.
MIN_CONFIDENCE = 0.12

TOP_K = 3


@dataclass
class Prediction:
    condition: str
    confidence: float  # percentage, 0-100


def build_pipeline() -> Pipeline:
    return Pipeline(
        [
            ("tfidf", TfidfVectorizer()),
            ("clf", MultinomialNB()),
        ]
    )


def train_and_save(path: str = MODEL_PATH) -> Pipeline:
    """Train the model on the mock dataset and persist it to disk."""
    texts = [row["symptoms"] for row in DATASET]
    labels = [row["condition"] for row in DATASET]

    pipeline = build_pipeline()
    pipeline.fit(texts, labels)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    joblib.dump(pipeline, path)
    return pipeline


def load_or_train(path: str = MODEL_PATH) -> Pipeline:
    """Load a previously trained model, or train one on the fly if missing."""
    if os.path.exists(path):
        return joblib.load(path)
    return train_and_save(path)


# Loaded once at process startup and reused for every request.
_PIPELINE = load_or_train()


def _normalize(symptoms: list[str]) -> str:
    return " ".join(s.strip().lower() for s in symptoms if s.strip())


def predict_conditions(symptoms: list[str], top_k: int = TOP_K) -> list[Prediction]:
    """
    Predict likely conditions for a list of free-text symptoms.

    Returns an empty list when the input doesn't resemble anything the
    model was trained on (e.g. unrecognised symptoms, or confidence
    too low to be meaningful) so the caller can show the required
    fallback message instead of a low-quality guess.
    """
    text = _normalize(symptoms)
    if not text:
        return []

    vectorizer: TfidfVectorizer = _PIPELINE.named_steps["tfidf"]
    vector = vectorizer.transform([text])
    if vector.nnz == 0:
        # None of the input tokens were seen during training at all.
        return []

    classifier: MultinomialNB = _PIPELINE.named_steps["clf"]
    probabilities = classifier.predict_proba(vector)[0]
    classes = classifier.classes_

    ranked = sorted(zip(classes, probabilities), key=lambda pair: pair[1], reverse=True)
    top = ranked[:top_k]

    if not top or top[0][1] < MIN_CONFIDENCE:
        return []

    return [
        Prediction(condition=condition, confidence=round(float(prob) * 100, 1))
        for condition, prob in top
        if prob > 0
    ]
