from datetime import date

from .extract import fetch_text, llm_extract
from .match import similarity
from .models import Claim, Evidence, Verdict
from .rules import decide
from .search import is_official, search


def collect_evidence(claim: Claim) -> list[Evidence]:
    out: list[Evidence] = []
    for url in search(claim.company, claim.role):
        text = fetch_text(url)
        if not text:
            continue
        ext = llm_extract(text)
        out.append(Evidence(
            url=url,
            is_official=is_official(url, claim.company),
            job_title=ext.job_title,
            is_open=ext.is_open,
            posted_date=ext.posted_date,
            checked_at=date.today(),
            match_score=similarity(claim.role, ext.job_title),
            snippet=text[:300],
        ))
    return out


def verify(claim: Claim) -> Verdict:
    return decide(collect_evidence(claim))
