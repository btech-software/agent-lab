from unittest.mock import MagicMock, patch

import pytest
from pydantic import ValidationError

from agent_lab.services.stream_context import bind_stream_id
from agent_lab.services.tasks import TaskNotificationService, TaskProgress


class TestTaskProgress:
    def test_create_in_progress(self):
        tp = TaskProgress(
            agent_id="agent-1",
            status="in_progress",
        )
        assert tp.agent_id == "agent-1"
        assert tp.status == "in_progress"
        assert tp.message_content is None
        assert tp.response_data is None

    def test_create_completed(self):
        tp = TaskProgress(
            agent_id="agent-1",
            status="completed",
            message_content="Done",
            response_data={"key": "value"},
        )
        assert tp.status == "completed"
        assert tp.message_content == "Done"
        assert tp.response_data == {"key": "value"}

    def test_create_failed(self):
        tp = TaskProgress(agent_id="agent-1", status="failed")
        assert tp.status == "failed"

    def test_invalid_status(self):
        with pytest.raises(ValidationError):
            TaskProgress(agent_id="agent-1", status="invalid_status")

    def test_model_dump_json(self):
        tp = TaskProgress(
            agent_id="agent-1",
            status="completed",
            message_content="Done",
        )
        json_str = tp.model_dump_json()
        assert "agent-1" in json_str
        assert "completed" in json_str
        assert "Done" in json_str


class TestTaskNotificationService:
    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_init_default_channel(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")

        assert service.channel == "task_updates"
        mock_redis_from_url.assert_called_once_with("redis://localhost:6379")

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_init_custom_channel(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(
            redis_url="redis://localhost:6379", channel="custom_channel"
        )

        assert service.channel == "custom_channel"

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_publish_update(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")
        tp = TaskProgress(agent_id="agent-1", status="completed")

        service.publish_update(tp)

        mock_client.publish.assert_called_once_with(
            "task_updates", tp.model_dump_json()
        )

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_publish_update_includes_bound_stream_id(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")
        tp = TaskProgress(agent_id="a", status="completed")

        with bind_stream_id("stream-1"):
            service.publish_update(tp)

        mock_client.publish.assert_called_once_with(
            "task_updates",
            tp.model_copy(update={"stream_id": "stream-1"}).model_dump_json(),
        )
        assert '"stream_id":"stream-1"' in mock_client.publish.call_args[0][1]

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_publish_update_keeps_explicit_stream_id(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")
        tp = TaskProgress(agent_id="a", status="completed", stream_id="explicit")

        with bind_stream_id("stream-1"):
            service.publish_update(tp)

        assert '"stream_id":"explicit"' in mock_client.publish.call_args[0][1]

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_publish_delta_noop_without_bound_stream(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")
        service.publish_delta("agent-1", "hi")

        mock_client.publish.assert_not_called()

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_publish_delta_publishes_inside_bound_stream(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")
        with bind_stream_id("stream-1"):
            service.publish_delta("agent-1", "hi")

        message = mock_client.publish.call_args[0][1]
        assert '"status":"in_progress"' in message
        assert '"delta":"hi"' in message
        assert '"stream_id":"stream-1"' in message
        assert '"agent_id":"agent-1"' in message

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_get_message_delegates_to_pubsub(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_pubsub = MagicMock()
        mock_pubsub.get_message.return_value = {"type": "message", "data": b"x"}
        mock_client.pubsub.return_value = mock_pubsub
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")
        result = service.get_message(timeout=0.25)

        mock_pubsub.get_message.assert_called_once_with(
            ignore_subscribe_messages=True, timeout=0.25
        )
        assert result == {"type": "message", "data": b"x"}

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_close_skips_unsubscribe_when_not_subscribed(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_pubsub = MagicMock()
        mock_pubsub.subscribed = False
        mock_client.pubsub.return_value = mock_pubsub
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")
        service.close()

        mock_pubsub.unsubscribe.assert_not_called()
        mock_pubsub.close.assert_called_once()
        mock_client.close.assert_called_once()

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_subscribe(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_pubsub = MagicMock()
        mock_client.pubsub.return_value = mock_pubsub
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")
        service.subscribe()

        mock_pubsub.subscribe.assert_called_once_with("task_updates")

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_listen(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_pubsub = MagicMock()
        mock_pubsub.listen.return_value = iter([{"type": "message", "data": b"test"}])
        mock_client.pubsub.return_value = mock_pubsub
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")
        result = service.listen()

        assert result is not None

    @patch("agent_lab.services.tasks.redis.StrictRedis.from_url")
    def test_close(self, mock_redis_from_url):
        mock_client = MagicMock()
        mock_pubsub = MagicMock()
        mock_client.pubsub.return_value = mock_pubsub
        mock_redis_from_url.return_value = mock_client

        service = TaskNotificationService(redis_url="redis://localhost:6379")
        service.close()

        mock_pubsub.unsubscribe.assert_called_once()
        mock_pubsub.close.assert_called_once()
        mock_client.close.assert_called_once()
