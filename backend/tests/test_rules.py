from datetime import date, timedelta

from app.models import Evidence, Status
from app.rules import decide
from app.match import token_similarity

TODAY = date(2026, 12, 15)


def ev(**kw):
    base = dict(url="https://alpha.com/jobs/1", is_official=True, is_open=True,
                checked_at=TODAY, match_score=0.9, posted_date=TODAY - timedelta(days=10))
    base.update(kw)
    return Evidence(**base)


def test_official_open_is_supported():
    assert decide([ev()], TODAY).status == Status.SUPPORTED


def test_official_closed_is_contradicted():
    assert decide([ev(is_open=False)], TODAY).status == Status.CONTRADICTED


def test_third_party_only_needs_review():
    assert decide([ev(is_official=False)], TODAY).status == Status.NEEDS_REVIEW


def test_low_title_match_not_supported():
    assert decide([ev(match_score=0.4)], TODAY).status == Status.NEEDS_REVIEW


def test_expired_evidence_downgraded():
    old = ev(checked_at=TODAY - timedelta(days=60))
    v = decide([old], TODAY)
    assert v.status == Status.NEEDS_REVIEW and "expired_evidence" in v.flags


def test_ghost_job_flagged():
    old_post = ev(posted_date=TODAY - timedelta(days=200))
    v = decide([old_post], TODAY)
    assert v.status == Status.NEEDS_REVIEW and "possible_ghost_job" in v.flags


def test_conflicting_official_sources():
    v = decide([ev(), ev(is_open=False, url="https://alpha.com/jobs/2")], TODAY)
    assert v.status == Status.NEEDS_REVIEW


def test_title_similarity():
    assert token_similarity("SAP Consultant", "SAP FICO Consultant") == 1.0
    assert token_similarity("SAP Consultant", "Senior Java Developer") == 0.0


def test_role_changing_word_is_penalised():
    assert token_similarity("SAP Consultant", "SAP Security Consultant") < 0.75
    assert token_similarity("SAP Consultant", "SAP Basis Administrator") < 0.5
    assert token_similarity("SAP Consultant", "SAP FICO Consultant") == 1.0
