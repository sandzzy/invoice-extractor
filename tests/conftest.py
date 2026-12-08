import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """A fresh empty database per test, offline extractor, today pinned to 2026-12-07."""
    monkeypatch.setenv("INVOICE_DB", str(tmp_path / "test.db"))
    monkeypatch.setenv("EXTRACTOR", "offline")
    monkeypatch.setenv("INVOICE_TODAY", "2026-12-07")
    from app.main import app
    with TestClient(app) as c:   # `with` runs the startup that creates the table
        yield c
