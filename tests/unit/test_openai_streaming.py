import asyncio
import json
import queue
import threading
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import anyio
import pytest

from agent_lab.interface.api.openai.adapter import OpenAIChatCompletionAdapter
from agent_lab.interface.api.openai.errors import OpenAIRequestError
from agent_lab.interface.api.openai.schema import ChatCompletionRequest
from agent_lab.services.stream_context import current_stream_id


class _FakeTaskNotificationService:
    def __init__(self, order=None):
        self.messages = queue.Queue()
        self.subscribed = False
        self.closed = False
        self.subscribe_calls = 0
        self.close_calls = 0
        self.order = order if order is not None else []
        self.get_message_timeouts = []

    def subscribe(self):
        self.subscribed = True
        self.subscribe_calls += 1
        self.order.append("subscribe")

    def close(self):
        self.closed = True
        self.close_calls += 1

    def get_message(self, timeout=0.5):
        self.get_message_timeouts.append(timeout)
        try:
            return self.messages.get(timeout=timeout)
        except queue.Empty:
            return None

    def publish_update(self, task_progress):
        if isinstance(task_progress, dict):
            data = task_progress
        else:
            data = json.loads(task_progress.model_dump_json())
        self.messages.put(
            {
                "type": "message",
                "channel": "task_updates",
                "data": json.dumps(data).encode(),
            }
        )

    def publish_delta(self, agent_id, delta):
        stream_id = current_stream_id()
        if stream_id is None:
            return
        self.publish_update(
            {
                "agent_id": agent_id,
                "status": "in_progress",
                "delta": delta,
                "stream_id": stream_id,
            }
        )


def _usage_response():
    return {
        "messages": [
            {
                "usage_metadata": {
                    "input_tokens": 4,
                    "output_tokens": 3,
                    "total_tokens": 7,
                }
            }
        ]
    }


def _make_adapter(
    task_service,
    message_service=None,
    *,
    agent_id="agent-id-1",
    agent_type="test_echo",
):
    agent_service = MagicMock()
    agent_service.get_agent_by_name.return_value = SimpleNamespace(
        id=agent_id, agent_name="agent-one", agent_type=agent_type
    )
    agent_registry = MagicMock()
    agent_registry.get_agent.return_value = SimpleNamespace(agent_type=agent_type)
    if message_service is None:
        human = SimpleNamespace(id="human-1")
        assistant = SimpleNamespace(
            id="assistant-1",
            message_content="final answer",
            response_data=_usage_response(),
            agent_id=agent_id,
        )
        message_service = MagicMock()
        message_service.create_message.side_effect = [human, assistant]
    return OpenAIChatCompletionAdapter(
        agent_service,
        agent_registry,
        message_service,
        task_service,
    )


async def _collect(iterator):
    return [chunk async for chunk in iterator]


def _content_deltas(payloads):
    deltas = []
    for payload in payloads:
        for choice in payload.get("choices", []):
            content = choice.get("delta", {}).get("content")
            if content is not None:
                deltas.append(content)
    return deltas


@pytest.mark.asyncio
async def test_subscribes_before_starting_run_agent():
    order = []
    task_service = _FakeTaskNotificationService(order=order)
    adapter = _make_adapter(task_service)
    request = ChatCompletionRequest(
        model="agent-one", messages=[{"role": "user", "content": "hello"}]
    )

    async def fake_run_agent(agent, message_request, schema):
        order.append("run")
        return SimpleNamespace(
            message_content="final answer",
            response_data=None,
            agent_id="agent-id-1",
        )

    with patch(
        "agent_lab.interface.api.openai.adapter.run_agent",
        new=AsyncMock(side_effect=fake_run_agent),
    ):
        iterator = await adapter.open_chat_completion_stream(request, "tenant", False)
        await _collect(iterator)

    assert task_service.subscribe_calls == 1
    assert order.index("subscribe") < order.index("run")


@pytest.mark.asyncio
async def test_streams_pubsub_deltas_and_finish_chunk():
    task_service = _FakeTaskNotificationService()
    adapter = _make_adapter(task_service)
    request = ChatCompletionRequest(
        model="agent-one", messages=[{"role": "user", "content": "hello"}]
    )

    async def fake_run_agent(agent, message_request, schema):
        # publish_delta reads current_stream_id, proving the stream context is
        # bound around agent execution.
        task_service.publish_delta("agent-id-1", "hel")
        task_service.publish_delta("agent-id-1", "lo")
        return SimpleNamespace(
            message_content="final answer",
            response_data=_usage_response(),
            agent_id="agent-id-1",
        )

    with patch(
        "agent_lab.interface.api.openai.adapter.run_agent",
        new=AsyncMock(side_effect=fake_run_agent),
    ):
        iterator = await adapter.open_chat_completion_stream(request, "tenant", True)
        payloads = await _collect(iterator)

    assert all(payload["object"] == "chat.completion.chunk" for payload in payloads)
    assert _content_deltas(payloads) == ["hel", "lo"]
    finish = [payload for payload in payloads if payload.get("choices")]
    assert finish[-1]["choices"][0]["finish_reason"] == "stop"
    assert finish[-1]["choices"][0]["delta"] == {}
    assert payloads[-1]["choices"] == []
    assert payloads[-1]["usage"] == {
        "prompt_tokens": 4,
        "completion_tokens": 3,
        "total_tokens": 7,
    }
    assert task_service.closed is True


@pytest.mark.asyncio
async def test_stream_ignores_other_stream_ids_and_agents():
    task_service = _FakeTaskNotificationService()
    adapter = _make_adapter(task_service)
    request = ChatCompletionRequest(
        model="agent-one", messages=[{"role": "user", "content": "hello"}]
    )

    async def fake_run_agent(agent, message_request, schema):
        stream_id = current_stream_id()
        assert stream_id is not None
        task_service.publish_update(
            {
                "agent_id": "agent-id-1",
                "status": "in_progress",
                "delta": "wrong-stream",
                "stream_id": "other-stream",
            }
        )
        task_service.publish_update(
            {
                "agent_id": "other-agent",
                "status": "in_progress",
                "delta": "wrong-agent",
                "stream_id": stream_id,
            }
        )
        task_service.publish_update(
            {
                "agent_id": "agent-id-1",
                "status": "in_progress",
                "delta": "right",
                "stream_id": stream_id,
            }
        )
        return SimpleNamespace(
            message_content="final answer",
            response_data=_usage_response(),
            agent_id="agent-id-1",
        )

    with patch(
        "agent_lab.interface.api.openai.adapter.run_agent",
        new=AsyncMock(side_effect=fake_run_agent),
    ):
        iterator = await adapter.open_chat_completion_stream(request, "tenant", False)
        payloads = await _collect(iterator)

    assert _content_deltas(payloads) == ["right"]


@pytest.mark.asyncio
async def test_stream_falls_back_to_final_content_without_deltas():
    task_service = _FakeTaskNotificationService()
    adapter = _make_adapter(task_service)
    request = ChatCompletionRequest(
        model="agent-one", messages=[{"role": "user", "content": "hello"}]
    )

    async def fake_run_agent(agent, message_request, schema):
        task_service.publish_update(
            {
                "agent_id": "agent-id-1",
                "status": "in_progress",
                "message_content": "...",
                "stream_id": current_stream_id(),
            }
        )
        return SimpleNamespace(
            message_content="final answer",
            response_data=_usage_response(),
            agent_id="agent-id-1",
        )

    with patch(
        "agent_lab.interface.api.openai.adapter.run_agent",
        new=AsyncMock(side_effect=fake_run_agent),
    ):
        iterator = await adapter.open_chat_completion_stream(request, "tenant", False)
        payloads = await _collect(iterator)

    assert _content_deltas(payloads) == ["final answer"]


@pytest.mark.asyncio
async def test_stream_failure_rolls_back_and_yields_error_event():
    task_service = _FakeTaskNotificationService()
    human = SimpleNamespace(id="human-1")
    assistant = SimpleNamespace(
        id="assistant-1",
        message_content="final answer",
        response_data=_usage_response(),
        agent_id="agent-id-1",
    )
    message_service = MagicMock()
    message_service.create_message.side_effect = [human, assistant]
    adapter = _make_adapter(task_service, message_service)
    request = ChatCompletionRequest(
        model="agent-one",
        messages=[{"role": "user", "content": "hello"}],
        n=2,
    )

    calls = 0

    async def fake_run_agent(agent, message_request, schema):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise RuntimeError("boom")
        task_service.publish_delta("agent-id-1", "partial")
        return SimpleNamespace(
            message_content="final answer",
            response_data=_usage_response(),
            agent_id="agent-id-1",
        )

    with patch(
        "agent_lab.interface.api.openai.adapter.run_agent",
        new=AsyncMock(side_effect=fake_run_agent),
    ):
        iterator = await adapter.open_chat_completion_stream(request, "tenant", False)
        payloads = await _collect(iterator)

    assert any("error" in payload for payload in payloads)
    error_payload = next(payload for payload in payloads if "error" in payload)
    assert error_payload["error"]["code"] == "internal_error"
    assert [
        call.args for call in message_service.delete_message_by_id.call_args_list
    ] == [("assistant-1", "tenant"), ("human-1", "tenant")]
    assert task_service.closed is True


@pytest.mark.asyncio
async def test_stream_setup_validation_error_raises_before_returning_iterator():
    task_service = _FakeTaskNotificationService()
    adapter = _make_adapter(task_service)
    request = ChatCompletionRequest(
        model="agent-one",
        messages=[{"role": "system", "content": "only instructions"}],
    )

    with pytest.raises(OpenAIRequestError):
        await adapter.open_chat_completion_stream(request, "tenant", False)

    assert task_service.subscribe_calls == 0
    adapter.message_service.create_message.assert_not_called()


@pytest.mark.asyncio
async def test_stream_n_choices_use_distinct_stream_ids_and_choice_indexes():
    task_service = _FakeTaskNotificationService()
    human = SimpleNamespace(id="human-1")
    message_service = MagicMock()
    message_service.create_message.side_effect = [
        human,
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
    adapter = _make_adapter(task_service, message_service)
    request = ChatCompletionRequest(
        model="agent-one",
        messages=[{"role": "user", "content": "hello"}],
        n=2,
    )
    seen_stream_ids = []

    async def fake_run_agent(agent, message_request, schema):
        stream_id = current_stream_id()
        seen_stream_ids.append(stream_id)
        task_service.publish_delta("agent-id-1", f"choice-{len(seen_stream_ids)}")
        return SimpleNamespace(
            message_content="final answer",
            response_data=None,
            agent_id="agent-id-1",
        )

    with patch(
        "agent_lab.interface.api.openai.adapter.run_agent",
        new=AsyncMock(side_effect=fake_run_agent),
    ):
        iterator = await adapter.open_chat_completion_stream(request, "tenant", False)
        payloads = await _collect(iterator)

    assert len(seen_stream_ids) == 2
    assert len(set(seen_stream_ids)) == 2
    content_chunks = [
        (choice["index"], choice["delta"]["content"])
        for payload in payloads
        for choice in payload.get("choices", [])
        if "content" in choice.get("delta", {})
    ]
    assert content_chunks == [(0, "choice-1"), (1, "choice-2")]


@pytest.mark.asyncio
async def test_stream_cancellation_closes_subscription_and_rolls_back():
    task_service = _FakeTaskNotificationService()
    human = SimpleNamespace(id="human-1")
    message_service = MagicMock()
    message_service.create_message.return_value = human
    adapter = _make_adapter(task_service, message_service)
    request = ChatCompletionRequest(
        model="agent-one", messages=[{"role": "user", "content": "hello"}]
    )
    started = asyncio.Event()
    cancelled = False

    async def fake_run_agent(agent, message_request, schema):
        nonlocal cancelled
        started.set()
        try:
            await asyncio.sleep(10)
        except asyncio.CancelledError:
            cancelled = True
            raise

    with patch(
        "agent_lab.interface.api.openai.adapter.run_agent",
        new=AsyncMock(side_effect=fake_run_agent),
    ):
        iterator = await adapter.open_chat_completion_stream(request, "tenant", False)
        consumer = asyncio.create_task(_collect(iterator))
        await asyncio.wait_for(started.wait(), timeout=2)
        consumer.cancel()
        with pytest.raises(asyncio.CancelledError):
            await consumer

    assert cancelled is True
    assert task_service.closed is True
    message_service.delete_message_by_id.assert_called_once_with("human-1", "tenant")


@pytest.mark.asyncio
async def test_stream_subscribe_failure_closes_pubsub_and_rolls_back_human():
    task_service = _FakeTaskNotificationService()
    aborting = False

    def fail_subscribe():
        nonlocal aborting
        aborting = True
        raise RuntimeError("subscribe failed")

    task_service.subscribe = fail_subscribe
    adapter = _make_adapter(task_service)
    request = ChatCompletionRequest(
        model="agent-one", messages=[{"role": "user", "content": "hello"}]
    )

    with pytest.raises(RuntimeError, match="subscribe failed"):
        await adapter.open_chat_completion_stream(request, "tenant", False)

    assert aborting is True
    assert task_service.close_calls == 1
    adapter.message_service.delete_message_by_id.assert_called_once_with(
        "human-1", "tenant"
    )


@pytest.mark.asyncio
async def test_stream_closed_before_first_chunk_closes_subscription_and_rolls_back():
    task_service = _FakeTaskNotificationService()
    adapter = _make_adapter(task_service)
    request = ChatCompletionRequest(
        model="agent-one", messages=[{"role": "user", "content": "hello"}]
    )

    iterator = await adapter.open_chat_completion_stream(request, "tenant", False)
    await iterator.aclose()

    assert task_service.close_calls == 1
    adapter.message_service.delete_message_by_id.assert_called_once_with(
        "human-1", "tenant"
    )


@pytest.mark.asyncio
async def test_stream_terminates_when_busy_channel_flooded_by_other_stream():
    class _BusyChannelTaskService(_FakeTaskNotificationService):
        def get_message(self, timeout=0.5):
            self.get_message_timeouts.append(timeout)
            if timeout == 0:
                try:
                    return self.messages.get_nowait()
                except queue.Empty:
                    return None
            return {
                "type": "message",
                "channel": "task_updates",
                "data": json.dumps(
                    {
                        "agent_id": "other-agent",
                        "status": "in_progress",
                        "delta": "noise",
                        "stream_id": "other-stream",
                    }
                ).encode(),
            }

    task_service = _BusyChannelTaskService()
    adapter = _make_adapter(task_service)
    request = ChatCompletionRequest(
        model="agent-one", messages=[{"role": "user", "content": "hello"}]
    )

    async def fake_run_agent(agent, message_request, schema):
        return SimpleNamespace(
            message_content="final answer",
            response_data=_usage_response(),
            agent_id="agent-id-1",
        )

    with patch(
        "agent_lab.interface.api.openai.adapter.run_agent",
        new=AsyncMock(side_effect=fake_run_agent),
    ):
        iterator = await adapter.open_chat_completion_stream(request, "tenant", False)
        payloads = await asyncio.wait_for(_collect(iterator), timeout=2)

    assert 0 in task_service.get_message_timeouts
    assert _content_deltas(payloads) == ["final answer"]
    finish = [payload for payload in payloads if payload.get("choices")]
    assert finish[-1]["choices"][0]["finish_reason"] == "stop"
    assert task_service.closed is True


@pytest.mark.asyncio
async def test_stream_pubsub_polling_uses_dedicated_limiter():
    default_limiter = anyio.to_thread.current_default_thread_limiter()

    class _BlockingTaskService(_FakeTaskNotificationService):
        def __init__(self):
            super().__init__()
            self.entered = threading.Event()
            self.release = threading.Event()

        def get_message(self, timeout=0.5):
            self.entered.set()
            self.release.wait(timeout=2)
            return None

    task_service = _BlockingTaskService()
    adapter = _make_adapter(task_service)
    request = ChatCompletionRequest(
        model="agent-one", messages=[{"role": "user", "content": "hello"}]
    )

    async def fake_run_agent(agent, message_request, schema):
        return SimpleNamespace(
            message_content="final answer",
            response_data=_usage_response(),
            agent_id="agent-id-1",
        )

    with patch(
        "agent_lab.interface.api.openai.adapter.run_agent",
        new=AsyncMock(side_effect=fake_run_agent),
    ):
        consumer = asyncio.create_task(
            _collect(
                await adapter.open_chat_completion_stream(request, "tenant", False)
            )
        )
        try:
            for _ in range(200):
                if task_service.entered.is_set():
                    break
                await asyncio.sleep(0.005)
            assert task_service.entered.is_set()
            assert default_limiter.borrowed_tokens == 0
        finally:
            task_service.release.set()
        await asyncio.wait_for(consumer, timeout=2)

    assert task_service.closed is True
