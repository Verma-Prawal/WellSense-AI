# WellSense AI - Frontend

React (Vite) app for the symptom checker. Lets a user pick symptoms,
calls the backend's `/predict` endpoint, and shows the predicted
conditions with confidence scores.

## Setup

Prefer not to install Node locally? Use `docker compose up --build`
from the repo root instead - see the
[root README](../README.md#running-with-docker).

```bash
cd frontend
npm install
```

## Running locally

```bash
npm run dev
```

Opens on `http://localhost:5173`. By default it calls the backend at
`http://127.0.0.1:8000` - make sure the backend is running first.

To point at a different backend (e.g. a deployed one), copy `.env.example`
to `.env` and set `VITE_API_BASE_URL`.

## Building for production

```bash
npm run build
```

Outputs static files to `dist/`.

## Tests

```bash
npm run test
```

Uses Vitest + React Testing Library. Covers `SymptomForm`'s validation
and submit behavior, and `ResultsView`'s rendering of predictions,
the no-prediction fallback, and the reset action.

> `npm audit` flags advisories in `vitest`/`vite`/`esbuild`/`tinypool` -
> all dev-only test tooling, not part of the production build output
> (`npm run build`), and exploitable only by a malicious page making
> requests to your local dev server while `npm run dev` is running.
> They're pinned to this Vitest 2.x / Vite 5.x line because the newer
> patched majors require Node >=22.12 (this project was built against
> Node 22.6). Upgrade both when running on a newer Node.

## Structure

- `src/App.jsx` - top-level view state (form vs. results)
- `src/components/SymptomForm.jsx` - symptom chip picker + free-text input,
  with the "at least one symptom" validation
- `src/components/ResultsView.jsx` - predicted conditions with confidence
  bars, the save-results button, and the no-prediction fallback message
- `src/api.js` - fetch wrapper for the backend's `/predict` endpoint
- `src/symptomOptions.js` - curated list of symptoms shown as quick-select
  chips

## Deployment (Vercel)

1. Push this repo to GitHub.
2. In Vercel, import the repo and set the **Root Directory** to `frontend`.
3. Framework preset: Vite (auto-detected).
4. Add an environment variable `VITE_API_BASE_URL` set to your deployed
   backend's URL (e.g. your Render service).
5. Deploy.
