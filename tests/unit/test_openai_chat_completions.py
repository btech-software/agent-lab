import json
import logging
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from openai.types.chat import ChatCompletion, ChatCompletionChunk
from pydantic import ValidationError
from starlette.requests import Request

from agent_lab.domain.exceptions.base import (
    LanguageModelProviderError,
    RateLimitExceededError,
)
from agent_lab.domain.repositories.agents import AgentNotFoundError
from agent_lab.interface.api.openai.adapter import OpenAIChatCompletionAdapter
from agent_lab.interface.api.openai.endpoints import create_chat_completion
from agent_lab.interface.api.openai.errors import OpenAIRequestError
from agent_lab.interface.api.openai.schema import (
    MAX_CHOICES,
    MAX_MESSAGE_CHARS,
    MAX_MESSAGES,
    MAX_MODEL_NAME_LENGTH,
    MAX_TOTAL_CHARS,
    ChatCompletionRequest,
)


def _request(payload, raw_body=None):
    body = raw_body if raw_body is not None else json.dumps(payload).encode()
    sent = False

    async def receive():
        nonlocal sent
        if sent:
            return {"type": "http.disconnect"}
        sent = True
        return {"type": "http.request", "body": body, "more_body": False}

    scope = {
        "type": "http",
        "http_version": "1.1",
        "method": "POST",
        "path": "/v1/chat/completions",
        "raw_path": b"/v1/chat/completions",
        "root_path": "",
        "scheme": "http",
        "query_string": b"",
        "headers": [],
        "client": ("test", 1),
        "server": ("test", 80),
    }
    return Request(scope, receive)


def _adapter_mock(result=None, side_effect=None):
    adapter = MagicMock()
    adapter.create_chat_completion = AsyncMock(
        return_value=result, side_effect=side_effect
    )
    return adapter


def _streaming_adapter_mock(payloads=(), side_effect=None):
    adapter = MagicMock()

    async def iterator():
        for payload in payloads:
            yield payload

    adapter.open_chat_completion_stream = AsyncMock(
        side_effect=side_effect
        if side_effect is not None
        else (lambda *args, **kwargs: iterator())
    )
    return adapter


class TestOpenAIChatCompletionAdapter:
    @pytest.mark.asyncio
    async def test_posts_prompt_and_returns_assistant_content_with_usage(self):
        agent_service = MagicMock()
        agent_service.get_agent_by_name.return_value = SimpleNamespace(
            id="agent-id-1", agent_name="agent-one", agent_type="test_echo"
        )
        agent_registry = MagicMock()
        echo_agent = object()
        agent_registry.get_agent.return_value = echo_agent
        message_service = MagicMock()
        human = SimpleNamespace(id="human-1")
        assistant = SimpleNamespace(
            id="assistant-1",
            message_content="echo: hello",
            response_data={
                "messages": [
                    {
                        "usage_metadata": {
                            "input_tokens": 3,
                            "output_tokens": 2,
                            "total_tokens": 5,
                        }
                    }
                ]
            },
            agent_id="agent-id-1",
        )
        message_service.create_message.side_effect = [human, assistant]
        processed = SimpleNamespace(
            message_content="echo: hello",
            response_data=assistant.response_data,
            agent_id="agent-id-1",
        )
        adapter = OpenAIChatCompletionAdapter(
            agent_service, agent_registry, message_service, MagicMock()
        )
        request = ChatCompletionRequest(
            model="agent-one",
            messages=[
                {"role": "system", "content": "be brief"},
                {"role": "user", "content": "first"},
                {"role": "assistant", "content": "previous"},
                {"role": "user", "content": "hello"},
            ],
        )

        with patch(
            "agent_lab.interface.api.openai.adapter.run_agent",
            new=AsyncMock(return_value=processed),
        ) as run_agent:
            result = await adapter.create_chat_completion(request, "tenant")

        agent_service.get_agent_by_name.assert_called_once_with("agent-one", "tenant")
        agent_registry.get_agent.assert_called_once_with("test_echo")
        human_call = message_service.create_message.call_args_list[0].kwargs
        assert human_call == {
            "message_role": "human",
            "message_content": "be brief\n\nhello",
            "agent_id": "agent-id-1",
            "attachment_id": None,
            "schema": "tenant",
        }
        run_agent.assert_awaited_once()
        run_message_request = run_agent.await_args.args[1]
        assert run_message_request.agent_id == "agent-id-1"
        assert run_message_request.message_content == "be brief\n\nhello"
        assistant_call = message_service.create_message.call_args_list[1].kwargs
        assert assistant_call["message_role"] == "assistant"
        assert assistant_call["replies_to"] is human
        assert assistant_call["schema"] == "tenant"
        assert result.model == "agent-one"
        assert result.id == "chatcmpl-assistant-1"
        assert result.choices[0].content == "echo: hello"
        assert result.usage == {
            "prompt_tokens": 3,
            "completion_tokens": 2,
            "total_tokens": 5,
        }
        response = result.to_response()
        parsed = ChatCompletion.model_validate(response)
        assert parsed.choices[0].message.content == "echo: hello"
        assert parsed.choices[0].finish_reason == "stop"

    @pytest.mark.asyncio
    async def test_rolls_back_human_message_when_agent_run_fails(self):
        agent_service = MagicMock()
        agent_service.get_agent_by_name.return_value = SimpleNamespace(
            id="agent-id-1", agent_name="agent-one", agent_type="test_echo"
        )
        agent_registry = MagicMock()
        agent_registry.get_agent.return_value = object()
        message_service = MagicMock()
        message_service.create_message.return_value = SimpleNamespace(id="human-1")
        adapter = OpenAIChatCompletionAdapter(
            agent_service, agent_registry, message_service, MagicMock()
        )
        request = ChatCompletionRequest(
            model="agent-one", messages=[{"role": "user", "content": "hello"}]
        )

        with patch(
            "agent_lab.interface.api.openai.adapter.run_agent",
            new=AsyncMock(side_effect=RuntimeError("boom")),
        ):
            with pytest.raises(RuntimeError, match="boom"):
                await adapter.create_chat_completion(request, "tenant")

        message_service.delete_message_by_id.assert_called_once_with(
            "human-1", "tenant"
        )
        assert message_service.create_message.call_count == 1

    @pytest.mark.asyncio
    async def test_rejects_messages_without_user_text(self):
        adapter = OpenAIChatCompletionAdapter(
            MagicMock(), MagicMock(), MagicMock(), MagicMock()
        )
        request = ChatCompletionRequest(
            model="agent-1",
            messages=[{"role": "system", "content": "only instructions"}],
        )

        with pytest.raises(OpenAIRequestError) as error:
            await adapter.create_chat_completion(request, "tenant")

        assert error.value.param == "messages"
        adapter.agent_service.get_agent_by_name.assert_not_called()

    @pytest.mark.asyncio
    async def test_n_runs_agent_once_per_choice(self):
        agent_service = MagicMock()
        agent_service.get_agent_by_name.return_value = SimpleNamespace(
            id="agent-id-1", agent_name="agent-one", agent_type="test_echo"
        )
        agent_registry = MagicMock()
        agent_registry.get_agent.return_value = object()
        message_service = MagicMock()
        message_service.create_message.side_effect = [
            SimpleNamespace(id="human-1"),
            SimpleNamespace(
                id="assistant-1",
                message_content="one",
                response_data=None,
                agent_id="agent-id-1",
            ),
            SimpleNamespace(
                id="assistant-2",
                message_content="two",
                response_data=None,
                agent_id="agent-id-1",
            ),
        ]
        adapter = OpenAIChatCompletionAdapter(
            agent_service, agent_registry, message_service, MagicMock()
        )
        request = ChatCompletionRequest(
            model="agent-one",
            messages=[{"role": "user", "content": "hello"}],
            n=2,
        )
        processed = SimpleNamespace(
            message_content="one", response_data=None, agent_id="agent-id-1"
        )

        with patch(
            "agent_lab.interface.api.openai.adapter.run_agent",
            new=AsyncMock(return_value=processed),
        ) as run_agent:
            result = await adapter.create_chat_completion(request, "tenant")

        assert run_agent.await_count == 2
        assert [choice.index for choice in result.choices] == [0, 1]
        assert [choice.content for choice in result.choices] == ["one", "two"]

    @pytest.mark.asyncio
    async def test_n_choice_failure_rolls_back_all_messages(self):
        agent_service = MagicMock()
        agent_service.get_agent_by_name.return_value = SimpleNamespace(
            id="agent-id-1", agent_name="agent-one", agent_type="test_echo"
        )
        agent_registry = MagicMock()
        agent_registry.get_agent.return_value = object()
        message_service = MagicMock()
        message_service.create_message.side_effect = [
            SimpleNamespace(id="human-1"),
            SimpleNamespace(
                id="assistant-1",
                message_content="one",
                response_data=None,
                agent_id="agent-id-1",
            ),
        ]
        adapter = OpenAIChatCompletionAdapter(
            agent_service, agent_registry, message_service, MagicMock()
        )
        request = ChatCompletionRequest(
            model="agent-one",
            messages=[{"role": "user", "content": "hello"}],
            n=2,
        )
        processed = SimpleNamespace(
            message_content="one", response_data=None, agent_id="agent-id-1"
        )

        with patch(
            "agent_lab.interface.api.openai.adapter.run_agent",
            new=AsyncMock(side_effect=[processed, RuntimeError("boom")]),
        ):
            with pytest.raises(RuntimeError, match="boom"):
                await adapter.create_chat_completion(request, "tenant")

        assert [
            call_args.args
            for call_args in message_service.delete_message_by_id.call_args_list
        ] == [("assistant-1", "tenant"), ("human-1", "tenant")]

    @pytest.mark.asyncio
    async def test_malformed_usage_metadata_returns_zero_usage(self):
        agent_service = MagicMock()
        agent_service.get_agent_by_name.return_value = SimpleNamespace(
            id="agent-id-1", agent_name="agent-one", agent_type="test_echo"
        )
        agent_registry = MagicMock()
        agent_registry.get_agent.return_value = object()
        message_service = MagicMock()
        message_service.create_message.side_effect = [
            SimpleNamespace(id="human-1"),
            SimpleNamespace(
                id="assistant-1",
                message_content="ok",
                response_data={
                    "messages": [
                        {
                            "usage_metadata": {
                                "input_tokens": None,
                                "output_tokens": "bad",
                            }
                        }
                    ]
                },
                agent_id="agent-id-1",
            ),
        ]
        adapter = OpenAIChatCompletionAdapter(
            agent_service, agent_registry, message_service, MagicMock()
        )
        processed = SimpleNamespace(
            message_content="ok",
            response_data={
                "messages": [
                    {
                        "usage_metadata": {
                            "input_tokens": None,
                            "output_tokens": "bad",
                        }
                    }
                ]
            },
            agent_id="agent-id-1",
        )
        request = ChatCompletionRequest(
            model="agent-one",
            messages=[{"role": "user", "content": "hello"}],
        )

        with patch(
            "agent_lab.interface.api.openai.adapter.run_agent",
            new=AsyncMock(return_value=processed),
        ):
            result = await adapter.create_chat_completion(request, "tenant")

        assert result.usage == {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }

    @pytest.mark.asyncio
    async def test_unknown_agent_name_raises_not_found(self):
        agent_service = MagicMock()
        agent_service.get_agent_by_name.side_effect = AgentNotFoundError(
            "missing-agent"
        )
        agent_registry = MagicMock()
        adapter = OpenAIChatCompletionAdapter(
            agent_service, agent_registry, MagicMock(), MagicMock()
        )
        request = ChatCompletionRequest(
            model="missing-agent", messages=[{"role": "user", "content": "hello"}]
        )

        with pytest.raises(AgentNotFoundError):
            await adapter.create_chat_completion(request, "tenant")

        agent_registry.get_agent.assert_not_called()


class TestChatCompletionRequestLimits:
    def test_n_out_of_range_rejected(self):
        with pytest.raises(ValidationError):
            ChatCompletionRequest(
                model="agent-one",
                messages=[{"role": "user", "content": "x"}],
                n=MAX_CHOICES + 1,
            )
        with pytest.raises(ValidationError):
            ChatCompletionRequest(
                model="agent-one",
                messages=[{"role": "user", "content": "x"}],
                n=0,
            )

    def test_model_name_limit_and_pattern(self):
        with pytest.raises(ValidationError):
            ChatCompletionRequest(
                model="agent one",
                messages=[{"role": "user", "content": "x"}],
            )
        with pytest.raises(ValidationError):
            ChatCompletionRequest(
                model="a" * (MAX_MODEL_NAME_LENGTH + 1),
                messages=[{"role": "user", "content": "x"}],
            )
        ChatCompletionRequest(
            model="a" * MAX_MODEL_NAME_LENGTH,
            messages=[{"role": "user", "content": "x"}],
        )

    def test_messages_limit(self):
        messages = [{"role": "user", "content": "x"}] * (MAX_MESSAGES + 1)
        with pytest.raises(ValidationError):
            ChatCompletionRequest(model="agent-one", messages=messages)

    def test_message_text_too_large_limit(self):
        with pytest.raises(ValidationError):
            ChatCompletionRequest(
                model="agent-one",
                messages=[{"role": "user", "content": "x" * (MAX_MESSAGE_CHARS + 1)}],
            )

    def test_total_chars_limit(self):
        messages = [
            {"role": "user", "content": "x" * MAX_MESSAGE_CHARS}
            for _ in range(MAX_TOTAL_CHARS // MAX_MESSAGE_CHARS + 1)
        ]
        with pytest.raises(ValidationError):
            ChatCompletionRequest(model="agent-one", messages=messages)

    def test_prompt_content_uses_system_and_latest_user_only(self):
        request = ChatCompletionRequest(
            model="agent-one",
            messages=[
                {"role": "system", "content": "be brief"},
                {"role": "user", "content": "first"},
                {"role": "assistant", "content": "old"},
                {"role": "user", "content": "latest"},
            ],
        )
        assert request.prompt_content() == "be brief\n\nlatest"


class TestOpenAIChatCompletionsEndpoint:
    @pytest.mark.asyncio
    async def test_non_streaming_response_matches_openai_schema(self):
        from agent_lab.interface.api.openai.adapter import (
            ChatCompletion as CompletionResult,
            ChatCompletionChoice,
        )

        completion = CompletionResult(
            id="chatcmpl-1",
            created=1700000000,
            model="agent-1",
            choices=[ChatCompletionChoice(index=0, content="hello back")],
            usage={"prompt_tokens": 1, "completion_tokens": 2, "total_tokens": 3},
        )
        adapter = _adapter_mock(completion)
        user = SimpleNamespace(id="user-1")

        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-1",
                    "messages": [{"role": "user", "content": "hello"}],
                }
            ),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=user,
        )

        assert response.status_code == 200
        parsed = ChatCompletion.model_validate_json(response.body)
        assert parsed.object == "chat.completion"
        assert parsed.model == "agent-1"
        assert parsed.choices[0].message.content == "hello back"
        assert parsed.choices[0].finish_reason == "stop"
        assert parsed.usage.total_tokens == 3
        adapter.create_chat_completion.assert_awaited_once()
        assert adapter.create_chat_completion.await_args.args[1] == "user_1"

    @pytest.mark.asyncio
    async def test_streaming_endpoint_serializes_async_chunks_and_done(self):
        chunk = {
            "id": "chatcmpl-1",
            "object": "chat.completion.chunk",
            "created": 1700000000,
            "model": "agent-1",
            "choices": [
                {
                    "index": 0,
                    "delta": {"content": "hello stream"},
                    "finish_reason": None,
                }
            ],
        }
        adapter = _streaming_adapter_mock([chunk])

        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-1",
                    "messages": [{"role": "user", "content": "hello"}],
                    "stream": True,
                    "stream_options": {"include_usage": True},
                }
            ),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )

        assert response.status_code == 200
        assert response.media_type == "text/event-stream"
        chunks = []
        async for part in response.body_iterator:
            chunks.append(part.decode() if isinstance(part, bytes) else part)
        events = [event for part in chunks for event in part.split("\n\n") if event]
        assert events[-1] == "data: [DONE]"
        payload = json.loads(events[0].removeprefix("data: "))
        parsed = ChatCompletionChunk.model_validate(payload)
        assert parsed.object == "chat.completion.chunk"
        assert parsed.choices[0].delta.content == "hello stream"
        adapter.open_chat_completion_stream.assert_awaited_once()
        assert adapter.open_chat_completion_stream.await_args.args[2] is True

    @pytest.mark.asyncio
    async def test_streaming_setup_error_returns_json_404(self):
        adapter = _streaming_adapter_mock(side_effect=AgentNotFoundError("agent-1"))

        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-1",
                    "messages": [{"role": "user", "content": "hello"}],
                    "stream": True,
                }
            ),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )

        assert response.status_code == 404
        assert response.media_type == "application/json"
        payload = json.loads(response.body)
        assert payload["error"]["code"] == "model_not_found"
        assert payload["error"]["param"] == "model"

    @pytest.mark.asyncio
    async def test_streaming_error_event_then_done(self):
        error_payload = {
            "error": {
                "message": "upstream failed",
                "type": "server_error",
                "param": None,
                "code": "server_error",
            }
        }
        adapter = _streaming_adapter_mock([error_payload])

        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-1",
                    "messages": [{"role": "user", "content": "hello"}],
                    "stream": True,
                }
            ),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )

        chunks = []
        async for part in response.body_iterator:
            chunks.append(part.decode() if isinstance(part, bytes) else part)
        events = [event for part in chunks for event in part.split("\n\n") if event]
        assert events[-2] == (
            "data: " + json.dumps(error_payload, separators=(",", ":"))
        )
        assert events[-1] == "data: [DONE]"

    @pytest.mark.asyncio
    async def test_invalid_json_returns_openai_error(self):
        adapter = _adapter_mock()
        response = await create_chat_completion(
            _request(None, raw_body=b"{not json"),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )
        assert response.status_code == 400
        payload = json.loads(response.body)
        assert payload["error"]["type"] == "invalid_request_error"
        assert payload["error"]["code"] == "invalid_json"
        adapter.create_chat_completion.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_missing_model_returns_openai_validation_error(self):
        adapter = _adapter_mock()
        response = await create_chat_completion(
            _request({"messages": [{"role": "user", "content": "hi"}]}),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )
        assert response.status_code == 400
        payload = json.loads(response.body)
        assert payload["error"]["code"] == "missing_required_parameter"
        assert payload["error"]["param"] == "model"
        adapter.create_chat_completion.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_unknown_model_returns_openai_model_not_found(self):
        adapter = _adapter_mock(side_effect=AgentNotFoundError("agent-1"))
        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-1",
                    "messages": [{"role": "user", "content": "hi"}],
                }
            ),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )
        assert response.status_code == 404
        payload = json.loads(response.body)
        assert payload["error"]["code"] == "model_not_found"
        assert payload["error"]["param"] == "model"

    @pytest.mark.asyncio
    async def test_openai_request_error_returns_openai_error(self):
        adapter = _adapter_mock(
            side_effect=OpenAIRequestError(
                "invalid prompt",
                param="messages",
                code="invalid_request",
            )
        )
        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-1",
                    "messages": [{"role": "user", "content": "hi"}],
                }
            ),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )
        assert response.status_code == 400
        payload = json.loads(response.body)
        assert payload["error"]["code"] == "invalid_request"
        assert payload["error"]["param"] == "messages"

    @pytest.mark.asyncio
    async def test_streaming_response_closed_before_first_chunk_closes_payloads(self):
        closed = False
        payloads = []

        class _ClosablePayloads:
            def __aiter__(self):
                return self

            async def __anext__(self):
                if not payloads:
                    raise StopAsyncIteration
                return payloads.pop(0)

            async def aclose(self):
                nonlocal closed
                closed = True

        adapter = MagicMock()
        adapter.open_chat_completion_stream = AsyncMock(
            return_value=_ClosablePayloads()
        )
        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-1",
                    "messages": [{"role": "user", "content": "hi"}],
                    "stream": True,
                }
            ),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )
        await response.body_iterator.aclose()
        assert closed is True

    @pytest.mark.parametrize(
        ("status_code", "expected_message"),
        [
            (500, "Internal server error."),
            (502, "Upstream language model provider error."),
            (504, "Upstream language model provider error."),
        ],
    )
    @pytest.mark.asyncio
    async def test_provider_error_hides_provider_detail(
        self, caplog, status_code, expected_message
    ):
        adapter = _adapter_mock(
            side_effect=LanguageModelProviderError(
                "secret upstream detail", status_code=status_code
            )
        )
        with caplog.at_level(logging.WARNING):
            response = await create_chat_completion(
                _request(
                    {
                        "model": "agent-1",
                        "messages": [{"role": "user", "content": "hi"}],
                    }
                ),
                openai_chat_completion_adapter=adapter,
                openai_rate_limiter=MagicMock(),
                user=None,
            )
        assert response.status_code == status_code
        payload = json.loads(response.body)
        assert payload["error"]["type"] == "server_error"
        assert payload["error"]["code"] == "server_error"
        assert payload["error"]["message"] == expected_message
        assert "secret upstream detail" not in payload["error"]["message"]
        assert "secret upstream detail" in caplog.text

    @pytest.mark.asyncio
    async def test_schema_limit_violation_returns_openai_400(self):
        adapter = _adapter_mock()
        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-one",
                    "messages": [{"role": "user", "content": "x"}],
                    "n": MAX_CHOICES + 1,
                }
            ),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )
        assert response.status_code == 400
        payload = json.loads(response.body)
        assert payload["error"]["type"] == "invalid_request_error"
        assert payload["error"]["code"] == "invalid_value"
        assert payload["error"]["param"] == "n"
        adapter.create_chat_completion.assert_not_awaited()

    @pytest.mark.asyncio
    async def test_unexpected_error_is_openai_500(self):
        adapter = _adapter_mock(side_effect=RuntimeError("unexpected"))
        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-1",
                    "messages": [{"role": "user", "content": "hi"}],
                }
            ),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=MagicMock(),
            user=None,
        )
        assert response.status_code == 500
        payload = json.loads(response.body)
        assert payload["error"]["type"] == "server_error"
        assert payload["error"]["code"] == "internal_error"

    @pytest.mark.asyncio
    async def test_rate_limit_check_uses_schema_and_429_uses_openai_envelope(self):
        adapter = _adapter_mock()
        limiter = MagicMock()
        limiter.check.side_effect = RateLimitExceededError()

        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-1",
                    "messages": [{"role": "user", "content": "hi"}],
                }
            ),
            openai_chat_completion_adapter=adapter,
            openai_rate_limiter=limiter,
            user=SimpleNamespace(id="user-1"),
        )

        limiter.check.assert_called_once_with("user_1", "chat")
        adapter.create_chat_completion.assert_not_awaited()
        assert response.status_code == 429
        payload = json.loads(response.body)
        assert payload["error"]["type"] == "rate_limit_error"
        assert payload["error"]["code"] == "rate_limit_exceeded"
