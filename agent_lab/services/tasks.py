import logging

import redis
from pydantic import BaseModel
from typing_extensions import Literal, Optional, Dict, Any

from agent_lab.services.stream_context import current_stream_id


class TaskProgress(BaseModel):
    """Model for task progress updates"""

    agent_id: str
    status: Literal["in_progress", "completed", "failed"]
    message_content: Optional[str] = None
    response_data: Optional[Dict[str, Any]] = None
    stream_id: Optional[str] = None
    delta: Optional[str] = None


class TaskNotificationService:
    """Service for Notification pub/sub operations"""

    def __init__(self, redis_url: str, channel: str = "task_updates"):
        self.redis_client = redis.StrictRedis.from_url(redis_url)
        self.pubsub = self.redis_client.pubsub()
        self.channel = channel
        self.logger = logging.getLogger(__name__)

    def publish_update(self, task_progress: TaskProgress):
        """Publish a task update to Redis"""
        stream_id = task_progress.stream_id or current_stream_id()
        if stream_id and task_progress.stream_id is None:
            task_progress = task_progress.model_copy(update={"stream_id": stream_id})
        message = task_progress.model_dump_json()
        self.redis_client.publish(self.channel, message)
        self.logger.debug(f"Published update for task {task_progress.agent_id}")

    def publish_delta(self, agent_id: str, delta: str) -> None:
        """Publish a streaming delta for the bound stream, if any"""
        stream_id = current_stream_id()
        if stream_id is None:
            return
        self.publish_update(
            TaskProgress(
                agent_id=agent_id,
                status="in_progress",
                delta=delta,
                stream_id=stream_id,
            )
        )

    def get_message(self, timeout: float = 0.5) -> Optional[dict]:
        """Fetch one message from the subscribed channel"""
        return self.pubsub.get_message(ignore_subscribe_messages=True, timeout=timeout)

    def subscribe(self):
        """Subscribe to the task updates channel"""
        self.pubsub.subscribe(self.channel)
        self.logger.info(f"Subscribed to channel: {self.channel}")

    def listen(self):
        """Listen for messages on the subscribed channel"""
        return self.pubsub.listen()

    def close(self):
        """Close Redis connections"""
        if self.pubsub.subscribed:
            self.pubsub.unsubscribe()
        self.pubsub.close()
        self.redis_client.close()
        self.logger.info("Redis connections closed")
