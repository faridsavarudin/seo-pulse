import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["API_TOKEN"] = "t"

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app import db  # noqa: E402

db.engine.dispose()
db.engine = db.create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
db.SessionLocal.configure(bind=db.engine)
db.Base.metadata.create_all(db.engine)

from app.main import app  # noqa: E402

c = TestClient(app)
row = {"day": "2026-12-01", "source": "gsc", "clicks": 5, "impressions": 100}


def test_health():
    assert c.get("/health").json() == {"status": "ok"}


def test_post_requires_token():
    assert c.post("/metrics", json=row).status_code == 401


def test_upsert_is_idempotent():
    h = {"x-api-token": "t"}
    assert c.post("/metrics", json=row, headers=h).status_code == 200
    assert c.post("/metrics", json={**row, "clicks": 9}, headers=h).status_code == 200
    rows = c.get("/metrics").json()
    assert len(rows) == 1 and rows[0]["clicks"] == 9


def test_rejects_bad_source():
    r = c.post("/metrics", json={**row, "source": "x"}, headers={"x-api-token": "t"})
    assert r.status_code == 422


def test_summary_roundtrip():
    h = {"x-api-token": "t"}
    assert c.get("/summaries/latest").json() is None
    c.post("/summaries", json={"day": "2026-12-01", "text": "a"}, headers=h)
    c.post("/summaries", json={"day": "2026-12-01", "text": "b"}, headers=h)
    assert c.get("/summaries/latest").json()["text"] == "b"
