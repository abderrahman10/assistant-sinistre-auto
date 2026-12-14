"""Tests for the /health endpoint."""

from fastapi.testclient import TestClient

from assistant_sinistre_auto.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    """GET /health returns HTTP 200 and {"status": "ok"}."""
    # TODO 1: call GET /health with `client` and store the response
    # TODO 2: assert the status code is 200
    # TODO 3: assert the JSON body is {"status": "ok"}
    ...
