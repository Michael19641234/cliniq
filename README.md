# ClinIQ — Clinical Decision Support System

AI-powered CDSS: doctors submit patient symptoms/labs, get back the top-5 probable
diagnoses with SHAP explanations and a treatment pathway.

Three decoupled services:

```
React (3000) -> Django REST (8000) -> FastAPI ML (8001) -> XGBoost + SHAP
                       |
                  PostgreSQL / Redis
```

## Run with Docker (production-shaped, target environment)

```bash
cp .env.example .env   # edit secrets
docker compose up --build
```

- React: http://localhost:3000
- Django API: proxied under http://localhost:3000/api/
- FastAPI ML service: internal only, not published to the host

## Run locally without Docker (dev loop used to build/verify this repo)

Requires Python 3.9+, Node 18+. No Postgres/Redis needed — Django falls back to
SQLite, and the FastAPI service and React dev server run as plain processes.

### 1. FastAPI ML service

```bash
cd cdss-ml
python -m venv .venv && source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
python training/generate_synthetic_data.py
python training/train.py
uvicorn main:app --reload --port 8002
```

(Local dev uses 8002, not 8001, purely to dodge a port that gets stuck in a
permanently-listening state on the machine this was built on -- see the comment
next to `FASTAPI_ML_URL` in `config/settings.py`. Docker Compose is unaffected
and still uses 8001 internally.)

### 2. Django backend

```bash
cd cdss-backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 8000
```

Django's default (no env var set) already points at `http://localhost:8002` for
local dev. Override `FASTAPI_ML_URL` in `cdss-backend/.env` if you run the ML
service on a different port.

### 3. React frontend

```bash
cd cdss-frontend
npm install
npm run dev
```

Vite dev server proxies `/api` to `http://localhost:8000` (see `vite.config.js`).

## Real ML training (DDXPlus)

`cdss-ml/training/generate_synthetic_data.py` produces a DDXPlus-shaped synthetic
dataset so the pipeline works fully offline. To train on the real dataset instead:

```bash
cd cdss-ml
python training/download_ddxplus.py     # fetches github.com/mila-iqia/ddxplus
python training/train.py --real
```

## Tests

```bash
# Django
cd cdss-backend && python manage.py test

# FastAPI
cd cdss-ml && pytest

# React build sanity check
cd cdss-frontend && npm run build
```
