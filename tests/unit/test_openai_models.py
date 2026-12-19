import json
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from openai.types import Model

from agent_lab.app_factory import _builtin_router_mounts
from agent_lab.interface.api.openai.endpoints import list_models
from agent_lab.interface.api.openai.models_adapter import OpenAIModelsAdapter


class TestOpenAIModelsAdapter:
    def test_lists_language_models_as_openai_models(self):
        created_at = datetime(2024, 1, 15, 10, 30, tzinfo=timezone.utc)
        language_model = SimpleNamespace(
            id="lm-1",
            created_at=created_at,
            integration_id="int-1",
        )
        service = MagicMock()
        service.get_language_models.return_value = [language_model]
        adapter = OpenAIModelsAdapter(language_model_service=service)

        result = adapter.list_models("tenant")

        service.get_language_models.assert_called_once_with("tenant")
        payload = result.to_response()
        assert payload == {
            "object": "list",
            "data": [
                {
                    "id": "lm-1",
                    "object": "model",
                    "created": int(created_at.timestamp()),
                    "owned_by": "int-1",
                }
            ],
        }
        parsed = Model.model_validate(payload["data"][0])
        assert parsed.id == "lm-1"
        assert parsed.object == "model"
        assert parsed.owned_by == "int-1"


class TestOpenAIModelsEndpoint:
    @pytest.mark.asyncio
    async def test_lists_models_for_user_schema(self):
        adapter = MagicMock()
        adapter.list_models.return_value = MagicMock(
            to_response=MagicMock(
                return_value={
                    "object": "list",
                    "data": [
                        {
                            "id": "lm-1",
                            "object": "model",
                            "created": 1705314600,
                            "owned_by": "int-1",
                        }
                    ],
                }
            )
        )
        user = SimpleNamespace(id="user-1")

        response = await list_models(openai_models_adapter=adapter, user=user)

        assert response.status_code == 200
        assert json.loads(response.body) == {
            "object": "list",
            "data": [
                {
                    "id": "lm-1",
                    "object": "model",
                    "created": 1705314600,
                    "owned_by": "int-1",
                }
            ],
        }
        adapter.list_models.assert_called_once_with("user_1")

    @pytest.mark.asyncio
    async def test_uses_public_schema_when_user_is_none(self):
        adapter = MagicMock()
        adapter.list_models.return_value = MagicMock(
            to_response=MagicMock(return_value={"object": "list", "data": []})
        )

        response = await list_models(openai_models_adapter=adapter, user=None)

        assert response.status_code == 200
        assert json.loads(response.body) == {"object": "list", "data": []}
        adapter.list_models.assert_called_once_with("public")

    @pytest.mark.asyncio
    async def test_unexpected_error_is_openai_500(self):
        adapter = MagicMock()
        adapter.list_models.side_effect = RuntimeError("boom")

        response = await list_models(openai_models_adapter=adapter, user=None)

        assert response.status_code == 500
        payload = json.loads(response.body)
        assert payload["error"]["type"] == "server_error"
        assert payload["error"]["code"] == "internal_error"


def test_models_route_is_mounted_at_v1():
    mounts = _builtin_router_mounts()
    openai_mount = next(mount for mount in mounts if mount.prefix == "/v1")
    paths = {route.path for route in openai_mount.router.routes}
    assert "/models" in paths
    assert "/chat/completions" in paths
