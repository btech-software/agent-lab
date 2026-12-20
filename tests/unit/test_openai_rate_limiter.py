import logging
from unittest.mock import patch

import pytest

from agent_lab.domain.exceptions.base import RateLimitExceededError
from agent_lab.services.openai_rate_limiter import OpenAIRateLimiter


def test_second_chat_request_in_same_minute_raises():
    limiter = OpenAIRateLimiter(
        enabled=True, storage_uri="memory://", chat_limit="1/minute"
    )
    limiter.check("tenant-a", "chat")
    with pytest.raises(RateLimitExceededError):
        limiter.check("tenant-a", "chat")


def test_another_tenant_still_passes():
    limiter = OpenAIRateLimiter(
        enabled=True, storage_uri="memory://", chat_limit="1/minute"
    )
    limiter.check("tenant-a", "chat")
    limiter.check("tenant-b", "chat")
    with pytest.raises(RateLimitExceededError):
        limiter.check("tenant-a", "chat")


def test_disabled_limiter_never_raises():
    limiter = OpenAIRateLimiter(
        enabled=False, storage_uri="memory://", chat_limit="1/minute"
    )
    for _ in range(3):
        limiter.check("tenant-a", "chat")


def test_container_returns_shared_limiter_instance():
    from agent_lab.core.container import Container

    container = Container()
    container.config.from_dict(
        {
            "broker": {"url": "memory://"},
            "rate_limit": {"enabled": True, "storage_uri": "memory://"},
        }
    )

    first = container.openai_rate_limiter()
    second = container.openai_rate_limiter()

    assert first is second


def test_storage_failure_logs_and_fails_open(caplog):
    limiter = OpenAIRateLimiter(
        enabled=True, storage_uri="memory://", chat_limit="1/minute"
    )
    with patch(
        "limits.strategies.FixedWindowRateLimiter.hit",
        side_effect=ConnectionError("redis down"),
    ):
        with caplog.at_level(logging.WARNING):
            limiter.check("tenant-a", "chat")
    assert "failing open" in caplog.text
