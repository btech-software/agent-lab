import json
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from openai.types import Model as OpenAISDKModel
from openai.types.chat import ChatCompletion, ChatCompletionChunk
from starlette.requests import Request

from agent_lab.app_factory import _builtin_router_mounts
from agent_lab.domain.exceptions.base import LanguageModelProviderError
from agent_lab.domain.repositories.agents import AgentNotFoundError
from agent_lab.interface.api.openai.adapter import OpenAIChatCompletionAdapter
from agent_lab.interface.api.openai.endpoints import (
    create_chat_completion,
    list_models,
)
from agent_lab.interface.api.openai.errors import OpenAIRequestError
from agent_lab.interface.api.openai.models_adapter import OpenAIModelsAdapter
from agent_lab.interface.api.openai.schema import (
    ChatCompletionRequest,
    OpenAIModel,
    OpenAIModelList,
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


class TestOpenAIChatCompletionAdapter:
    @pytest.mark.asyncio
    async def test_posts_prompt_and_returns_assistant_content_with_usage(self):
        agent_service = MagicMock()
        agent_service.get_agents.return_value = [
            SimpleNamespace(
                id="agent-id-1", agent_name="agent-one", agent_type="test_echo"
            )
        ]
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
            agent_service, agent_registry, message_service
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

        agent_service.get_agents.assert_called_once_with("tenant")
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
        agent_service.get_agents.return_value = [
            SimpleNamespace(
                id="agent-id-1", agent_name="agent-one", agent_type="test_echo"
            )
        ]
        agent_registry = MagicMock()
        agent_registry.get_agent.return_value = object()
        message_service = MagicMock()
        message_service.create_message.return_value = SimpleNamespace(id="human-1")
        adapter = OpenAIChatCompletionAdapter(
            agent_service, agent_registry, message_service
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
        adapter = OpenAIChatCompletionAdapter(MagicMock(), MagicMock(), MagicMock())
        request = ChatCompletionRequest(
            model="agent-1",
            messages=[{"role": "system", "content": "only instructions"}],
        )

        with pytest.raises(OpenAIRequestError) as error:
            await adapter.create_chat_completion(request, "tenant")

        assert error.value.param == "messages"
        adapter.agent_service.get_agents.assert_not_called()

    @pytest.mark.asyncio
    async def test_n_runs_agent_once_per_choice(self):
        agent_service = MagicMock()
        agent_service.get_agents.return_value = [
            SimpleNamespace(
                id="agent-id-1", agent_name="agent-one", agent_type="test_echo"
            )
        ]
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
            agent_service, agent_registry, message_service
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
    async def test_unknown_agent_name_raises_not_found(self):
        agent_service = MagicMock()
        agent_service.get_agents.return_value = []
        agent_registry = MagicMock()
        adapter = OpenAIChatCompletionAdapter(
            agent_service, agent_registry, MagicMock()
        )
        request = ChatCompletionRequest(
            model="missing-agent", messages=[{"role": "user", "content": "hello"}]
        )

        with pytest.raises(AgentNotFoundError):
            await adapter.create_chat_completion(request, "tenant")

        agent_registry.get_agent.assert_not_called()

    @pytest.mark.asyncio
    async def test_duplicate_agent_names_raise_ambiguous_model(self):
        agent_service = MagicMock()
        agent_service.get_agents.return_value = [
            SimpleNamespace(id="agent-1", agent_name="dup", agent_type="test_echo"),
            SimpleNamespace(id="agent-2", agent_name="dup", agent_type="test_echo"),
        ]
        adapter = OpenAIChatCompletionAdapter(agent_service, MagicMock(), MagicMock())
        request = ChatCompletionRequest(
            model="dup", messages=[{"role": "user", "content": "hello"}]
        )

        with pytest.raises(OpenAIRequestError) as error:
            await adapter.create_chat_completion(request, "tenant")

        assert error.value.param == "model"
        assert error.value.code == "model_not_unique"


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
    async def test_streaming_emits_openai_chunks_and_done(self):
        from agent_lab.interface.api.openai.adapter import (
            ChatCompletion as CompletionResult,
            ChatCompletionChoice,
        )

        completion = CompletionResult(
            id="chatcmpl-1",
            created=1700000000,
            model="agent-1",
            choices=[ChatCompletionChoice(index=0, content="hello stream")],
            usage={"prompt_tokens": 1, "completion_tokens": 2, "total_tokens": 3},
        )
        adapter = _adapter_mock(completion)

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
            user=None,
        )

        assert response.status_code == 200
        assert response.media_type == "text/event-stream"
        chunks = []
        async for chunk in response.body_iterator:
            text = chunk.decode() if isinstance(chunk, bytes) else chunk
            chunks.append(text)
        events = [event for chunk in chunks for event in chunk.split("\n\n") if event]
        assert events[-1] == "data: [DONE]"
        payloads = [json.loads(event.removeprefix("data: ")) for event in events[:-1]]
        parsed = [ChatCompletionChunk.model_validate(payload) for payload in payloads]
        assert all(chunk.object == "chat.completion.chunk" for chunk in parsed)
        assert parsed[1].choices[0].delta.content == "hello stream"
        assert parsed[-1].choices == []
        assert parsed[-1].usage.total_tokens == 3

    @pytest.mark.asyncio
    async def test_invalid_json_returns_openai_error(self):
        adapter = _adapter_mock()
        response = await create_chat_completion(
            _request(None, raw_body=b"{not json"),
            openai_chat_completion_adapter=adapter,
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
            user=None,
        )
        assert response.status_code == 404
        payload = json.loads(response.body)
        assert payload["error"]["code"] == "model_not_found"
        assert payload["error"]["param"] == "model"

    @pytest.mark.asyncio
    async def test_ambiguous_model_returns_openai_error(self):
        adapter = _adapter_mock(
            side_effect=OpenAIRequestError(
                "multiple agents share that name",
                param="model",
                code="model_not_unique",
            )
        )
        response = await create_chat_completion(
            _request(
                {
                    "model": "dup",
                    "messages": [{"role": "user", "content": "hi"}],
                }
            ),
            openai_chat_completion_adapter=adapter,
            user=None,
        )
        assert response.status_code == 400
        payload = json.loads(response.body)
        assert payload["error"]["code"] == "model_not_unique"
        assert payload["error"]["param"] == "model"

    @pytest.mark.asyncio
    async def test_provider_error_is_openai_server_error(self):
        adapter = _adapter_mock(
            side_effect=LanguageModelProviderError("provider down", status_code=502)
        )
        response = await create_chat_completion(
            _request(
                {
                    "model": "agent-1",
                    "messages": [{"role": "user", "content": "hi"}],
                }
            ),
            openai_chat_completion_adapter=adapter,
            user=None,
        )
        assert response.status_code == 502
        payload = json.loads(response.body)
        assert payload["error"]["type"] == "server_error"
        assert "provider down" in payload["error"]["message"]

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
            user=None,
        )
        assert response.status_code == 500
        payload = json.loads(response.body)
        assert payload["error"]["type"] == "server_error"
        assert payload["error"]["code"] == "internal_error"


class TestOpenAIModelsAdapter:
    def test_lists_agents_as_openai_models(self):
        created_at = datetime(2024, 1, 15, 10, 30, 0)
        agent_service = MagicMock()
        agent_service.get_agents.return_value = [
            SimpleNamespace(
                id="agent-id-1", agent_name="agent-one", created_at=created_at
            )
        ]
        adapter = OpenAIModelsAdapter(agent_service)

        result = adapter.list_models("tenant")

        agent_service.get_agents.assert_called_once_with("tenant")
        assert result.object == "list"
        assert len(result.data) == 1
        assert result.data[0].id == "agent-one"
        assert result.data[0].object == "model"
        assert result.data[0].created == int(created_at.timestamp())
        assert result.data[0].owned_by == "agent-lab"


class TestOpenAIModelsEndpoint:
    @pytest.mark.asyncio
    async def test_lists_models_in_openai_schema(self):
        adapter = MagicMock()
        adapter.list_models.return_value = OpenAIModelList(
            data=[OpenAIModel(id="agent-one", created=1700000000)]
        )

        response = await list_models(
            openai_models_adapter=adapter,
            user=SimpleNamespace(id="user-1"),
        )

        assert response.status_code == 200
        payload = json.loads(response.body)
        assert payload["object"] == "list"
        parsed = [OpenAISDKModel.model_validate(item) for item in payload["data"]]
        assert parsed[0].id == "agent-one"
        assert parsed[0].object == "model"
        assert parsed[0].owned_by == "agent-lab"
        adapter.list_models.assert_called_once_with("user_1")

    @pytest.mark.asyncio
    async def test_list_models_unexpected_error_is_openai_500(self):
        adapter = MagicMock()
        adapter.list_models.side_effect = RuntimeError("unexpected")

        response = await list_models(
            openai_models_adapter=adapter,
            user=None,
        )

        assert response.status_code == 500
        payload = json.loads(response.body)
        assert payload["error"]["type"] == "server_error"
        assert payload["error"]["code"] == "internal_error"


def test_openai_router_is_mounted_at_v1():
    mounts = _builtin_router_mounts()
    openai_mount = next(mount for mount in mounts if mount.prefix == "/v1")
    paths = {route.path for route in openai_mount.router.routes}
    assert {"/chat/completions", "/models"} <= paths
