from unittest.mock import MagicMock

import anthropic
import httpx
import openai
import pytest

from agent_lab.domain.exceptions.base import (
    ConfigurationError,
    InvalidFieldError,
    LanguageModelProviderError,
)
from agent_lab.domain.models import Agent, Message
from agent_lab.domain.repositories.agents import AgentNotFoundError
from agent_lab.domain.repositories.attachments import AttachmentNotFoundError
from agent_lab.interface.api.messages.schema import MessageExpanded
from agent_lab.services.agent_types.base import run_agent
from agent_lab.services.messages import MessageService


@pytest.fixture
def message_service():
    repo = MagicMock()
    agent_service = MagicMock()
    attachment_service = MagicMock()
    service = MessageService(
        message_repository=repo,
        agent_service=agent_service,
        attachment_service=attachment_service,
    )
    return service, repo, agent_service, attachment_service


class TestMessageService:
    def test_get_messages(self, message_service):
        service, repo, agent_service, _ = message_service
        agent = MagicMock(spec=Agent)
        agent.id = "agent-1"
        agent_service.get_agent_by_id.return_value = agent
        expected = [MagicMock(spec=Message)]
        repo.get_all.return_value = expected

        result = service.get_messages(agent_id="agent-1", schema="test")

        assert result == expected
        agent_service.get_agent_by_id.assert_called_once_with("agent-1", "test")
        repo.get_all.assert_called_once_with("agent-1", "test")

    def test_get_message_by_id(self, message_service):
        service, repo, _, _ = message_service
        message = MagicMock(spec=Message)
        repo.get_by_id.return_value = message

        result = service.get_message_by_id(message_id="msg-1", schema="test")

        assert result == message
        repo.get_by_id.assert_called_once_with("msg-1", "test")

    def test_create_message_rejects_unknown_attachment(self, message_service):
        service, repo, agent_service, attachment_service = message_service
        agent_service.get_agent_by_id.return_value = MagicMock(spec=Agent)
        attachment_service.get_attachment_by_id.side_effect = AttachmentNotFoundError(
            "x"
        )

        with pytest.raises(InvalidFieldError) as exc_info:
            service.create_message(
                message_role="human",
                message_content="hi",
                agent_id="agent-1",
                schema="test",
                attachment_id="x",
            )

        assert exc_info.value.status_code == 400
        assert "attachment_id" in exc_info.value.detail
        repo.add.assert_not_called()

    def test_create_message(self, message_service):
        service, repo, agent_service, _ = message_service
        agent = MagicMock(spec=Agent)
        agent_service.get_agent_by_id.return_value = agent
        message = MagicMock(spec=Message)
        repo.add.return_value = message

        result = service.create_message(
            message_role="human",
            message_content="Hello",
            agent_id="agent-1",
            schema="test",
        )

        assert result == message
        agent_service.get_agent_by_id.assert_called_once_with("agent-1", "test")
        repo.add.assert_called_once_with(
            message_role="human",
            message_content="Hello",
            agent_id="agent-1",
            schema="test",
            response_data=None,
            attachment_id=None,
            replies_to=None,
        )

    def test_create_message_with_optional_fields(self, message_service):
        service, repo, agent_service, _ = message_service
        agent = MagicMock(spec=Agent)
        agent_service.get_agent_by_id.return_value = agent
        parent = MagicMock(spec=Message)
        message = MagicMock(spec=Message)
        repo.add.return_value = message

        result = service.create_message(
            message_role="assistant",
            message_content="Reply",
            agent_id="agent-1",
            schema="test",
            response_data={"key": "value"},
            attachment_id="att-1",
            replies_to=parent,
        )

        assert result == message
        repo.add.assert_called_once_with(
            message_role="assistant",
            message_content="Reply",
            agent_id="agent-1",
            schema="test",
            response_data={"key": "value"},
            attachment_id="att-1",
            replies_to=parent,
        )

    def test_create_message_agent_not_found(self, message_service):
        service, repo, agent_service, _ = message_service
        agent_service.get_agent_by_id.side_effect = AgentNotFoundError("agent-1")

        with pytest.raises(InvalidFieldError) as exc_info:
            service.create_message(
                message_role="human",
                message_content="Hello",
                agent_id="agent-1",
                schema="test",
            )

        assert exc_info.value.status_code == 400
        repo.add.assert_not_called()

    def test_delete_message_by_id_no_reply(self, message_service):
        service, repo, _, _ = message_service
        message = MagicMock(spec=Message)
        message.replies_to = None
        repo.get_by_id.return_value = message

        service.delete_message_by_id(message_id="msg-1", schema="test")

        repo.delete_by_id.assert_called_once_with("msg-1", "test")

    def test_delete_message_by_id_with_reply(self, message_service):
        service, repo, _, _ = message_service
        message = MagicMock(spec=Message)
        message.replies_to = "reply-msg-id"
        repo.get_by_id.return_value = message

        service.delete_message_by_id(message_id="msg-1", schema="test")

        assert repo.delete_by_id.call_count == 2
        repo.delete_by_id.assert_any_call("reply-msg-id", "test")
        repo.delete_by_id.assert_any_call("msg-1", "test")


class TestPostMessageEndpoint:
    @pytest.mark.asyncio
    async def test_agent_runs_off_the_event_loop(self):
        import threading

        from agent_lab.interface.api.messages.endpoints import post_message
        from agent_lab.interface.api.messages.schema import MessageRequest

        agent_service = MagicMock()
        agent_registry = MagicMock()
        message_service = MagicMock()
        threads = []

        def process_message(*_args):
            threads.append(threading.current_thread())
            return MagicMock(message_content="ok", response_data=None, agent_id="a1")

        agent_registry.get_agent.return_value.process_message.side_effect = (
            process_message
        )
        message_service.create_message.side_effect = [
            MagicMock(spec=Message),
            Message(
                id="m2",
                is_active=True,
                created_at="2026-01-01T00:00:00",
                message_role="assistant",
                message_content="ok",
                agent_id="a1",
            ),
        ]

        await post_message(
            message_data=MessageRequest(
                agent_id="a1", message_role="human", message_content="hi"
            ),
            agent_service=agent_service,
            agent_registry=agent_registry,
            message_service=message_service,
            user=None,
        )

        assert threads
        assert threads[0] is not threading.current_thread()

    @pytest.mark.asyncio
    async def test_post_message_agent_failure_deletes_human_message(self):
        from unittest.mock import AsyncMock, patch

        from agent_lab.interface.api.messages.endpoints import post_message
        from agent_lab.interface.api.messages.schema import MessageRequest

        agent_service = MagicMock()
        agent_registry = MagicMock()
        message_service = MagicMock()
        human = MagicMock(id="m1")
        message_service.create_message.return_value = human
        error = LanguageModelProviderError("down")

        with patch(
            "agent_lab.interface.api.messages.endpoints.run_agent",
            new=AsyncMock(side_effect=error),
        ):
            with pytest.raises(LanguageModelProviderError) as exc_info:
                await post_message(
                    message_data=MessageRequest(
                        agent_id="a1", message_role="human", message_content="hi"
                    ),
                    agent_service=agent_service,
                    agent_registry=agent_registry,
                    message_service=message_service,
                    user=None,
                )

        assert exc_info.value is error
        message_service.delete_message_by_id.assert_called_once_with(human.id, "public")
        assert message_service.create_message.call_count == 1

    @pytest.mark.asyncio
    async def test_post_message_rollback_failure_keeps_provider_error(self):
        from unittest.mock import AsyncMock, patch

        from agent_lab.interface.api.messages.endpoints import post_message
        from agent_lab.interface.api.messages.schema import MessageRequest

        message_service = MagicMock()
        message_service.create_message.return_value = MagicMock(id="m1")
        message_service.delete_message_by_id.side_effect = RuntimeError("db")
        error = LanguageModelProviderError("down")

        with patch(
            "agent_lab.interface.api.messages.endpoints.run_agent",
            new=AsyncMock(side_effect=error),
        ):
            with pytest.raises(LanguageModelProviderError) as exc_info:
                await post_message(
                    message_data=MessageRequest(
                        agent_id="a1", message_role="human", message_content="hi"
                    ),
                    agent_service=MagicMock(),
                    agent_registry=MagicMock(),
                    message_service=message_service,
                    user=None,
                )

        assert exc_info.value is error


class TestAgentRunLimiter:
    @pytest.mark.asyncio
    async def test_agent_runs_do_not_borrow_default_threadpool_tokens(self):
        import anyio.to_thread

        from agent_lab.services.agent_types.base import AGENT_RUN_LIMITER, run_agent

        seen = {}
        default_limiter = anyio.to_thread.current_default_thread_limiter()

        def process_message(message, schema):
            seen["default_borrowed"] = default_limiter.borrowed_tokens
            seen["agent_borrowed"] = AGENT_RUN_LIMITER.borrowed_tokens
            return f"{message}@{schema}"

        agent = MagicMock()
        agent.process_message.side_effect = process_message

        assert await run_agent(agent, "hi", "test") == "hi@test"
        assert seen == {"default_borrowed": 0, "agent_borrowed": 1}

    def test_capacity_stays_below_checkpointer_pool(self):
        from agent_lab.services.agent_types.base import AGENT_RUN_LIMITER

        assert AGENT_RUN_LIMITER.total_tokens < 20


class TestRunAgentProviderErrors:
    @staticmethod
    def _request():
        return httpx.Request("POST", "http://provider.test/v1/chat")

    @staticmethod
    def _agent(error):
        agent = MagicMock()
        agent.process_message.side_effect = error
        return agent

    @pytest.mark.asyncio
    async def test_status_error_becomes_502(self):
        error = openai.BadRequestError(
            "400 Bad Request",
            response=httpx.Response(400, request=self._request()),
            body={"error": {"message": "response_format not supported"}},
        )

        agent = self._agent(error)
        with pytest.raises(LanguageModelProviderError) as info:
            await run_agent(agent, "hi", "test")

        assert info.value.status_code == 502
        assert (
            info.value.detail
            == "Language model provider error (400): response_format not supported"
        )

    @pytest.mark.asyncio
    async def test_connection_error_becomes_502(self):
        error = openai.APIConnectionError(request=self._request())

        agent = self._agent(error)
        with pytest.raises(LanguageModelProviderError) as info:
            await run_agent(agent, "hi", "test")

        assert info.value.status_code == 502
        assert info.value.detail.startswith("Language model provider error: ")

    @pytest.mark.asyncio
    async def test_timeout_becomes_504(self):
        error = openai.APITimeoutError(request=self._request())

        agent = self._agent(error)
        with pytest.raises(LanguageModelProviderError) as info:
            await run_agent(agent, "hi", "test")

        assert info.value.status_code == 504

    @pytest.mark.asyncio
    async def test_anthropic_status_error_becomes_502(self):
        error = anthropic.RateLimitError(
            "429 Too Many Requests",
            response=httpx.Response(429, request=self._request()),
            body={"error": {"message": "rate limited"}},
        )

        agent = self._agent(error)
        with pytest.raises(LanguageModelProviderError) as info:
            await run_agent(agent, "hi", "test")

        assert info.value.status_code == 502
        assert "(429)" in info.value.detail
        assert info.value.detail.endswith("rate limited")

    @pytest.mark.asyncio
    async def test_anthropic_timeout_becomes_504(self):
        error = anthropic.APITimeoutError(request=self._request())

        agent = self._agent(error)
        with pytest.raises(LanguageModelProviderError) as info:
            await run_agent(agent, "hi", "test")

        assert info.value.status_code == 504

    @pytest.mark.asyncio
    async def test_provider_error_found_in_cause_chain(self):
        provider_error = openai.BadRequestError(
            "400 Bad Request",
            response=httpx.Response(400, request=self._request()),
            body={"error": {"message": "response_format not supported"}},
        )

        def process_message(message, schema):
            raise RuntimeError("wrapped") from provider_error

        agent = self._agent(process_message)
        with pytest.raises(LanguageModelProviderError) as info:
            await run_agent(agent, "hi", "test")

        assert info.value.status_code == 502
        assert info.value.detail.endswith("response_format not supported")

    @pytest.mark.asyncio
    async def test_provider_error_found_in_context_chain(self):
        provider_error = openai.BadRequestError(
            "400 Bad Request",
            response=httpx.Response(400, request=self._request()),
            body={"error": {"message": "response_format not supported"}},
        )

        def process_message(message, schema):
            try:
                raise provider_error
            except openai.BadRequestError:
                raise RuntimeError("wrapped")

        agent = self._agent(process_message)
        with pytest.raises(LanguageModelProviderError) as info:
            await run_agent(agent, "hi", "test")

        assert info.value.status_code == 502
        assert info.value.detail.endswith("response_format not supported")

    @pytest.mark.asyncio
    async def test_cause_checked_before_context(self):
        provider_error = openai.BadRequestError(
            "400 Bad Request",
            response=httpx.Response(400, request=self._request()),
            body={"error": {"message": "response_format not supported"}},
        )

        def process_message(message, schema):
            try:
                raise ConfigurationError("unrelated")
            except ConfigurationError:
                raise RuntimeError("wrapped") from provider_error

        agent = self._agent(process_message)
        with pytest.raises(LanguageModelProviderError) as info:
            await run_agent(agent, "hi", "test")

        assert info.value.status_code == 502

    @pytest.mark.asyncio
    async def test_suppressed_context_ignored(self):
        provider_error = openai.APIConnectionError(request=self._request())

        def process_message(message, schema):
            try:
                raise provider_error
            except openai.APIConnectionError:
                raise ValueError("boom") from None

        agent = self._agent(process_message)
        with pytest.raises(ValueError, match="boom"):
            await run_agent(agent, "hi", "test")

    @pytest.mark.asyncio
    async def test_cyclic_chain_terminates(self):
        first = RuntimeError("first")
        second = RuntimeError("second")
        first.__context__ = second
        second.__context__ = first

        agent = self._agent(first)
        with pytest.raises(RuntimeError, match="first"):
            await run_agent(agent, "hi", "test")

    @pytest.mark.asyncio
    async def test_reason_from_non_dict_body(self):
        error = openai.BadRequestError(
            "upstream exploded",
            response=httpx.Response(400, request=self._request()),
            body="upstream exploded",
        )

        agent = self._agent(error)
        with pytest.raises(LanguageModelProviderError) as info:
            await run_agent(agent, "hi", "test")

        assert info.value.detail.endswith("upstream exploded")

    @pytest.mark.asyncio
    async def test_reason_truncated(self):
        error = openai.BadRequestError(
            "400 Bad Request",
            response=httpx.Response(400, request=self._request()),
            body={"error": {"message": "x" * 2000}},
        )

        agent = self._agent(error)
        with pytest.raises(LanguageModelProviderError) as info:
            await run_agent(agent, "hi", "test")

        reason = info.value.detail.removeprefix("Language model provider error (400): ")
        assert len(reason) == 500

    @pytest.mark.asyncio
    async def test_http_exceptions_pass_through(self):
        error = ConfigurationError("x")

        agent = self._agent(error)
        with pytest.raises(ConfigurationError) as info:
            await run_agent(agent, "hi", "test")

        assert info.value.status_code == 500
        assert info.value.detail == "Configuration error, reason: x"

    @pytest.mark.asyncio
    async def test_other_errors_pass_through(self):
        error = ValueError("boom")

        agent = self._agent(error)
        with pytest.raises(ValueError, match="boom"):
            await run_agent(agent, "hi", "test")


def test_message_expanded_optional_relations_default_to_none():
    message = MessageExpanded(message_role="human", message_content="hi", agent_id="a1")
    assert message.replies_to is None
    assert message.attachment is None
