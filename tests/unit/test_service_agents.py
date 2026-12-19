from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from agent_lab.domain.models import Agent, LanguageModel
from agent_lab.domain.repositories.agents import AgentNameConflictError
from agent_lab.domain.repositories.language_models import LanguageModelNotFoundError
from agent_lab.interface.api.agents.schema import (
    AgentCreateRequest,
    AgentUpdateRequest,
)
from agent_lab.services.agent_types.test_echo.test_echo_agent import (  # noqa: F401
    TestEchoAgent as _TestEchoAgent,
)
from agent_lab.services.agents import AgentService


@pytest.fixture
def agent_service():
    agent_repo = MagicMock()
    agent_repo.exists_by_name.return_value = False
    agent_setting_service = MagicMock()
    language_model_service = MagicMock()
    service = AgentService(
        agent_repository=agent_repo,
        agent_setting_service=agent_setting_service,
        language_model_service=language_model_service,
    )
    return service, agent_repo, agent_setting_service, language_model_service


class TestAgentService:
    def test_get_agents(self, agent_service):
        service, repo, _, _ = agent_service
        expected = [MagicMock(spec=Agent)]
        repo.get_all.return_value = expected

        result = service.get_agents(schema="test")

        assert result == expected
        repo.get_all.assert_called_once_with("test")

    def test_get_agent_by_id(self, agent_service):
        service, repo, _, _ = agent_service
        agent = MagicMock(spec=Agent)
        repo.get_by_id.return_value = agent

        result = service.get_agent_by_id(agent_id="agent-1", schema="test")

        assert result == agent
        repo.get_by_id.assert_called_once_with("agent-1", "test")

    def test_get_agent_by_name(self, agent_service):
        service, repo, _, _ = agent_service
        agent = MagicMock(spec=Agent)
        repo.get_by_name.return_value = agent

        result = service.get_agent_by_name("name", "schema")

        assert result is agent
        repo.get_by_name.assert_called_once_with("name", "schema")

    def test_create_agent(self, agent_service):
        service, repo, _, lm_service = agent_service
        lm = MagicMock(spec=LanguageModel)
        lm.id = "lm-1"
        lm_service.get_language_model_by_id.return_value = lm
        agent = MagicMock(spec=Agent)
        repo.add.return_value = agent

        result = service.create_agent(
            agent_name="Test",
            agent_type="echo",
            language_model_id="lm-1",
            schema="test",
        )

        assert result == agent
        lm_service.get_language_model_by_id.assert_called_once_with("lm-1", "test")
        repo.add.assert_called_once_with(
            agent_name="Test",
            agent_type="echo",
            language_model_id="lm-1",
            schema="test",
        )

    def test_create_agent_duplicate_name_raises_conflict(self, agent_service):
        service, repo, _, lm_service = agent_service
        repo.exists_by_name.return_value = True

        with pytest.raises(AgentNameConflictError) as error:
            service.create_agent(agent_name="Test", agent_type="echo", schema="test")

        assert error.value.status_code == 409
        repo.exists_by_name.assert_called_once_with("Test", "test")
        repo.add.assert_not_called()
        lm_service.get_language_model_by_id.assert_not_called()

    def test_create_agent_without_language_model(self, agent_service):
        service, repo, _, lm_service = agent_service
        agent = MagicMock(spec=Agent)
        repo.add.return_value = agent

        result = service.create_agent(
            agent_name="Test",
            agent_type="echo",
            schema="test",
        )

        assert result == agent
        lm_service.get_language_model_by_id.assert_not_called()
        repo.add.assert_called_once_with(
            agent_name="Test",
            agent_type="echo",
            language_model_id=None,
            schema="test",
        )

    def test_create_agent_invalid_language_model(self, agent_service):
        service, repo, _, lm_service = agent_service
        lm_service.get_language_model_by_id.side_effect = LanguageModelNotFoundError(
            "bad-lm"
        )

        with pytest.raises(LanguageModelNotFoundError):
            service.create_agent(
                agent_name="Test",
                agent_type="echo",
                language_model_id="bad-lm",
                schema="test",
            )

        repo.add.assert_not_called()

    def test_delete_agent_by_id(self, agent_service):
        service, repo, _, _ = agent_service

        service.delete_agent_by_id(agent_id="agent-1", schema="test")

        repo.delete_by_id.assert_called_once_with("agent-1", "test")

    def test_update_agent(self, agent_service):
        service, repo, _, lm_service = agent_service
        lm = MagicMock(spec=LanguageModel)
        lm.id = "lm-2"
        lm_service.get_language_model_by_id.return_value = lm
        updated_agent = MagicMock(spec=Agent)
        repo.update_agent.return_value = updated_agent

        result = service.update_agent(
            agent_id="agent-1",
            agent_name="Updated",
            language_model_id="lm-2",
            schema="test",
            agent_summary="summary",
        )

        assert result == updated_agent
        lm_service.get_language_model_by_id.assert_called_once_with("lm-2", "test")
        repo.update_agent.assert_called_once_with(
            agent_id="agent-1",
            agent_name="Updated",
            language_model_id="lm-2",
            agent_summary="summary",
            schema="test",
        )

    def test_update_agent_duplicate_name_raises_conflict(self, agent_service):
        service, repo, _, lm_service = agent_service
        repo.get_by_id.return_value = MagicMock(spec=Agent)
        repo.exists_by_name.return_value = True

        with pytest.raises(AgentNameConflictError) as error:
            service.update_agent(
                agent_id="agent-1",
                agent_name="Updated",
                schema="test",
            )

        assert error.value.status_code == 409
        repo.get_by_id.assert_called_once_with("agent-1", "test")
        repo.exists_by_name.assert_called_once_with(
            "Updated", "test", exclude_agent_id="agent-1"
        )
        repo.update_agent.assert_not_called()
        lm_service.get_language_model_by_id.assert_not_called()

    def test_update_agent_without_language_model(self, agent_service):
        service, repo, _, lm_service = agent_service
        updated_agent = MagicMock(spec=Agent)
        repo.update_agent.return_value = updated_agent

        result = service.update_agent(
            agent_id="agent-1",
            agent_name="Updated",
            schema="test",
            agent_summary="summary",
        )

        assert result == updated_agent
        lm_service.get_language_model_by_id.assert_not_called()
        repo.update_agent.assert_called_once_with(
            agent_id="agent-1",
            agent_name="Updated",
            language_model_id=None,
            agent_summary="summary",
            schema="test",
        )

    def test_update_agent_invalid_language_model(self, agent_service):
        service, repo, _, lm_service = agent_service
        lm_service.get_language_model_by_id.side_effect = LanguageModelNotFoundError(
            "bad-lm"
        )

        with pytest.raises(LanguageModelNotFoundError):
            service.update_agent(
                agent_id="agent-1",
                agent_name="Updated",
                language_model_id="bad-lm",
                schema="test",
            )

        repo.update_agent.assert_not_called()

    def test_agent_name_max_length(self):
        with pytest.raises(ValidationError):
            AgentCreateRequest(agent_name="a" * 256, agent_type="test_echo")
        assert (
            AgentCreateRequest(agent_name="a" * 255, agent_type="test_echo")
        ).agent_name == "a" * 255
        with pytest.raises(ValidationError):
            AgentUpdateRequest(agent_id="x", agent_name="a" * 256)
        assert AgentUpdateRequest(agent_id="x", agent_name="a" * 255)


class TestTaskUpdatesWebsocketAuthorization:
    def _websocket(self, user_id):
        from unittest.mock import AsyncMock

        from agent_lab.infrastructure.auth.schema import User

        websocket = MagicMock()
        websocket.scope = {"user": User(id=user_id, email="a@b.c", username="a")}
        websocket.accept = AsyncMock()
        websocket.close = AsyncMock()
        return websocket

    @pytest.mark.asyncio
    async def test_foreign_agent_is_rejected_before_streaming(self):
        from fastapi import status

        from agent_lab.domain.repositories.agents import AgentNotFoundError
        from agent_lab.interface.api.agents.endpoints import task_updates_endpoint

        websocket = self._websocket("id_tenant-a")
        agent_service = MagicMock()
        agent_service.get_agent_by_id.side_effect = AgentNotFoundError("agent-b")
        task_notification_service = MagicMock()

        await task_updates_endpoint(
            websocket=websocket,
            agent_id="agent-b",
            task_notification_service=task_notification_service,
            agent_service=agent_service,
        )

        agent_service.get_agent_by_id.assert_called_once_with("agent-b", "id_tenant_a")
        websocket.accept.assert_not_called()
        websocket.close.assert_awaited_once_with(code=status.WS_1008_POLICY_VIOLATION)
        task_notification_service.subscribe.assert_not_called()
