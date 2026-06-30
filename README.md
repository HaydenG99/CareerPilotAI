# CareerPilot AI

Full-stack AI application that analyzes job descriptions, calculates **ATS match
scores**, dynamically generates **tailored resumes and cover letters**, and
tracks job applications — built with a clean, SaaS-ready layered architecture.

> **Status:** Milestone 1 — runnable, fully-tested backend foundation. The
> resume tailoring + ATS scoring pipeline works end-to-end with **zero external
> API keys** (deterministic TF-IDF + keyword ranking). The AI layer is
> provider-agnostic and lights up when an OpenAI key is supplied.

## Architecture

```
Frontend (React, planned)  ──►  API (FastAPI routers)
                                  │
                                  ▼
                              Services  ──►  AI provider (stub | openai)
                                  │
                                  ▼
                          Models (SQLAlchemy)  ──►  Database (SQLite / Postgres)
```

Layers never reach "downward" past their neighbor: routes call services, services
call models + utils, and only the `ai/` package knows about any LLM vendor.

```
backend/app/
  main.py        FastAPI entry point (app factory + lifespan)
  config.py      Typed settings (pydantic-settings)
  database.py    Engine, session, Base, init_db
  api/           Thin routers: resume / job / cover / tracker
  services/      Business logic: resume, ats, keyword, job, cover, export
  models/        SQLAlchemy ORM aggregate (resume + experience/project/...)
  schemas/       Pydantic request/response contracts
  ai/            Provider-agnostic interface + stub + optional OpenAI
  utils/         Pure algorithms: keyword_ranker, similarity (TF-IDF), parser
  prompts/       Prompt templates for the AI layer
```

## Quickstart

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# Run the API (creates the SQLite DB automatically on startup)
uvicorn app.main:app --reload
# Open http://localhost:8000/docs for interactive Swagger UI
```

### Try the pipeline end-to-end

```bash
# 1. Import the example master resume
curl -s -X POST localhost:8000/api/v1/resumes \
  -H 'content-type: application/json' \
  -d @../data/master_resume.example.json

# 2. Tailor it to a job description (returns ranked bullets + ATS score)
curl -s -X POST localhost:8000/api/v1/resumes/1/tailor \
  -H 'content-type: application/json' \
  -d '{"job_description": "Backend Engineer: Python, FastAPI, PostgreSQL, AWS, Docker."}'
```

## API surface (v1)

| Method | Path | Purpose |
| ------ | ---- | ------- |
| GET    | `/health` | Liveness check |
| POST   | `/api/v1/resumes` | Import a master resume (JSON) |
| GET    | `/api/v1/resumes/{id}` | Fetch a master resume |
| POST   | `/api/v1/resumes/{id}/tailor` | Tailored resume + ATS score |
| POST   | `/api/v1/resumes/{id}/export/markdown` | Tailor + render Markdown |
| POST   | `/api/v1/jobs/parse` | Structure a job description |
| POST   | `/api/v1/jobs/score` | ATS match score for a resume/job |
| POST   | `/api/v1/cover-letters` | Generate a cover letter |
| CRUD   | `/api/v1/applications` | Application tracker |

## ATS scoring

Weighted, deterministic, and explainable (each component is 0–100):

| Component | Weight |
| --------- | ------ |
| Skills | 30% |
| Experience | 25% |
| Projects | 20% |
| Education | 10% |
| Keywords | 10% |
| Formatting | 5% |

## AI configuration

The app runs offline by default (`AI_PROVIDER=stub`). To enable real generation:

```bash
# backend/.env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

## Tests, lint, types

```bash
cd backend
pytest            # unit + API tests (in-memory SQLite)
ruff check .      # lint
mypy app          # type-check
```

## Roadmap

- **M1 (this PR):** layered backend, master resume, ATS scoring, tailoring,
  cover-letter generation (stub/OpenAI), application tracker, tests.
- **M2:** DOCX/PDF export (templates), resume summary rewrite via LLM.
- **M3:** React dashboard (Resume / Jobs / Tracker / Analytics / Settings).
- **M4:** Future AI features — interview coach, salary predictor, LinkedIn
  optimizer, application analytics.
