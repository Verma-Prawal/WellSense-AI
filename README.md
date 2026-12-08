# WellSense AI - Patient Symptom Checker

A fictional health-tech web app where a user enters their symptoms and
receives potential health condition suggestions with confidence scores,
from a simple ML model trained on a mock dataset.

## Architecture

```
┌──────────────┐        POST /predict        ┌───────────────────┐
│   Frontend   │ ───────────────────────────▶ │     Backend        │
│  React + Vite│                               │  FastAPI           │
│  (Vercel)    │ ◀─────────────────────────── │  (Render)           │
└──────────────┘   { conditions, message }     │  TF-IDF + Naive    │
                                                │  Bayes model        │
                                                │  (app/model.py)     │
                                                └───────────────────┘
```

- **Frontend** (`frontend/`): React app - symptom input form with
  validation, a results page with confidence bars, and a save-results
  option. See [`frontend/README.md`](frontend/README.md).
- **Backend** (`backend/`): FastAPI service that trains a small Naive
  Bayes classifier on a mock symptom-to-condition dataset and serves
  predictions with confidence scores over a REST API. See
  [`backend/README.md`](backend/README.md).

No database/persistence layer is used - "saving results" is a
client-side download of the prediction as JSON

## Quick start

**Option A - Docker (no local Python/Node needed):**
```bash
docker compose up --build
```
See [Running with Docker](#running-with-docker) below.

**Option B - run locally:**
```bash
# Terminal 1 - backend
cd backend
python -m venv .venv && .venv\Scripts\activate   # or source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Terminal 2 - frontend
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`, pick some symptoms, and submit.

## Example

**Input:** `fever, cough, fatigue`

**Output:**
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

**Input (unrecognised):** `purple elephants, time travel`

**Output:**
```json
{ "conditions": [], "message": "Unable to predict conditions at this time" }
```

## Model evaluation

5-fold stratified cross-validation over the mock dataset gives
**94% weighted F1** across the 13 conditions:

![Confusion matrix](backend/evaluation/confusion_matrix.png)

Full per-condition precision/recall/F1 in
[`backend/evaluation/metrics.md`](backend/evaluation/metrics.md); see
[`backend/README.md`](backend/README.md#model-evaluation) for how it's
computed and why cross-validation (not a single train/test split) was
used on a dataset this small.

## Testing

Backend (pytest + FastAPI's `TestClient`):
```bash
cd backend
pip install -r requirements-dev.txt
pytest -v
```
Covers: the empty/blank-symptom validation path, a known-symptom
prediction matching its expected top condition, confidence scores
staying within a valid range and sorted order, the no-match fallback
for unrecognised input, and the `/health` and `/symptoms` endpoints.

Frontend (Vitest + React Testing Library):
```bash
cd frontend
npm install
npm run test
```
Covers: the "Please enter at least one symptom" validation (and that
submission is blocked), chip and free-text symptom selection being
passed through on submit, the results view rendering conditions with
confidence scores, and the no-prediction fallback message.

## Documentation Links

- 📄 **Frontend:** [Frontend Documentation](https://docs.google.com/document/d/1OVHIYdiQQuj1O3m62CPsc7-3mfRdn26ox6XcwDB5wlg/edit?tab=t.0)
- ⚙️ **Backend:** [Backend Documentation](https://docs.google.com/document/d/1JTlXtKA2I0Y7DQgSHeUAGqeBj7HFvTNxg8vSPuT4oiQ/edit?tab=t.0)
- 🧠 **ML Model:** [ML Model Documentation](https://docs.google.com/document/d/1LakQ3lRiBj9zQ_vzx5O1GYjMjHhKLk0vPsZYLZ5OFXc/edit?tab=t.0)
- 🗺️ **System Diagrams:** [Architecture & Flow Diagrams](https://docs.google.com/document/d/11RpV1kQSrc-blZk_X4JgDbu_0aZoBJcoISaEBox8f-w/edit?tab=t.0#heading=h.8ijn0allsiiu)

## AI usage

**Tools used:** Claude (Claude Code), an AI coding assistant, for the
WellSense AI Project. Dataset references from Kaggle and ChatGPT.

**What it was used for:** scaffolding the FastAPI backend and React
frontend, the TF-IDF/Naive Bayes model code, implementing the validation and fallback-message logic, writing
the automated test suites (pytest and Vitest), and drafting this
documentation.

**What I did myself:** reviewed the generated code, looked on Kaggle for 
various popular datasets and selected few of the most common symptoms, ran 
both the backend and frontend locally and in a browser to verify every
requirement in the brief end-to-end (validation error, a real
prediction with confidence scores, the unrecognised-symptom fallback),
did the testing part, thought about future scope of work for scalability 
like adding Elastic Search, Redis, Locast Unit Tests etc


## Running with Docker

```bash
docker compose up --build
```

Builds the backend (model trained at build time), the frontend
(static build served by nginx), and a Prometheus + Grafana monitoring
stack, then opens on:
- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000` (To access the backend api documentation : `/docs`)
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000` (anonymous viewer access; the
  "WellSense AI" dashboard is provisioned automatically - no login
  or manual setup needed)

No local Python/Node install needed - just Docker.

## Monitoring

The backend exposes real Prometheus metrics at `GET /metrics`
(`backend/app/metrics.py`) - not seeded/sample data, but counters and
histograms updated on every actual request:

- `predict_requests_total{outcome}` - every `/predict` call, split by
  matched / no_match / validation_error.
- `prediction_confidence_percent` - a histogram of the top prediction's
  confidence score, which is the model-drift signal: if this
  distribution shifts toward lower confidence over time, the model is
  drifting away from what users are actually typing.
- `predictions_by_condition_total{condition}` - which condition wins
  most often, to catch a model that's collapsed onto a handful of
  conditions regardless of input.
- `http_requests_total` / `http_request_duration_seconds` - standard
  request-rate, latency and error-rate metrics for every endpoint.

`docker compose up` also starts Prometheus (scraping the backend every
5s, `monitoring/prometheus.yml`) and Grafana, with a dashboard
("WellSense AI - Symptom Checker") provisioned automatically from
`monitoring/grafana/provisioning/` - open `http://localhost:3000` and
it's already there, no manual datasource or import step. Submit a few
symptom checks through the running frontend and watch the panels
update live.

## Future scope / scalability

This project is intentionally small - a mock dataset, a single Naive
Bayes model, no database.
Below is how it would actually need to change to serve real traffic

### High-level architecture at scale

```
                    ┌────────────┐
                    │   Client   │
                    └─────┬──────┘
                          │
                    ┌─────▼──────┐
                    │  CDN / LB  │  (static frontend + TLS)
                    └─────┬──────┘
                          │
                 ┌────────▼─────────┐
                 │   API Gateway    │  (auth, rate limiting)
                 └────────┬─────────┘
                          │
          ┌───────────────┼───────────────┐
          │               │               │
   ┌──────▼─────┐  ┌──────▼─────┐  ┌──────▼─────┐
   │ API replica│  │ API replica│  │ API replica│   (horizontally scaled
   └──────┬─────┘  └──────┬─────┘  └──────┬─────┘    FastAPI instances)
          │               │               │
          └───────┬───────┴───────┬───────┘
                  │               │
           ┌──────▼─────┐  ┌──────▼──────┐
           │   Redis     │  │Elasticsearch│
           │  (cache)    │  │ (symptom    │
           │             │  │  search)    │
           └─────────────┘  └─────────────┘
                  │
           ┌──────▼──────┐
           │  Postgres   │  (if/when saved results need to persist
           │ (optional)  │   server-side instead of client downloads)
           └─────────────┘

   All replicas emit metrics ──▶ Prometheus ──▶ Grafana dashboards
   (latency, error rate, prediction-confidence distribution, throughput)
```

### Where each piece would actually earn its place

- **Redis** - cache predictions for identical/near-identical symptom
  sets (the model is deterministic, so repeated queries are pure
  cache hits), and rate-limit per client.
- **Elasticsearch** - once the symptom vocabulary is large and
  user-typed (not a fixed chip list), use it for fuzzy/typo-tolerant
  matching and autocomplete ("feever" -> "fever") instead of exact
  TF-IDF token overlap.
- **Horizontally scaled API replicas behind a load balancer** - the
  model is small and stateless per request, so this scales linearly;
  no sticky sessions needed.
- **A real database** (Postgres) - only needed if "save results"
  moves from a client-side download to actually persisting a user's
  history server-side; that would also be the point to add auth and
  an ER diagram for a `User` / `SymptomCheck` schema.
- **Locust** for load testing - not a replacement for the pytest/Vitest
  unit tests, but a way to simulate many concurrent users hitting 
  `/predict` to find the API's actual throughput ceiling and latency 
  under load before deciding how many replicas it needs behind the load balancer.
