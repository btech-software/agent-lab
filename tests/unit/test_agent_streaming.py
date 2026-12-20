from types import SimpleNamespace
from unittest.mock import MagicMock

from agent_lab.services.agent_types.base import AgentBase
from agent_lab.services.stream_context import bind_stream_id


class _DummyAgent(AgentBase):
    def __init__(self):
        self.task_notification_service = MagicMock()

    def create_default_settings(self, agent_id: str, schema: str):
        pass

    def get_input_params(self, message_request, schema: str) -> dict:
        return {}

    def process_message(self, message_request, schema: str):
        raise NotImplementedError


class _FakeWorkflow:
    def __init__(self, chunks, state_values):
        self.chunks = chunks
        self.state_values = state_values
        self.invoke_calls = []
        self.stream_calls = []
        self.get_state_calls = []

    def invoke(self, inputs, config):
        self.invoke_calls.append((inputs, config))
        return self.state_values

    def stream(self, inputs, config, stream_mode=None):
        self.stream_calls.append((inputs, config, stream_mode))
        for chunk in self.chunks:
            yield chunk, {}

    def get_state(self, config):
        self.get_state_calls.append(config)
        return SimpleNamespace(values=self.state_values)


def _chunk(content):
    return SimpleNamespace(content=content)


def test_invoke_workflow_publishes_deltas_when_stream_bound():
    agent = _DummyAgent()
    state_values = {"messages": [{"content": "hello"}]}
    workflow = _FakeWorkflow(
        [_chunk("hel"), _chunk("lo"), _chunk("")],
        state_values,
    )
    inputs = {"messages": [("user", "hi")]}
    config = {"configurable": {"thread_id": "agent-1"}}

    with bind_stream_id("stream-1"):
        result = agent.invoke_workflow(workflow, inputs, config, "agent-1")

    assert result == state_values
    assert workflow.invoke_calls == []
    assert workflow.stream_calls == [(inputs, config, "messages")]
    assert workflow.get_state_calls == [config]
    assert [
        call.args
        for call in agent.task_notification_service.publish_delta.call_args_list
    ] == [("agent-1", "hel"), ("agent-1", "lo")]


def test_invoke_workflow_uses_invoke_when_no_stream_context():
    agent = _DummyAgent()
    state_values = {"messages": [{"content": "hello"}]}
    workflow = _FakeWorkflow([_chunk("hel"), _chunk("lo")], state_values)
    inputs = {"messages": [("user", "hi")]}
    config = {"configurable": {"thread_id": "agent-1"}}

    result = agent.invoke_workflow(workflow, inputs, config, "agent-1")

    assert result == state_values
    assert workflow.invoke_calls == [(inputs, config)]
    assert workflow.stream_calls == []
    agent.task_notification_service.publish_delta.assert_not_called()


def test_invoke_workflow_forwards_chunks_from_all_graph_nodes():
    class _MultiNodeWorkflow(_FakeWorkflow):
        def __init__(self, events, state_values):
            super().__init__([], state_values)
            self.events = events

        def stream(self, inputs, config, stream_mode=None):
            self.stream_calls.append((inputs, config, stream_mode))
            for chunk, metadata in self.events:
                yield chunk, metadata

    agent = _DummyAgent()
    state_values = {"messages": [{"content": "final answer"}]}
    workflow = _MultiNodeWorkflow(
        [
            (_chunk("plan "), {"langgraph_node": "planner"}),
            (_chunk("final answer"), {"langgraph_node": "responder"}),
        ],
        state_values,
    )
    inputs = {"messages": [("user", "hi")]}
    config = {"configurable": {"thread_id": "agent-1"}}

    with bind_stream_id("stream-1"):
        result = agent.invoke_workflow(workflow, inputs, config, "agent-1")

    assert result == state_values
    assert [
        call.args
        for call in agent.task_notification_service.publish_delta.call_args_list
    ] == [("agent-1", "plan "), ("agent-1", "final answer")]


def test_chunk_text_joins_text_blocks_and_ignores_others():
    agent = _DummyAgent()

    assert (
        agent._chunk_text(
            _chunk(
                [
                    {"type": "text", "text": "hel"},
                    {"type": "tool_use", "text": "ignored"},
                    {"type": "text", "text": "lo"},
                ]
            )
        )
        == "hello"
    )
    assert agent._chunk_text(_chunk(None)) == ""
