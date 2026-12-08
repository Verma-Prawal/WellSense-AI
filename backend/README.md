# WellSense AI - Backend

FastAPI service that predicts potential health conditions from
user-reported symptoms, using a model trained on a mock dataset.

## Setup

Prefer not to install Python locally? `docker build -t healthtrack-backend .`
then `docker run -p 8000:8000 healthtrack-backend` - or use
`docker compose up --build` from the repo root to run both services
together.

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

> If `python -m venv` fails with a path-length error on Windows, you're
> likely working from a very deeply nested folder - move the project
> closer to your drive root, or run `pip install --user -r requirements.txt`
> without a virtual environment.

## Running

```bash
uvicorn app.main:app --reload
```

The API serves on `http://127.0.0.1:8000`. Interactive docs (auto-generated
by FastAPI) are available at `http://127.0.0.1:8000/docs`.

## Training the model

```bash
python train_model.py
```

This trains on the mock dataset in `app/data/mock_dataset.py` and saves
the result to `app/model_artifacts/model.joblib`. You don't have to
run this manually - the API trains and caches the model automatically
on first startup if that file is missing.

### How the model works

- **Data**: `app/data/mock_dataset.py` is a small, hand-written dataset -
  65 short symptom descriptions spread across 13 fictional conditions
  (e.g. `"fever cough fatigue body ache chills" -> "Flu"`). It's
  fabricated for this demo, not sourced from a real clinical dataset.
- **Pipeline**: `TfidfVectorizer` turns the symptom text into weighted
  word-frequency vectors, then `MultinomialNB` (Naive Bayes) classifies
  the vector into a condition. Naive Bayes was chosen because it's fast
  to train on a tiny dataset and its `predict_proba` output doubles
  directly as the "confidence score" the brief asks for.
- **Inference** (`app/model.py`): symptoms are joined into one string,
  vectorized, and scored against all 13 conditions. The top 3 conditions
  by probability are returned. If none of the input words were seen in
  training at all, or the top prediction's confidence is below 12%, the
  API returns an empty result instead of a low-quality guess, and the
  caller shows the "unable to predict" fallback.

## Model evaluation

```bash
python evaluate_model.py
```

Runs 5-fold stratified cross-validation over the mock dataset (every
example is held out and predicted on exactly once) and writes
`evaluation/metrics.md` (precision/recall/F1 per condition) and
`evaluation/confusion_matrix.png`. Current result: **94% weighted F1**
across the 13 conditions - see [`evaluation/metrics.md`](evaluation/metrics.md)
and the [confusion matrix](evaluation/confusion_matrix.png). The few
off-diagonal confusions (e.g. Flu/Common Cold, Food Poisoning/
Gastroenteritis) are between conditions whose mock symptom sets
genuinely overlap, which is expected.

## Tests

```bash
pip install -r requirements-dev.txt
pytest -v
```

`tests/test_model.py` unit-tests the prediction logic directly;
`tests/test_api.py` exercises the HTTP layer (validation, successful
predictions, the no-match fallback) via FastAPI's `TestClient`.

## API

### `POST /predict`

Request:
```json
{ "symptoms": ["fever", "cough", "fatigue"] }
```

Response (match found):
```json
{
  "conditions": [
    { "condition": "Flu", "confidence": 23.4 },
    { "condition": "Dehydration", "confidence": 8.3 },
    { "condition": "Asthma", "confidence": 8.2 }
  ],
  "message": null
}
```

Response (no symptoms provided) - `400 Bad Request`:
```json
{ "detail": "Please enter at least one symptom" }
```

Response (symptoms don't match anything the model recognises):
```json
{ "conditions": [], "message": "Unable to predict conditions at this time" }
```

### `GET /symptoms`

Returns the raw symptom-token vocabulary and the list of conditions the
model was trained on - mostly for debugging/reference.

### `GET /health`

Basic liveness check, returns `{"status": "ok"}`.

## Deployment (Render)

1. Push this repo to GitHub.
2. In Render, create a new **Web Service** pointed at the `backend/`
   directory.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Set the `FRONTEND_ORIGIN` environment variable to your deployed
   frontend's URL (e.g. `https://your-app.vercel.app`) once you have it,
   so CORS only allows that origin instead of `*`.
