import json
from datetime import date
from pathlib import Path

from .match import token_similarity
from .models import Evidence
from .rules import decide

DATASET = Path(__file__).resolve().parents[2] / "eval" / "dataset.json"


def load_cases() -> list[dict]:
    return json.loads(DATASET.read_text())


def run(match_min: float = 0.75) -> dict:
    cases, rows = load_cases(), []
    for c in cases:
        ev = []
        for e in c["evidence"]:
            e = dict(e)
            if e.get("job_title"):  # recompute so eval tracks the live matcher
                e["match_score"] = token_similarity(c["role"], e["job_title"])
            ev.append(Evidence(**e))
        pred = decide(ev, date.fromisoformat(c["today"]), match_min).status.value
        rows.append((c, pred))
    n = len(rows)
    non_supp = [(c, p) for c, p in rows if c["truth"] != "supported"]
    answered = [(c, p) for c, p in rows if p != "needs_review"]
    return {
        "threshold": match_min,
        "cases": n,
        "accuracy": sum(p == c["truth"] for c, p in rows) / n,
        "false_supported_rate": sum(p == "supported" for _, p in non_supp) / max(len(non_supp), 1),
        "coverage": len(answered) / n,
        "error_on_answered": sum(p != c["truth"] for c, p in answered) / max(len(answered), 1),
        "failures": [{"id": c["id"], "tag": c["tag"], "truth": c["truth"], "predicted": p}
                     for c, p in rows if p != c["truth"]],
    }


def curve() -> list[dict]:
    return [run(t) for t in (0.5, 0.6, 0.7, 0.75, 0.8, 0.9)]
