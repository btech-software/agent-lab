import logging
import math
import time

from anyio import to_thread
from limits import parse
from limits.storage import storage_from_string
from limits.strategies import FixedWindowRateLimiter
from starlette.datastructures import MutableHeaders
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)

SECURITY_HEADERS: dict[str, str] = {
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": (
        "frame-ancestors 'none'; object-src 'none'; base-uri 'self'"
    ),
}


class SecurityHeadersMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                for name, value in SECURITY_HEADERS.items():
                    headers.setdefault(name, value)
            await send(message)

        await self.app(scope, receive, send_with_headers)


class _BodyTooLarge(Exception):
    pass


def _is_body_too_large(exc: BaseException) -> bool:
    if isinstance(exc, _BodyTooLarge):
        return True
    if isinstance(exc, BaseExceptionGroup):
        return any(_is_body_too_large(inner) for inner in exc.exceptions)
    return False


class MaxBodySizeMiddleware:
    def __init__(self, app, default_max_bytes: int, path_limits: dict[str, int]):
        self.app = app
        self.default_max_bytes = default_max_bytes
        self.path_limits = path_limits

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        limit = self.path_limits.get(scope["path"], self.default_max_bytes)
        declared = dict(scope["headers"]).get(b"content-length")
        if declared is not None and declared.isdigit() and int(declared) > limit:
            return await self._reject(limit, scope, receive, send)
        received = 0
        started = False
        exceeded = False

        async def counting_receive():
            nonlocal received, exceeded
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > limit:
                    exceeded = True
                    raise _BodyTooLarge()
            return message

        async def tracking_send(message):
            nonlocal started
            if exceeded:
                return
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, counting_receive, tracking_send)
        except BaseException as exc:
            if not exceeded and not _is_body_too_large(exc):
                raise
            if started:
                raise
        if exceeded and not started:
            await self._reject(limit, scope, receive, send)

    @staticmethod
    async def _reject(limit, scope, receive, send):
        response = JSONResponse(
            {
                "detail": (
                    f"Request body exceeds the maximum allowed size of {limit} bytes"
                )
            },
            status_code=413,
        )
        await response(scope, receive, send)


class RateLimitMiddleware:
    def __init__(self, app, rules: dict[str, str], storage_uri: str):
        self.app = app
        self.limiter = FixedWindowRateLimiter(storage_from_string(storage_uri))
        self.parsed = {path: parse(value) for path, value in rules.items()}

    async def __call__(self, scope, receive, send):
        path = scope["path"] if scope["type"] == "http" else None
        item = self.parsed.get(path)
        if item is None:
            return await self.app(scope, receive, send)
        client = scope.get("client")
        identifier = client[0] if client else "unknown"
        try:
            allowed = await to_thread.run_sync(self.limiter.hit, item, identifier, path)
            reset, remaining = await to_thread.run_sync(
                self.limiter.get_window_stats, item, identifier, path
            )
        except Exception:
            logger.warning(
                "Rate limit storage failure on %s; failing open", path, exc_info=True
            )
            return await self.app(scope, receive, send)
        rate_headers = {
            "X-RateLimit-Limit": str(item.amount),
            "X-RateLimit-Remaining": str(remaining),
            "X-RateLimit-Reset": str(int(reset)),
        }
        if not allowed:
            response = JSONResponse(
                {"detail": "Too many requests"},
                status_code=429,
                headers={
                    **rate_headers,
                    "Retry-After": str(max(1, math.ceil(reset - time.time()))),
                },
            )
            return await response(scope, receive, send)

        async def send_with_rate_headers(message):
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                for name, value in rate_headers.items():
                    headers[name] = value
            await send(message)

        await self.app(scope, receive, send_with_rate_headers)
