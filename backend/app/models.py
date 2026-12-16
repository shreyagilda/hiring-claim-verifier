from datetime import date
from enum import Enum
from pydantic import BaseModel


class Status(str, Enum):
    SUPPORTED = "supported"
    CONTRADICTED = "contradicted"
    NEEDS_REVIEW = "needs_review"


class Claim(BaseModel):
    company: str
    role: str
    source: str = "unknown"


class Extraction(BaseModel):
    """Facts the LLM is allowed to extract. It never decides the status."""
    job_title: str | None = None
    is_open: bool | None = None      # None = page doesn't say
    posted_date: date | None = None
    reason: str = ""


class Evidence(BaseModel):
    url: str
    is_official: bool
    job_title: str | None = None
    is_open: bool | None = None
    posted_date: date | None = None
    checked_at: date
    match_score: float = 0.0
    snippet: str = ""


class Verdict(BaseModel):
    status: Status
    reasons: list[str]
    flags: list[str] = []
    evidence: list[Evidence] = []
