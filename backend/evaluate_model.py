"""
Evaluate the symptom-checker model: confusion matrix, precision,
recall and F1 per condition.

Run from the backend/ directory:
    python evaluate_model.py

The mock dataset has exactly 5 examples per condition, which is too
small for a single train/test split to mean much (holding out, say,
20% would leave only ~1 example per class in the test set, and the
result would depend heavily on which example happened to be held
out). Instead this uses 5-fold stratified cross-validation: across
the 5 folds, every single example gets used as a held-out test case
exactly once, giving a far more stable estimate than one fixed split
while still never evaluating a prediction on data the model was
trained on for that fold.

Writes:
  evaluation/metrics.md          - precision/recall/F1 per condition
  evaluation/confusion_matrix.png - plotted confusion matrix
"""

import os

import matplotlib

matplotlib.use("Agg")  # no display needed; just save the figure
import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay, classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from app.data.mock_dataset import ALL_CONDITIONS, DATASET
from app.model import build_pipeline

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "evaluation")


def main():
    texts = [row["symptoms"] for row in DATASET]
    labels = [row["condition"] for row in DATASET]

    pipeline = build_pipeline()
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    predicted = cross_val_predict(pipeline, texts, labels, cv=cv)

    report = classification_report(labels, predicted, labels=ALL_CONDITIONS, digits=2)
    print(report)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with open(os.path.join(OUTPUT_DIR, "metrics.md"), "w", encoding="utf-8") as f:
        f.write("# Model evaluation (5-fold stratified cross-validation)\n\n")
        f.write(
            "Every example in the 65-row mock dataset is used as a held-out "
            "test case exactly once, across 5 folds. Metrics below are "
            "therefore computed only on predictions the model never saw "
            "during that fold's training.\n\n"
        )
        f.write("```\n")
        f.write(report)
        f.write("```\n")

    cm = confusion_matrix(labels, predicted, labels=ALL_CONDITIONS)
    fig, ax = plt.subplots(figsize=(10, 9))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=ALL_CONDITIONS)
    disp.plot(ax=ax, xticks_rotation=75, colorbar=False, cmap="Blues")
    ax.set_title("WellSense - Symptom Checker\nConfusion Matrix (5-fold CV)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT_DIR, "confusion_matrix.png"), dpi=150)
    print(f"\nSaved metrics.md and confusion_matrix.png to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
