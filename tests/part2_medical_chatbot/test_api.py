"""Tests for the HTTP edge: request validation and the one error envelope."""

import logging

import pytest
from fastapi.testclient import TestClient

from part2_medical_chatbot.api import app
from part2_medical_chatbot.chat import router
from part2_medical_chatbot.errors import ModelUnavailableError

client = TestClient(app)


def test_history_ending_with_the_assistant_is_rejected_in_the_envelope():
    response = client.post("/chat", json={"history": [{"role": "assistant", "content": "hi"}]})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "InvalidRequest"


def test_hmo_outside_the_three_funds_is_rejected():
    response = client.post(
        "/chat",
        json={"profile": {"hmo_name": "לאומית"}, "history": [{"role": "user", "content": "hi"}]},
    )

    assert response.status_code == 422
    assert "hmo_name" in response.json()["error"]["message"]


def test_unreachable_model_returns_503_in_the_envelope(monkeypatch: pytest.MonkeyPatch):
    async def unreachable(request):
        raise ModelUnavailableError("The language model could not be reached.")

    monkeypatch.setattr(router, "answer", unreachable)

    response = client.post("/chat", json={"history": [{"role": "user", "content": "hi"}]})

    assert response.status_code == 503
    assert response.json() == {
        "error": {
            "code": "ModelUnavailableError",
            "message": "The language model could not be reached.",
        }
    }


def test_every_response_carries_the_request_id_it_was_logged_with():
    response = client.get("/health", headers={"X-Request-ID": "turn-42"})

    assert response.headers["X-Request-ID"] == "turn-42"


def test_crashed_request_is_logged_and_returns_the_envelope(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
):
    async def crash(request):
        raise RuntimeError("bug")

    monkeypatch.setattr(router, "answer", crash)
    crashing_client = TestClient(app, raise_server_exceptions=False)

    with caplog.at_level(logging.INFO, logger="chatbot"):
        response = crashing_client.post(
            "/chat", json={"history": [{"role": "user", "content": "hi"}]}
        )

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "Unexpected"
    assert any("path=/chat status=500" in record.getMessage() for record in caplog.records)
