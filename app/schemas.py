from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"


class RunRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    context: List[str] = Field(default_factory=list)
    expected_entities: List[str] = Field(default_factory=list)


class GuardrailFinding(BaseModel):
    name: str
    passed: bool
    score: float
    details: str


class RunResponse(BaseModel):
    text: str
    guardrails: List[GuardrailFinding]
    scores: Dict[str, float]


class ScoreRequest(BaseModel):
    ground_truth: str
    generated: str
    context: List[str] = Field(default_factory=list)


class ScoreResponse(BaseModel):
    scores: Dict[str, float]
