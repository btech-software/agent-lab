import logging
from typing import Literal

from limits import parse
from limits.storage import storage_from_string
from limits.strategies import FixedWindowRateLimiter

from agent_lab.domain.exceptions.base import RateLimitExceededError

logger = logging.getLogger(__name__)


class OpenAIRateLimiter:
    def __init__(
        self,
        enabled: bool,
        storage_uri: str,
        chat_limit: str = "60/minute",
        models_limit: str = "120/minute",
    ):
        self.enabled = enabled
        self._limits = {
            "chat": parse(chat_limit),
            "models": parse(models_limit),
        }
        self._limiter = FixedWindowRateLimiter(storage_from_string(storage_uri))

    def check(self, schema: str, action: Literal["chat", "models"]) -> None:
        if not self.enabled:
            return
        namespace = f"openai:{action}"
        try:
            allowed = self._limiter.hit(self._limits[action], schema, namespace)
        except Exception:
            logger.warning(
                "OpenAI rate limit storage failure for %s; failing open",
                action,
                exc_info=True,
            )
            return
        if not allowed:
            raise RateLimitExceededError()
