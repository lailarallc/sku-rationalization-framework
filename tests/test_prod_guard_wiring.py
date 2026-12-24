"""The prod guard sits in front of the scoring Postgres read.

`src.scoring.db.connect()` (used by run_scoring.py and scripts/calibrate.py)
targets localhost:5432 -- a `fly proxy` tunnel to production when one is open.
This test fakes a flyctl listener and asserts nothing connects.
"""

import pytest

from src.scoring import db, prod_guard


def test_connect_refuses_fly_tunnel(monkeypatch, tmp_path):
    monkeypatch.delenv("ALLOW_PROD_DB", raising=False)
    monkeypatch.setenv("POSTGRES_USER", "unused")
    monkeypatch.setenv("POSTGRES_PASSWORD", "unused")
    monkeypatch.setattr(prod_guard, "_listener", lambda port: "flyctl")
    monkeypatch.setattr(db.psycopg2, "connect", lambda *a, **kw: pytest.fail("connected"))
    with pytest.raises(prod_guard.ProdDatabaseError):
        db.connect(tmp_path / "missing.env")


def test_user_comes_from_the_env_file(monkeypatch, tmp_path):
    # setenv then delenv, so monkeypatch also undoes what load_env() writes.
    for var in ("POSTGRES_USER", "POSTGRES_PASSWORD"):
        monkeypatch.setenv(var, "")
        monkeypatch.delenv(var)
    env = tmp_path / ".env"
    env.write_text("POSTGRES_USER=some_reader\nPOSTGRES_PASSWORD=unused\n")
    seen = {}
    monkeypatch.setattr(prod_guard, "check", lambda **kw: None)
    monkeypatch.setattr(db.psycopg2, "connect", lambda **kw: seen.update(kw))
    db.connect(env)
    assert seen["user"] == "some_reader"


def test_no_user_stops_before_connecting(monkeypatch, tmp_path):
    monkeypatch.delenv("POSTGRES_USER", raising=False)
    monkeypatch.setenv("POSTGRES_PASSWORD", "unused")
    monkeypatch.setattr(db.psycopg2, "connect", lambda **kw: pytest.fail("connected"))
    with pytest.raises(SystemExit, match="POSTGRES_USER"):
        db.connect(tmp_path / "missing.env")
