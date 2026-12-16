from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import db, evaluation
from .models import Claim, Verdict
from .pipeline import verify

app = FastAPI(title="Hiring Claim Verifier")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/verify", response_model=Verdict)
def verify_claim(claim: Claim):
    verdict = verify(claim)
    db.save(claim, verdict)
    return verdict


@app.get("/history")
def get_history():
    return db.history()


@app.get("/eval")
def eval_metrics():
    return {"current": evaluation.run(), "curve": evaluation.curve()}
