> [!WARNING]
> **🚧 Work in progress: not yet production-ready**
>
> This project is under active development by [@hexsyro](https://github.com/hexsyro).
> Interfaces, configuration keys and the database schema may change without notice,
> and some acceptance criteria are not yet met.
>
> **Feedback and issues are welcome:** please open a [GitHub issue](../../issues),
> or reach out on X: [@hexsyro](https://x.com/hexsyro).
>
> *Last updated: 17 December 2026*

# 💎 Diamond Price API

**A validated, authenticated, containerised prediction API that another application can call.**

The service wraps a scikit-learn regression pipeline behind a FastAPI endpoint. Requests are validated with Pydantic, protected by an API key, answered with a model version and request ID, and the whole service runs in Docker with health checks.

> Part of a three-repository production-ML series: [late-delivery-batch-predictor](https://github.com/hexsyro/late-delivery-batch-predictor) (batch) → **diamond-price-api** (this repo) → [model-ops-lab](https://github.com/hexsyro/model-ops-lab) (monitoring, updates, rollback).

---

## 🎯 Project Questions

- Can a model be exposed so that invalid input is rejected before it ever reaches the model?
- Do the API's predictions exactly match local inference on the same inputs?
- What happens — and what does the client see — when the model is missing or the key is wrong?
- Can someone else call the deployed service using only the documentation?

---

## 🏗️ Architecture

```mermaid
flowchart LR
    C[Client application] -->|POST /predict + X-API-Key| A[FastAPI app]
    A --> K{API key valid?}
    K -->|no| E1[401]
    K -->|yes| S{Schema valid?}
    S -->|no| E2[422 with field messages]
    S -->|yes| I[inference.predict_records]
    I --> M[Saved scikit-learn Pipeline loaded at startup]
    M --> O[200: predictions + model_version + request_id]
    H[Host / monitor] -->|GET /health, /ready| A
```

---

## 🔌 API Overview

| Method & path | Auth | Purpose |
|---|---|---|
| `GET /health` | none | Liveness: the process is running |
| `GET /ready` | none | Readiness: 200 only when the model is loaded, otherwise 503 |
| `POST /predict` | `X-API-Key` header | Predict prices for 1–N diamonds |

Illustrative request and response (values for illustration only):

```json
POST /predict
{ "records": [ { "carat": 0.7, "cut": "Ideal", "color": "G", "clarity": "VS2",
                 "depth": 61.5, "table": 56, "x": 5.7, "y": 5.72, "z": 3.5 } ] }

200 OK
{ "predictions": [ 2750.0 ], "model_version": "v1", "request_id": "…" }
```

| Status | Meaning |
|---|---|
| 200 | Prediction returned |
| 401 | Missing or invalid API key |
| 422 | Request failed validation (message names the field) |
| 503 | Model not loaded |
| 500 | Unexpected error (generic message; details only in server logs) |

Full reference: `docs/API.md`.

---

## 🔑 Key Design Decisions

| Decision | Why |
|---|---|
| One shared `predict_records` function | API, scripts and tests cannot disagree |
| Model loaded once at startup (lifespan) | No per-request disk I/O; clear 503 if loading fails |
| Pydantic schemas with ranges and allowed values, extra fields forbidden | Typos and impossible inputs fail fast with readable messages |
| API keys and settings only in environment variables | Nothing sensitive in Git or in the image |
| Constant-time key comparison | Avoids timing attacks on key checks |
| Request bodies and keys never logged | Logs carry request ID, status, duration and record count only |
| Model metadata saved beside the pipeline | Version, training date, library versions and metrics travel with the model |

---

## 📁 Repository Structure

```
diamond-price-api/
├── src/diamond_api/   config, schemas, train, model_loader, inference, security, errors, main
├── scripts/           train_model.py, client_example.py
├── tests/             valid, invalid, auth, parity, model-unavailable
├── models/            saved pipeline + metadata (generated)
├── docs/              PROJECT_BRIEF, API, DEPLOYMENT, LIMITATIONS, TROUBLESHOOTING
├── Dockerfile  .dockerignore  .env.example
├── pyproject.toml  requirements.txt
└── README.md
```

---

## 🛠️ Setup & Run

```bash
git clone <repo-url> && cd diamond-price-api
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
python scripts/train_model.py                          # trains and saves models/
uvicorn diamond_api.main:app --reload                  # http://127.0.0.1:8000/docs
```

Docker:

```bash
docker build -t diamond-api:1 .
docker run --rm -p 8000:8000 -e API_KEYS=local-test-key diamond-api:1
```

Example client: `python scripts/client_example.py`

---

## ⚙️ Configuration

| Variable | Purpose |
|---|---|
| `MODEL_PATH` | Location of the saved pipeline |
| `API_KEYS` | Comma-separated list of accepted keys |
| `LOG_LEVEL` | Logging verbosity |
| `PORT` | Port to listen on (used by many hosts) |

---

## ✅ Testing

```bash
pytest -q
```

Covers valid and invalid requests, authentication failures, parity between API and local predictions, and behaviour when the model is unavailable.

---

## 📈 Results

| Model | MAE (USD) | RMSE (USD) |
|---|---|---|
| Baseline: median price | — | — |
| Baseline: linear model on carat | — | — |
| Pipeline | — | — |

| Deployment | |
|---|---|
| Live endpoint | — |
| Hosting environment | — |

---

## ⚠️ Limitations

See `docs/LIMITATIONS.md`. The model reflects a single historical dataset and is a demonstration, not a valuation tool. Not covered: high-availability infrastructure, load guarantees, Kubernetes, advanced security, streaming.

---

## 📄 Data

The public "diamonds" dataset (~54k rows: carat, cut, colour, clarity, depth, table, x, y, z, price).

---

## 🧰 Skills Demonstrated

| Area | Skills |
|---|---|
| API development | FastAPI, HTTP status codes, JSON contracts, Pydantic validation, error handling |
| Security & config | API-key authentication, environment-variable configuration, secret hygiene |
| ML serving | Startup model loading, shared inference logic, version metadata |
| Testing | pytest, TestClient, parity and failure-mode tests |
| Deployment | Dockerfile, container run, health checks, hosted deployment, reading logs, restarts |
| Documentation | API reference, deployment guide, limitations, troubleshooting |

---

## 🔭 Possible Extensions

- Batch endpoint with a documented size limit
- Request IDs propagated into structured JSON logs
- Prediction intervals instead of point estimates
