import json
import logging
from typing import Annotated, AsyncIterator

from anyio import to_thread

from dependency_injector.wiring import inject, Provide
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.security import HTTPBearer
from fastapi_keycloak_middleware import get_user
from pydantic import ValidationError

from agent_lab.core.container import Container
from agent_lab.infrastructure.auth.schema import User
from agent_lab.infrastructure.auth.user import get_schema
from agent_lab.interface.api.openai.adapter import OpenAIChatCompletionAdapter
from agent_lab.interface.api.openai.errors import (
    OpenAIRequestError,
    openai_error_response,
    openai_http_error_response,
)
from agent_lab.interface.api.openai.models_adapter import OpenAIModelsAdapter
from agent_lab.interface.api.openai.schema import ChatCompletionRequest
from agent_lab.services.openai_rate_limiter import OpenAIRateLimiter

logger = logging.getLogger(__name__)
router = APIRouter()
bearer_scheme = HTTPBearer()


@router.get(
    "/models",
    dependencies=[Depends(bearer_scheme)],
    operation_id="list_openai_models",
    summary="List available models",
    description="""
    OpenAI-compatible models endpoint backed by configured Agent-Lab agents.

    Each agent is returned as an OpenAI model object whose id is the agent
    name, ready to be passed as `model` to `POST /v1/chat/completions`.
    """,
)
@inject
async def list_models(
    openai_models_adapter: Annotated[
        OpenAIModelsAdapter,
        Depends(Provide[Container.openai_models_adapter]),
    ],
    openai_rate_limiter: Annotated[
        OpenAIRateLimiter,
        Depends(Provide[Container.openai_rate_limiter]),
    ],
    user: Annotated[User, Depends(get_user)],
):
    schema = get_schema(user.id if user is not None else None)
    try:
        await to_thread.run_sync(openai_rate_limiter.check, schema, "models")
    except HTTPException as error:
        return openai_http_error_response(error)
    try:
        models = openai_models_adapter.list_models(schema)
    except HTTPException as error:
        return openai_http_error_response(error)
    except Exception:
        logger.exception("model listing failed")
        return openai_error_response(
            500,
            "Internal server error.",
            error_type="server_error",
            code="internal_error",
        )
    return JSONResponse(models.model_dump())


@router.post(
    "/chat/completions",
    dependencies=[Depends(bearer_scheme)],
    operation_id="create_chat_completion",
    summary="Create a chat completion",
    description="""
    OpenAI-compatible chat completions endpoint backed by an Agent-Lab agent.

    The `model` field is the target agent name. The latest user message (with
    any system/developer instructions prepended) is posted to the agent through
    the same persistence and execution flow as the messages API.
    """,
)
@inject
async def create_chat_completion(
    request: Request,
    openai_chat_completion_adapter: Annotated[
        OpenAIChatCompletionAdapter,
        Depends(Provide[Container.openai_chat_completion_adapter]),
    ],
    openai_rate_limiter: Annotated[
        OpenAIRateLimiter,
        Depends(Provide[Container.openai_rate_limiter]),
    ],
    user: Annotated[User, Depends(get_user)],
):
    try:
        payload = await request.json()
    except ValueError:
        return openai_error_response(
            400,
            "We could not parse the JSON body of your request.",
            code="invalid_json",
        )

    try:
        chat_request = ChatCompletionRequest.model_validate(payload)
    except ValidationError as error:
        return _validation_error_response(error)

    schema = get_schema(user.id if user is not None else None)
    try:
        await to_thread.run_sync(openai_rate_limiter.check, schema, "chat")
    except HTTPException as error:
        return openai_http_error_response(error)
    try:
        if chat_request.stream:
            include_usage = bool(
                chat_request.stream_options
                and chat_request.stream_options.include_usage
            )
            payloads = await openai_chat_completion_adapter.open_chat_completion_stream(
                chat_request, schema, include_usage
            )
        else:
            completion = await openai_chat_completion_adapter.create_chat_completion(
                chat_request, schema
            )
    except OpenAIRequestError as error:
        return openai_error_response(
            400, error.message, param=error.param, code=error.code
        )
    except HTTPException as error:
        return openai_http_error_response(error, chat_request.model)
    except Exception:
        logger.exception("chat completion failed for model %r", chat_request.model)
        return openai_error_response(
            500,
            "Internal server error.",
            error_type="server_error",
            code="internal_error",
        )

    if chat_request.stream:
        return StreamingResponse(
            _sse_events(payloads),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )
    return JSONResponse(completion.to_response())


def _validation_error_response(error: ValidationError) -> JSONResponse:
    first = error.errors()[0]
    location = [str(part) for part in first.get("loc", ()) if part not in ("body",)]
    param = ".".join(location) or None
    if first.get("type") == "missing":
        message = f"Missing required parameter: '{param}'."
        code = "missing_required_parameter"
    else:
        message = f"Invalid value for '{param or 'body'}': {first.get('msg')}."
        code = "invalid_value"
    return openai_error_response(400, message, param=param, code=code)


class _SSEEventStream:
    def __init__(self, payloads: AsyncIterator[dict]) -> None:
        self._payload_iterator = payloads.__aiter__()
        self._done = False
        self._closed = False

    def __aiter__(self):
        return self

    async def __anext__(self) -> str:
        if self._done:
            raise StopAsyncIteration
        try:
            payload = await self._payload_iterator.__anext__()
        except StopAsyncIteration:
            self._done = True
            await self.aclose()
            return "data: [DONE]\n\n"
        except BaseException:
            await self.aclose()
            raise
        return f"data: {json.dumps(payload, separators=(',', ':'))}\n\n"

    async def aclose(self) -> None:
        if self._closed:
            return
        self._closed = True
        aclose = getattr(self._payload_iterator, "aclose", None)
        if aclose is not None:
            await aclose()


def _sse_events(payloads: AsyncIterator[dict]) -> AsyncIterator[str]:
    return _SSEEventStream(payloads)
