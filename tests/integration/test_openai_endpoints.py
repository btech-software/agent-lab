import os
from uuid import uuid4

from fastapi.testclient import TestClient

from agent_lab.main import app


def _auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _create_agent(client: TestClient, token: str) -> str:
    headers = _auth_headers(token)

    integration_response = client.post(
        "/integrations/create",
        headers=headers,
        json={
            "api_endpoint": "https://example.com",
            "api_key": "an_invalid_key",
            "integration_type": "openai_api_v1",
        },
    )
    assert integration_response.status_code == 201, integration_response.text
    integration_id = integration_response.json()["id"]

    language_model_response = client.post(
        "/llms/create",
        headers=headers,
        json={
            "integration_id": integration_id,
            "language_model_tag": "an_invalid_tag",
        },
    )
    assert language_model_response.status_code == 201, language_model_response.text
    language_model_id = language_model_response.json()["id"]

    agent_name = f"agent-{uuid4()}"
    agent_response = client.post(
        "/agents/create",
        headers=headers,
        json={
            "language_model_id": language_model_id,
            "agent_type": "test_echo",
            "agent_name": agent_name,
        },
    )
    assert agent_response.status_code == 201, agent_response.text
    return agent_name


def _chat_payload(model: str, content: str = "hello") -> dict:
    return {
        "model": model,
        "messages": [{"role": "user", "content": content}],
    }


def test_models_are_tenant_scoped(second_user_token):
    client = TestClient(app)
    first_token = os.getenv("ACCESS_TOKEN")
    first_agent_name = _create_agent(client, first_token)
    second_agent_name = _create_agent(client, second_user_token)

    first_response = client.get("/v1/models", headers=_auth_headers(first_token))
    assert first_response.status_code == 200
    first_model_ids = [model["id"] for model in first_response.json()["data"]]
    assert first_agent_name in first_model_ids
    assert second_agent_name not in first_model_ids

    second_response = client.get("/v1/models", headers=_auth_headers(second_user_token))
    assert second_response.status_code == 200
    second_model_ids = [model["id"] for model in second_response.json()["data"]]
    assert second_agent_name in second_model_ids
    assert first_agent_name not in second_model_ids


def test_chat_completion_rejects_foreign_agent_name(second_user_token):
    client = TestClient(app)
    first_token = os.getenv("ACCESS_TOKEN")
    first_agent_name = _create_agent(client, first_token)

    response = client.post(
        "/v1/chat/completions",
        headers=_auth_headers(second_user_token),
        json=_chat_payload(first_agent_name),
    )

    assert response.status_code == 404
    error = response.json()["error"]
    assert error["code"] == "model_not_found"
    assert error["param"] == "model"


def test_chat_completion_test_echo_agent():
    client = TestClient(app)
    token = os.getenv("ACCESS_TOKEN")
    agent_name = _create_agent(client, token)

    response = client.post(
        "/v1/chat/completions",
        headers=_auth_headers(token),
        json=_chat_payload(agent_name, "hello"),
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["object"] == "chat.completion"
    assert payload["model"] == agent_name
    assert payload["choices"][0]["message"]["role"] == "assistant"
    assert payload["choices"][0]["message"]["content"] == "Echo: hello"


def test_openai_requires_bearer_token():
    client = TestClient(app)

    response = client.get("/v1/models")

    assert response.status_code == 401
