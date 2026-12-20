import json
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from openai.types import Model as OpenAISDKModel

from agent_lab.app_factory import _builtin_router_mounts
from agent_lab.domain.exceptions.base import RateLimitExceededError
from agent_lab.interface.api.openai.endpoints import list_models
from agent_lab.interface.api.openai.models_adapter import OpenAIModelsAdapter
from agent_lab.interface.api.openai.schema import OpenAIModel, OpenAIModelList


class TestOpenAIModelsAdapter:
    def test_lists_agents_as_openai_models(self):
        created_at = datetime(2024, 1, 15, 10, 30, 0)
        service = MagicMock()
        service.get_agents.return_value = [
            SimpleNamespace(
                id="agent-id-1", agent_name="agent-one", created_at=created_at
            )
        ]
        result = OpenAIModelsAdapter(agent_service=service).list_models("tenant")
        assert result.model_dump() == {
            "object": "list",
            "data": [
                {
                    "id": "agent-one",
                    "object": "model",
                    "created": int(created_at.timestamp()),
                    "owned_by": "agent-lab",
                }
            ],
        }
        service.get_agents.assert_called_once_with("tenant")


class TestOpenAIModelsEndpoint:
    @pytest.mark.asyncio
    async def test_lists_models_for_user_schema(self):
        adapter = MagicMock()
        adapter.list_models.return_value = OpenAIModelList(
            data=[OpenAIModel(id="agent-one", created=1700000000)]
        )

        limiter = MagicMock()
        response = await list_models(
            openai_models_adapter=adapter,
            openai_rate_limiter=limiter,
            user=SimpleNamespace(id="user-1"),
        )

        assert response.status_code == 200
        payload = json.loads(response.body)
        assert payload == {
            "object": "list",
            "data": [
                {
                    "id": "agent-one",
                    "object": "model",
                    "created": 1700000000,
                    "owned_by": "agent-lab",
                }
            ],
        }
        parsed = OpenAISDKModel.model_validate(payload["data"][0])
        assert parsed.id == "agent-one"
        assert parsed.object == "model"
        assert parsed.owned_by == "agent-lab"
        adapter.list_models.assert_called_once_with("user_1")
        limiter.check.assert_called_once_with("user_1", "models")

    @pytest.mark.asyncio
    async def test_uses_public_schema_when_user_is_none(self):
        adapter = MagicMock()
        adapter.list_models.return_value = OpenAIModelList(data=[])

        response = await list_models(
            openai_models_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )

        assert response.status_code == 200
        assert json.loads(response.body) == {"object": "list", "data": []}
        adapter.list_models.assert_called_once_with("public")

    @pytest.mark.asyncio
    async def test_unexpected_error_is_openai_500(self):
        adapter = MagicMock()
        adapter.list_models.side_effect = RuntimeError("unexpected")

        response = await list_models(
            openai_models_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )

        assert response.status_code == 500
        payload = json.loads(response.body)
        assert payload["error"]["type"] == "server_error"
        assert payload["error"]["code"] == "internal_error"


@pytest.mark.asyncio
async def test_rate_limit_check_uses_schema_and_429_uses_openai_envelope():
    adapter = MagicMock()
    limiter = MagicMock()
    limiter.check.side_effect = RateLimitExceededError()

    response = await list_models(
        openai_models_adapter=adapter,
        openai_rate_limiter=limiter,
        user=SimpleNamespace(id="user-1"),
    )

    limiter.check.assert_called_once_with("user_1", "models")
    adapter.list_models.assert_not_called()
    assert response.status_code == 429
    payload = json.loads(response.body)
    assert payload["error"]["type"] == "rate_limit_error"
    assert payload["error"]["code"] == "rate_limit_exceeded"


def test_models_route_is_mounted_at_v1():
    mounts = _builtin_router_mounts()
    openai_mount = next(mount for mount in mounts if mount.prefix == "/v1")
    paths = {route.path for route in openai_mount.router.routes}
    assert "/models" in paths
    assert "/chat/completions" in paths
