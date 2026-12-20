import logging
from typing import Optional

from fastapi import HTTPException
from fastapi.responses import JSONResponse

from agent_lab.domain.repositories.agents import AgentNotFoundError

logger = logging.getLogger(__name__)


class OpenAIRequestError(Exception):
    """Request-level failure rendered in the OpenAI error envelope."""

    def __init__(
        self,
        message: str,
        *,
        param: Optional[str] = None,
        code: Optional[str] = "invalid_request",
    ) -> None:
        super().__init__(message)
        self.message = message
        self.param = param
        self.code = code


def openai_error_response(
    status_code: int,
    message: str,
    *,
    error_type: str = "invalid_request_error",
    param: Optional[str] = None,
    code: Optional[str] = None,
) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "message": message,
                "type": error_type,
                "param": param,
                "code": code,
            }
        },
    )


def openai_http_error_response(
    exc: HTTPException, model: Optional[str] = None
) -> JSONResponse:
    if isinstance(exc, AgentNotFoundError) and model is not None:
        return openai_error_response(
            404,
            f"The model `{model}` does not exist or you do not have access to it.",
            param="model",
            code="model_not_found",
        )

    status_code = exc.status_code
    message = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    if status_code >= 500:
        logger.warning(
            "OpenAI HTTP error %s for model %r: %s", status_code, model, message
        )
        client_message = (
            "Internal server error."
            if status_code == 500
            else "Upstream language model provider error."
        )
        return openai_error_response(
            status_code,
            client_message,
            error_type="server_error",
            code="server_error",
        )
    if status_code == 429:
        return openai_error_response(
            status_code,
            message,
            error_type="rate_limit_error",
            code="rate_limit_exceeded",
        )
    if status_code in (401, 403):
        return openai_error_response(
            status_code,
            message,
            error_type="authentication_error",
            code="authentication_error",
        )
    return openai_error_response(status_code, message, code="invalid_request")
