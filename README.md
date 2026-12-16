# Hiring Claim Verifier

A fact-checker for hiring claims ("Company X is hiring an SAP Consultant") that **refuses to guess**.
Labels each claim Supported / Contradicted / Needs review, with evidence, freshness and ghost-job flags.

## Pipeline
Search API -> fetch (httpx) -> Trafilatura text -> LLM extracts facts into Pydantic
-> Sentence Transformers title match -> **deterministic rules engine** -> PostgreSQL audit trail.
The LLM extracts facts only; `rules.py` decides the status.

## Run
    cd backend && pip install -r requirements.txt
    cp ../.env.example ../.env   # add keys
    uvicorn app.main:app --reload
    pytest                       # unit tests
    cd .. && PYTHONPATH=backend python eval/run_eval.py

## Evaluation
Adversarial set: closed jobs still indexed, similar titles, ghost jobs, third-party-only.
Metrics: accuracy, false-supported rate, coverage, abstention curve.
Known failure: "SAP Security Consultant" scores 0.81 against "SAP Consultant" (see eval #6).

## Frontend
    cd frontend && npm install && cp .env.example .env && npm run dev
Claim form, status cards with evidence, history sidebar, and a live abstention chart.

## Results (8-case seed set, replace with 40-50 real claims)
Title matching now penalises role-changing words (Security, Basis, Administrator...).
Fixed the earlier false "Supported" on "SAP Security Consultant" at the cost of lower coverage.

## Run with Docker
    cp .env.example .env            # add SEARCH_API_KEY and GEMINI_API_KEY
    docker compose up --build       # API on http://localhost:8000, PostgreSQL included
    curl localhost:8000/health

Single container (uses SQLite unless `DATABASE_URL` is set):

    docker build -t hiring-claim-verifier .
    docker run -p 8000:8000 --env-file .env hiring-claim-verifier

## Tests and CI
    cd backend && pytest -q

- `tests/test_rules.py` – rules engine (expiry, ghost jobs, conflicting sources) and title matching
- `tests/test_api.py` – FastAPI endpoints with the pipeline and database stubbed (offline, no keys)

GitHub Actions (`.github/workflows/ci.yml`) runs on every push and pull request:
backend tests, the adversarial evaluation, the frontend build, and the Docker image build.

## Deploy backend to GCP Cloud Run
Prerequisites: a GCP project, the `gcloud` CLI, and the Cloud Run, Cloud Build and Secret Manager APIs enabled.

    # store secrets once
    printf '%s' "$SEARCH_API_KEY"  | gcloud secrets create search-api-key  --data-file=-
    printf '%s' "$GEMINI_API_KEY"  | gcloud secrets create gemini-api-key  --data-file=-

    # build from the Dockerfile and deploy
    gcloud run deploy hiring-claim-verifier \
      --source . --region asia-south1 --memory 2Gi --allow-unauthenticated \
      --set-secrets SEARCH_API_KEY=search-api-key:latest,GEMINI_API_KEY=gemini-api-key:latest

Without `DATABASE_URL` the service uses SQLite inside the container, which is wiped on every restart.
For a persistent audit trail, create a Cloud SQL for PostgreSQL instance, store the connection string as a secret
(`postgresql+psycopg://USER:PASS@/DB?host=/cloudsql/PROJECT:REGION:INSTANCE`), attach it with
`--add-cloudsql-instances` and `--set-secrets DATABASE_URL=...`.
