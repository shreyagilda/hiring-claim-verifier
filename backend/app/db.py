import os
from datetime import datetime

from sqlalchemy import DateTime, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from .models import Claim, Verdict

engine = create_engine(os.environ.get("DATABASE_URL", "sqlite:///local.db"))


class Base(DeclarativeBase):
    pass


class VerdictRow(Base):
    __tablename__ = "verdicts"
    id: Mapped[int] = mapped_column(primary_key=True)
    company: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(30))
    payload: Mapped[str] = mapped_column(Text)  # full verdict JSON = audit trail
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


Base.metadata.create_all(engine)


def save(claim: Claim, verdict: Verdict) -> int:
    with Session(engine) as s:
        row = VerdictRow(company=claim.company, role=claim.role,
                         status=verdict.status.value, payload=verdict.model_dump_json())
        s.add(row)
        s.commit()
        return row.id


def history(limit: int = 50) -> list[dict]:
    with Session(engine) as s:
        rows = s.scalars(select(VerdictRow).order_by(VerdictRow.id.desc()).limit(limit))
        return [{"id": r.id, "company": r.company, "role": r.role,
                 "status": r.status, "created_at": r.created_at.isoformat()} for r in rows]
