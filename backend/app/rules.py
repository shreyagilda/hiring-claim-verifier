"""Deterministic rules engine. The LLM never decides the status; this does.

Design principle: a wrong "supported" is the worst error, so every
ambiguous case falls through to NEEDS_REVIEW.
"""
from datetime import date

from .models import Evidence, Status, Verdict

MATCH_MIN = 0.75           # min title similarity to count as the same role
MAX_EVIDENCE_AGE_DAYS = 30  # older evidence expires
GHOST_AGE_DAYS = 90         # open postings older than this look like ghost jobs


def decide(
    evidence: list[Evidence],
    today: date | None = None,
    match_min: float = MATCH_MIN,
) -> Verdict:
    today = today or date.today()
    flags: list[str] = []
    fresh: list[Evidence] = []

    for e in evidence:
        if (today - e.checked_at).days > MAX_EVIDENCE_AGE_DAYS:
            if "expired_evidence" not in flags:
                flags.append("expired_evidence")
            continue
        fresh.append(e)

    official = [e for e in fresh if e.is_official and e.match_score >= match_min]
    open_ = [e for e in official if e.is_open is True]
    closed = [e for e in official if e.is_open is False]

    def out(status: Status, *reasons: str) -> Verdict:
        return Verdict(status=status, reasons=list(reasons), flags=flags, evidence=evidence)

    if open_ and closed:
        flags.append("conflicting_official_sources")
        return out(Status.NEEDS_REVIEW, "Official sources disagree (one open, one closed).")

    if closed:
        return out(Status.CONTRADICTED, f"Official page marks the vacancy closed: {closed[0].url}")

    if open_:
        best = open_[0]
        if best.posted_date is None:
            flags.append("undated_posting")
        elif (today - best.posted_date).days > GHOST_AGE_DAYS:
            flags.append("possible_ghost_job")
            return out(
                Status.NEEDS_REVIEW,
                f"Open posting is {(today - best.posted_date).days} days old; may be a ghost job.",
            )
        return out(Status.SUPPORTED, f"Official page lists a matching open vacancy: {best.url}")

    if any(not e.is_official for e in fresh):
        flags.append("third_party_only")
        return out(Status.NEEDS_REVIEW, "Only third-party listings found; no official corroboration.")

    return out(Status.NEEDS_REVIEW, "No usable evidence found.")
