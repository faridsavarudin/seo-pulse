import os
import secrets
from datetime import date

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import Metric, SessionLocal, Summary

app = FastAPI(title="seo-pulse")


def get_db():
    with SessionLocal() as db:
        yield db


def require_token(x_api_token: str = Header(default="")):
    expected = os.environ.get("API_TOKEN", "")
    if not expected or not secrets.compare_digest(x_api_token, expected):
        raise HTTPException(401, "invalid token")


class MetricIn(BaseModel):
    day: date
    source: str = Field(pattern="^(ga4|gsc)$")
    clicks: int = Field(ge=0)
    impressions: int = Field(ge=0)


class MetricOut(MetricIn):
    model_config = {"from_attributes": True}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics", response_model=list[MetricOut])
def list_metrics(db: Session = Depends(get_db)):
    q = select(Metric).order_by(Metric.day.desc(), Metric.source).limit(60)
    return db.scalars(q).all()


@app.post("/metrics", response_model=MetricOut, dependencies=[Depends(require_token)])
def upsert_metric(body: MetricIn, db: Session = Depends(get_db)):
    row = db.scalar(select(Metric).where(Metric.day == body.day, Metric.source == body.source))
    if row:
        row.clicks, row.impressions = body.clicks, body.impressions
    else:
        row = Metric(**body.model_dump())
        db.add(row)
    db.commit()
    return row


class SummaryIn(BaseModel):
    day: date
    text: str = Field(min_length=1, max_length=4000)


@app.get("/summaries/latest", response_model=SummaryIn | None)
def latest_summary(db: Session = Depends(get_db)):
    row = db.scalar(select(Summary).order_by(Summary.day.desc()).limit(1))
    return SummaryIn(day=row.day, text=row.text) if row else None


@app.post("/summaries", response_model=SummaryIn, dependencies=[Depends(require_token)])
def upsert_summary(body: SummaryIn, db: Session = Depends(get_db)):
    db.merge(Summary(day=body.day, text=body.text))
    db.commit()
    return body
