from types import SimpleNamespace
from unittest.mock import AsyncMock

from fastapi.testclient import TestClient
import pytest

from fragaria import main


@pytest.fixture
def api(monkeypatch):
    result = {
        "result": "The plain answer.",
        "all_results": {"method": "The plain answer."},
        "scores": {"method": 8.0},
        "problem_type": "test problem",
    }
    core = SimpleNamespace(parallel_cot_reasoning=AsyncMock(return_value=result))
    monkeypatch.setattr(main, "fragaria_core", core)
    with TestClient(main.app) as client:
        yield client, core, result


@pytest.mark.parametrize("model", ["fragaria-dev", "faragia-dev"])
def test_supported_models_return_plain_answer_and_breakdown(api, model):
    client, core, result = api
    response = client.post("/v1/chat/completions", json={
        "model": model,
        "messages": [
            {"role": "system", "content": "Be concise."},
            {"role": "user", "content": "A test question."},
        ],
    })
    assert response.status_code == 200
    body = response.json()
    assert body["model"] == model
    assert body["choices"][0]["message"] == {
        "role": "assistant", "content": "The plain answer."
    }
    assert body["fragaria"] == result
    assert "usage" not in body
    core.parallel_cot_reasoning.assert_awaited_once_with(
        "A test question.",
        "Be concise.\n\nConversation history:\nUser: A test question.",
    )


def test_unknown_model_is_rejected_without_running_analysis(api):
    client, core, _ = api
    response = client.post("/v1/chat/completions", json={
        "model": "unknown", "messages": [{"role": "user", "content": "Test"}],
    })
    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported model"
    core.parallel_cot_reasoning.assert_not_awaited()


def test_models_endpoint_lists_canonical_name_and_legacy_alias(api):
    client, _, _ = api
    response = client.get("/v1/models")
    assert response.status_code == 200
    body = response.json()
    assert body["object"] == "list"
    assert [model["id"] for model in body["data"]] == ["fragaria-dev", "faragia-dev"]
    assert all(model["object"] == "model" for model in body["data"])


def test_unconfigured_core_still_returns_configuration_error(api, monkeypatch):
    client, _, _ = api
    monkeypatch.setattr(main, "fragaria_core", None)
    response = client.post("/v1/chat/completions", json={
        "model": "fragaria-dev", "messages": [{"role": "user", "content": "Test"}],
    })
    assert response.status_code == 500
    assert "not initialized" in response.json()["detail"]
