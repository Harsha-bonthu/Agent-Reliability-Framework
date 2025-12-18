# Giga Agent Reliability Starter

A FastAPI-based reference service that shows how to ship low-hallucination, measurable AI agents with lightweight guardrails, scoring, and deployability artifacts (Docker + Kubernetes).

## What this includes
- FastAPI service with `/v1/run` and `/v1/score` for response generation and scoring
- Guardrails: cosine-based hallucination detector and brevity control
- Metrics: coverage, context precision, and brevity penalty
- Mock LLM client for deterministic local testing (no external calls)
- Pytest suite for core endpoints
- Dockerfile and Kubernetes deployment/service manifests

## Quickstart (local)
1) `python -m venv .venv && .venv\Scripts\activate`
2) `pip install -r requirements.txt`
3) `.venv\Scripts\uvicorn app.main:app --host 127.0.0.1 --port 9090`
4) Open http://127.0.0.1:9090/health or http://127.0.0.1:9090/docs

## Tests
- `pytest`

## Docker
- `docker build -t giga-agent .`
- `docker run -p 8080:8080 giga-agent uvicorn app.main:app --host 0.0.0.0 --port 8080`

## Kubernetes (quick demo, adjust image name)
- `kubectl apply -f k8s/deployment.yaml`
- `kubectl apply -f k8s/service.yaml`

## Endpoints
- `GET /health` — liveness probe
- `POST /v1/run` — generate with guardrails, returns scores
- `POST /v1/score` — score an existing generated response
- `GET /v1/runs` — last N runs (in-memory)

## Notes
- The LLM client defaults to Mock (deterministic, no external calls). Switch to OpenAI by setting env vars:
  - `LLM_PROVIDER=openai` (set this to enable)
  - `OPENAI_API_KEY=<your_api_key>` (required for OpenAI)
  - `OPENAI_MODEL=gpt-4o-mini` (optional; defaults to gpt-4o-mini)
  - Example: `.venv\Scripts\uvicorn app.main:app --host 127.0.0.1 --port 9090` with env vars set.
- Default container/Kubernetes port: 8080.
- Local dev port (avoiding system blockers): 9090 or 9091.
- See [app/llm.py](app/llm.py) for LLM client implementations and [app/config.py](app/config.py) for settings.
