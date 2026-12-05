# Sheep Price Predictor (E-RRAHBA)

Predicts the price of a sheep in Morocco for Eid al-Adha 2027 with a polynomial regression model
implemented manually in a course notebook.

## Structure

```
sheep-price-predictor/
├── apps/
│   ├── frontend/            React 19 + Vite + TS + Tailwind (existing UI)
│   │   └── src/services/    apiClient.ts (all HTTP) + predictionApi.ts (endpoints, mapping)
│   └── backend/             FastAPI
│       ├── app/
│       │   ├── main.py            app factory: CORS, startup, error handlers
│       │   ├── api/routes/        health.py, predictions.py (thin HTTP layer)
│       │   ├── schemas/           Pydantic request/response models
│       │   ├── services/          prediction_service.py (only code that calls the ML part)
│       │   ├── ml/                artifact.py (load + validate), polynomial_model.py (inference)
│       │   ├── repositories/      database queries
│       │   ├── models/            SQLAlchemy table
│       │   └── core/              settings, DB setup, feature definitions
│       ├── tests/
│       ├── pyproject.toml
│       └── .env.example
├── data/model/              put model_artifact.json here
├── notebooks/               your notebook
├── docs/model-export.md     how to export the model from the notebook
├── package.json, pnpm-workspace.yaml
```

## Prerequisites

Node 20+, [pnpm](https://pnpm.io), Python 3.11+, [uv](https://docs.astral.sh/uv/).

## Install

Works the same on every OS, run each line separately (no `&&`, so it also works in Windows PowerShell 5.1 and cmd):

```bash
pnpm install
uv sync --directory apps/backend
```

Create the env files (copy the examples):

```bash
# macOS / Linux / Git Bash
cp apps/backend/.env.example apps/backend/.env
cp apps/frontend/.env.example apps/frontend/.env
```
```powershell
# Windows PowerShell or cmd
copy apps\backend\.env.example apps\backend\.env
copy apps\frontend\.env.example apps\frontend\.env
```

## Run

From the repo root, in two terminals:

```bash
pnpm dev:backend        # http://localhost:8000  (docs: /docs)
pnpm dev:frontend       # http://localhost:5173
```

Windows notes: install uv with `powershell -c "irm https://astral.sh/uv/install.ps1 | iex"` and pnpm with
`npm i -g pnpm`, then reopen the terminal. If the backend fails to start, run
`uv run --directory apps/backend uvicorn app.main:app --reload --port 8000` directly.

## Environment

Backend (`apps/backend/.env`): `APP_ENV`, `DATABASE_URL` (SQLite by default), `ALLOWED_ORIGINS`
(comma-separated CORS origins), `MODEL_ARTIFACT_PATH`.
Frontend (`apps/frontend/.env`): `VITE_API_BASE_URL`. Public value only, never a secret.
Real `.env` files are git-ignored.

## API

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | `status` and `model_loaded` (plus the reason when not loaded) |
| POST | `/api/predictions` | validate, run the model, save, return `201` + the record. `503` if no model, `422` if invalid |
| GET | `/api/predictions?limit=50&offset=0` | history, newest first: `{items,total,limit,offset}` |
| GET | `/api/predictions/{id}` | one record, or `404` |

Body of `POST /api/predictions` (snake_case): `weight_kg, age_months, breed, gender, region,
days_before_eid, demand_index, rainfall_index, livestock_supply, purchasing_power`.
Response adds `id`, `predicted_price` (DH) and `created_at`.

## Connect your trained model

No model is shipped: until `data/model/model_artifact.json` exists, `/api/health` reports
`model_loaded: false` and `POST /api/predictions` returns `503 model_unavailable` (the UI says so).
No fake prediction is ever returned. Paste `notebooks/export_model_cell.py` in your notebook and follow [docs/model-export.md](docs/model-export.md), then restart the backend.

## How frontend and backend communicate

The form calls `createPrediction()` in `predictionApi.ts`, which sends JSON through `apiClient.ts`
to `POST /api/predictions`. The backend validates it, calls `PredictionService`, saves the row in
SQLite and returns it; the UI shows the price and reloads the history with `GET /api/predictions`.
CORS only allows the origins in `ALLOWED_ORIGINS`. History persists in the database file.

## Data provenance

See [docs/data-provenance.md](docs/data-provenance.md): the dataset is partly simulated and the breed/region names are a team convention. Say so in the report.

## Tests


```bash
pnpm test:backend      # or: uv run --directory apps/backend pytest
```

Tests use a temporary SQLite database and a small test-only artifact built in `tests/conftest.py`.
