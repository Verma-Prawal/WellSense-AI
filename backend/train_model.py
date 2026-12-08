"""
Standalone entry point to (re)train the symptom-checker model.

Run from the backend/ directory:
    python train_model.py

This regenerates app/model_artifacts/model.joblib from the mock
dataset in app/data/mock_dataset.py. The API also auto-trains on
first run if that file is missing, but running this explicitly is
the clearest way to see/demo the training step.
"""

from app.model import MODEL_PATH, train_and_save
from app.data.mock_dataset import DATASET, ALL_CONDITIONS

if __name__ == "__main__":
    print(f"Training on {len(DATASET)} mock examples across {len(ALL_CONDITIONS)} conditions...")
    train_and_save(MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")
