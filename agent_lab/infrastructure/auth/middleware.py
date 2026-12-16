import logging

from fastapi_keycloak_middleware.middleware import KeycloakMiddleware
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)


class GenericUnauthorizedKeycloakMiddleware(KeycloakMiddleware):
    """Keycloak middleware whose 401 bodies never carry internal error text."""

    def _unauthorized(
        self, detail: str, error: str | None = "invalid_token"
    ) -> JSONResponse:
        logger.info("Unauthorized request: %s", detail)
        return super()._unauthorized("Unauthorized", error)
