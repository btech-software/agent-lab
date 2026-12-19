import asyncio
import json
import logging
import time
from contextlib import suppress
from dataclasses import dataclass
from functools import partial
from typing import AsyncIterator, List, Optional
from uuid import uuid4

import anyio
from fastapi import HTTPException

from agent_lab.interface.api.messages.schema import MessageRequest
from agent_lab.interface.api.openai.errors import OpenAIRequestError
from agent_lab.interface.api.openai.schema import ChatCompletionRequest
from agent_lab.services.agent_types.base import run_agent
from agent_lab.services.agent_types.registry import AgentRegistry
from agent_lab.services.agents import AgentService
from agent_lab.services.messages import MessageService
from agent_lab.services.stream_context import bind_stream_id
from agent_lab.services.tasks import TaskNotificationService

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ChatCompletionChoice:
    index: int
    content: str
    finish_reason: str = "stop"


@dataclass(frozen=True)
class ChatCompletion:
    id: str
    created: int
    model: str
    choices: List[ChatCompletionChoice]
    usage: dict

    def to_response(self) -> dict:
        return {
            "id": self.id,
            "object": "chat.completion",
            "created": self.created,
            "model": self.model,
            "choices": [
                {
                    "index": choice.index,
                    "message": {
                        "role": "assistant",
                        "content": choice.content,
                        "refusal": None,
                        "annotations": [],
                    },
                    "logprobs": None,
                    "finish_reason": choice.finish_reason,
                }
                for choice in self.choices
            ],
            "usage": self.usage,
        }

    def stream_payloads(self, include_usage: bool) -> List[dict]:
        base = {
            "id": self.id,
            "object": "chat.completion.chunk",
            "created": self.created,
            "model": self.model,
        }
        payloads = [
            {
                **base,
                "choices": [
                    {
                        "index": choice.index,
                        "delta": {"role": "assistant", "content": ""},
                        "logprobs": None,
                        "finish_reason": None,
                    }
                    for choice in self.choices
                ],
            },
            {
                **base,
                "choices": [
                    {
                        "index": choice.index,
                        "delta": {"content": choice.content},
                        "logprobs": None,
                        "finish_reason": None,
                    }
                    for choice in self.choices
                ],
            },
            {
                **base,
                "choices": [
                    {
                        "index": choice.index,
                        "delta": {},
                        "logprobs": None,
                        "finish_reason": choice.finish_reason,
                    }
                    for choice in self.choices
                ],
            },
        ]
        if include_usage:
            payloads.append({**base, "choices": [], "usage": self.usage})
        return payloads


class OpenAIChatCompletionAdapter:
    """OpenAI Chat Completions adapter over the agent post-message flow.

    Owns its dependencies (agent lookup, agent execution, message persistence)
    instead of importing the messages HTTP endpoint, while preserving its
    behaviour: persist the human message, run the agent, persist the assistant
    reply, and roll back the human message when execution fails.

    The OpenAI `model` value is the target agent's `agent_name`.
    """

    def __init__(
        self,
        agent_service: AgentService,
        agent_registry: AgentRegistry,
        message_service: MessageService,
        task_notification_service: TaskNotificationService,
    ) -> None:
        self.agent_service = agent_service
        self.agent_registry = agent_registry
        self.message_service = message_service
        self.task_notification_service = task_notification_service

    async def create_chat_completion(
        self, request: ChatCompletionRequest, schema: str
    ) -> ChatCompletion:
        try:
            prompt = request.prompt_content()
        except ValueError as error:
            raise OpenAIRequestError(str(error), param="messages") from error

        agent = self._resolve_agent_by_name(request.model, schema)
        matching_agent = self.agent_registry.get_agent(agent.agent_type)
        message_request = MessageRequest(
            agent_id=agent.id,
            message_role="human",
            message_content=prompt,
        )

        human_message = self.message_service.create_message(
            message_role=message_request.message_role,
            message_content=message_request.message_content,
            agent_id=message_request.agent_id,
            attachment_id=message_request.attachment_id,
            schema=schema,
        )

        assistant_messages = []
        try:
            for _ in range(request.n):
                processed_message = await run_agent(
                    matching_agent, message_request, schema
                )
                assistant_messages.append(
                    self.message_service.create_message(
                        message_role="assistant",
                        message_content=processed_message.message_content,
                        response_data=processed_message.response_data,
                        agent_id=processed_message.agent_id,
                        replies_to=human_message,
                        schema=schema,
                    )
                )
            return ChatCompletion(
                id=f"chatcmpl-{assistant_messages[0].id}",
                created=int(time.time()),
                model=request.model,
                choices=[
                    ChatCompletionChoice(index=index, content=message.message_content)
                    for index, message in enumerate(assistant_messages)
                ],
                usage=_aggregate_usage(assistant_messages),
            )
        except Exception:
            self._cleanup_messages(human_message, assistant_messages, schema)
            raise

    async def open_chat_completion_stream(
        self, request: ChatCompletionRequest, schema: str, include_usage: bool
    ) -> AsyncIterator[dict]:
        try:
            prompt = request.prompt_content()
        except ValueError as error:
            raise OpenAIRequestError(str(error), param="messages") from error

        agent = self._resolve_agent_by_name(request.model, schema)
        matching_agent = self.agent_registry.get_agent(agent.agent_type)
        message_request = MessageRequest(
            agent_id=agent.id,
            message_role="human",
            message_content=prompt,
        )
        human_message = self.message_service.create_message(
            message_role=message_request.message_role,
            message_content=message_request.message_content,
            agent_id=message_request.agent_id,
            attachment_id=message_request.attachment_id,
            schema=schema,
        )
        try:
            self.task_notification_service.subscribe()
        except Exception:
            self._cleanup_messages(human_message, [], schema)
            raise

        return self._stream_completion(
            request=request,
            schema=schema,
            include_usage=include_usage,
            agent=agent,
            matching_agent=matching_agent,
            message_request=message_request,
            human_message=human_message,
        )

    async def _stream_completion(
        self,
        *,
        request: ChatCompletionRequest,
        schema: str,
        include_usage: bool,
        agent,
        matching_agent,
        message_request: MessageRequest,
        human_message,
    ) -> AsyncIterator[dict]:
        completion_id = f"chatcmpl-{human_message.id}"
        created = int(time.time())
        assistant_messages = []
        try:
            for index in range(request.n):
                stream_id = f"{human_message.id}-{index}-{uuid4().hex}"
                run_task = asyncio.create_task(
                    _run_agent_with_stream(
                        matching_agent, message_request, schema, stream_id
                    )
                )
                delta_seen = False
                try:
                    while True:
                        task_was_done = run_task.done()
                        raw_message = await anyio.to_thread.run_sync(
                            partial(
                                self.task_notification_service.get_message,
                                timeout=0.5,
                            )
                        )
                        if raw_message is not None:
                            data = _decode_pubsub_data(raw_message)
                            if (
                                data is not None
                                and data.get("stream_id") == stream_id
                                and data.get("agent_id") == agent.id
                            ):
                                delta = data.get("delta")
                                if isinstance(delta, str) and delta:
                                    delta_seen = True
                                    yield _content_chunk(
                                        completion_id,
                                        created,
                                        request.model,
                                        index,
                                        delta,
                                    )
                        if raw_message is None and task_was_done and run_task.done():
                            break
                    processed_message = await run_task
                finally:
                    if not run_task.done():
                        run_task.cancel()
                        with suppress(asyncio.CancelledError):
                            await run_task

                assistant_message = self.message_service.create_message(
                    message_role="assistant",
                    message_content=processed_message.message_content,
                    response_data=processed_message.response_data,
                    agent_id=processed_message.agent_id,
                    replies_to=human_message,
                    schema=schema,
                )
                assistant_messages.append(assistant_message)
                if not delta_seen and processed_message.message_content is not None:
                    yield _content_chunk(
                        completion_id,
                        created,
                        request.model,
                        index,
                        processed_message.message_content,
                    )
                yield _finish_chunk(completion_id, created, request.model, index)
            if include_usage:
                yield {
                    "id": completion_id,
                    "object": "chat.completion.chunk",
                    "created": created,
                    "model": request.model,
                    "choices": [],
                    "usage": _aggregate_usage(assistant_messages),
                }
        except Exception as error:
            self._cleanup_messages(human_message, assistant_messages, schema)
            yield _stream_error_payload(error)
        except BaseException:
            self._cleanup_messages(human_message, assistant_messages, schema)
            raise
        finally:
            try:
                self.task_notification_service.close()
            except Exception:
                logger.exception("failed to close task notification subscription")

    def _cleanup_messages(self, human_message, assistant_messages, schema: str) -> None:
        for message in assistant_messages:
            try:
                self.message_service.delete_message_by_id(message.id, schema)
            except Exception:
                logger.exception("failed to roll back assistant message %s", message.id)
        try:
            self.message_service.delete_message_by_id(human_message.id, schema)
        except Exception:
            logger.exception("failed to roll back human message %s", human_message.id)

    def _resolve_agent_by_name(self, model_name: str, schema: str):
        return self.agent_service.get_agent_by_name(model_name, schema)


async def _run_agent_with_stream(agent, message_request, schema: str, stream_id: str):
    with bind_stream_id(stream_id):
        return await run_agent(agent, message_request, schema)


def _decode_pubsub_data(message) -> Optional[dict]:
    if not isinstance(message, dict):
        return None
    data = message.get("data")
    if data is None:
        data = message
    if isinstance(data, (bytes, bytearray)):
        try:
            data = data.decode()
        except UnicodeDecodeError:
            return None
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except json.JSONDecodeError:
            return None
    if not isinstance(data, dict):
        return None
    return data


def _content_chunk(
    completion_id: str, created: int, model: str, index: int, content: str
) -> dict:
    return {
        "id": completion_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": model,
        "choices": [
            {
                "index": index,
                "delta": {"content": content},
                "logprobs": None,
                "finish_reason": None,
            }
        ],
    }


def _finish_chunk(completion_id: str, created: int, model: str, index: int) -> dict:
    return {
        "id": completion_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": model,
        "choices": [
            {
                "index": index,
                "delta": {},
                "logprobs": None,
                "finish_reason": "stop",
            }
        ],
    }


def _stream_error_payload(error: Exception) -> dict:
    if isinstance(error, OpenAIRequestError):
        return {
            "error": {
                "message": error.message,
                "type": "invalid_request_error",
                "param": error.param,
                "code": error.code,
            }
        }
    if isinstance(error, HTTPException):
        status_code = error.status_code
        detail = error.detail if isinstance(error.detail, str) else str(error.detail)
        if status_code >= 500:
            logger.warning("OpenAI stream error %s: %s", status_code, detail)
            message = (
                "Internal server error."
                if status_code == 500
                else "Upstream language model provider error."
            )
            return {
                "error": {
                    "message": message,
                    "type": "server_error",
                    "param": None,
                    "code": "server_error",
                }
            }
        if status_code == 429:
            return {
                "error": {
                    "message": detail,
                    "type": "rate_limit_error",
                    "param": None,
                    "code": "rate_limit_exceeded",
                }
            }
        if status_code in (401, 403):
            return {
                "error": {
                    "message": detail,
                    "type": "authentication_error",
                    "param": None,
                    "code": "authentication_error",
                }
            }
        return {
            "error": {
                "message": detail,
                "type": "invalid_request_error",
                "param": None,
                "code": "invalid_request",
            }
        }
    logger.exception("OpenAI chat completion stream failed")
    return {
        "error": {
            "message": "Internal server error.",
            "type": "server_error",
            "param": None,
            "code": "internal_error",
        }
    }


def _aggregate_usage(assistant_messages) -> dict:
    prompt_tokens = 0
    completion_tokens = 0
    for index, message in enumerate(assistant_messages):
        usage = _extract_usage(message.response_data)
        if index == 0:
            prompt_tokens = usage["prompt_tokens"]
        completion_tokens += usage["completion_tokens"]
    return {
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
    }


def _safe_int(value) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _extract_usage(response_data) -> dict:
    empty = {"prompt_tokens": 0, "completion_tokens": 0}
    if not isinstance(response_data, dict):
        return empty
    messages = response_data.get("messages")
    if not isinstance(messages, list):
        return empty
    for item in reversed(messages):
        if not isinstance(item, dict):
            continue
        usage_metadata = item.get("usage_metadata")
        if isinstance(usage_metadata, dict):
            if "input_tokens" in usage_metadata and "output_tokens" in usage_metadata:
                return {
                    "prompt_tokens": _safe_int(usage_metadata["input_tokens"]),
                    "completion_tokens": _safe_int(usage_metadata["output_tokens"]),
                }
        response_metadata = item.get("response_metadata")
        token_usage = (
            response_metadata.get("token_usage")
            if isinstance(response_metadata, dict)
            else None
        )
        if (
            isinstance(token_usage, dict)
            and {
                "prompt_tokens",
                "completion_tokens",
            }
            <= token_usage.keys()
        ):
            return {
                "prompt_tokens": _safe_int(token_usage["prompt_tokens"]),
                "completion_tokens": _safe_int(token_usage["completion_tokens"]),
            }
    return empty
