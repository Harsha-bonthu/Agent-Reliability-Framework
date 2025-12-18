from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from .config import get_settings
from .evaluators import AgentEvaluator
from .guards import BrevityGuard, HallucinationGuard
from .llm import get_llm_client_from_env
from .metrics import aggregate_scores, context_precision
from .repository import RunRecord, RunStore
from .schemas import (
    GuardrailFinding,
    HealthResponse,
    RunRequest,
    RunResponse,
    ScoreRequest,
    ScoreResponse,
)

def build_app() -> FastAPI:
    settings = get_settings()
    store = RunStore()
    llm_client = get_llm_client_from_env(temperature=settings.model_temperature, max_tokens=settings.max_tokens)
    hallucination_guard = HallucinationGuard(threshold=settings.guard_threshold)
    brevity_guard = BrevityGuard()
    evaluator = AgentEvaluator()

    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.mount("/static", StaticFiles(directory="static"), name="static")

    @app.get("/")
    async def root() -> dict:
        return {
            "status": "ok",
            "message": "Giga Agent Reliability API",
            "links": {
                "health": "/health",
                "docs": "/docs",
                "run": "/v1/run",
                "score": "/v1/score",
                "runs": "/v1/runs",
            },
        }

    @app.get("/favicon.ico")
    async def favicon() -> RedirectResponse:
        return RedirectResponse(url="/static/favicon.svg")

    @app.get("/health", response_model=HealthResponse)
    async def health() -> HealthResponse:
        return HealthResponse()

    @app.post("/v1/run", response_model=RunResponse)
    async def run(request: RunRequest) -> RunResponse:
        generated = await llm_client.generate(request.prompt, request.context)
        guardrails = [
            hallucination_guard.evaluate(generated, request.context),
            brevity_guard.evaluate(generated),
        ]
        scores = evaluator.evaluate(generated, request.context, request.expected_entities)
        store.add(
            RunRecord(
                prompt=request.prompt,
                response=generated,
                context=request.context,
                scores=scores,
            )
        )
        return RunResponse(text=generated, guardrails=guardrails, scores=scores)

    @app.post("/v1/score", response_model=ScoreResponse)
    async def score(request: ScoreRequest) -> ScoreResponse:
        gt_as_context = [request.ground_truth]
        scores = {
            "precision_vs_ground_truth": context_precision(request.generated, gt_as_context),
            "context_precision": context_precision(request.generated, request.context),
        }
        return ScoreResponse(scores=scores)

    @app.get("/v1/runs", response_model=list[RunResponse])
    async def recent_runs() -> list[RunResponse]:
        responses: list[RunResponse] = []
        for record in store.recent():
            guardrails = [
                GuardrailFinding(name="log_only", passed=True, score=1.0, details="Historical record"),
            ]
            responses.append(RunResponse(text=record.response, guardrails=guardrails, scores=record.scores))
        return responses

    return app


app = build_app()
