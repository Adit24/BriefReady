
from typing import Literal
from pydantic import BaseModel, Field


class Requirement(BaseModel):
    item: str = Field(description="A requirement extracted from the request")
    evidence_quote: str | None = Field(
        default=None,
        description="Exact wording copied from the original request, or null if unavailable"
    )
    explanation: str = Field(description="Why this requirement is confirmed or unclear")


class MissingDecision(BaseModel):
    item: str = Field(
        description="Information the client has not provided"
    )
    why_it_matters: str = Field(
        description="Why this information is important"
    )


class Deliverable(BaseModel):
    item: str
    evidence_quote: str | None = Field(
        default=None,
        description="Exact source wording, or null if not explicitly stated"
    )
    status: Literal["confirmed", "to_confirm"]


class ClientQuestion(BaseModel):
    question: str
    priority: Literal["high", "medium", "low"]
    reason: str


class AnalysisResult(BaseModel):
    original_request: str
    confirmed: list[Requirement]
    unclear: list[Requirement]
    missing: list[MissingDecision]
    deliverables: list[Deliverable]
    client_questions: list[ClientQuestion]
    draft_brief: str

    validation_warnings: list[str] = Field(
        default_factory=list,
        description="Consistency issues detected during validation"
    )
