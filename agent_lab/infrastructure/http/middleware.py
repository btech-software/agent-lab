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

HTTP_RESPONSE_START = "http.response.start"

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
            if message["type"] == HTTP_RESPONSE_START:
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


def _declared_too_large(scope, limit: int) -> bool:
    declared = dict(scope["headers"]).get(b"content-length")
    return declared is not None and declared.isdigit() and int(declared) > limit


class _BodyGuard:
    """Per-request receive/send wrappers that count body bytes against a limit
    and drop downstream response messages once the limit was exceeded."""

    def __init__(self, receive, send, limit: int):
        self._receive = receive
        self._send = send
        self.limit = limit
        self.received = 0
        self.started = False
        self.exceeded = False

    async def receive(self):
        message = await self._receive()
        if message["type"] == "http.request":
            self.received += len(message.get("body", b""))
            if self.received > self.limit:
                self.exceeded = True
                raise _BodyTooLarge()
        return message

    async def send(self, message):
        if self.exceeded:
            return
        if message["type"] == HTTP_RESPONSE_START:
            self.started = True
        await self._send(message)


class MaxBodySizeMiddleware:
    def __init__(self, app, default_max_bytes: int, path_limits: dict[str, int]):
        self.app = app
        self.default_max_bytes = default_max_bytes
        self.path_limits = path_limits

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        limit = self.path_limits.get(scope["path"], self.default_max_bytes)
        if _declared_too_large(scope, limit):
            return await self._reject(limit, scope, receive, send)
        guard = _BodyGuard(receive, send, limit)
        try:
            await self.app(scope, guard.receive, guard.send)
        except BaseException as exc:
            if guard.started or not (guard.exceeded or _is_body_too_large(exc)):
                raise
        if guard.exceeded and not guard.started:
            await self._reject(limit, scope, receive, send)

    @staticmethod
    async def _reject(limit, scope, receive, send):
        message = f"Request body exceeds the maximum allowed size of {limit} bytes"
        if scope.get("path", "").startswith("/v1/"):
            payload = {
                "error": {
                    "message": message,
                    "type": "invalid_request_error",
                    "param": None,
                    "code": "request_too_large",
                }
            }
        else:
            payload = {"detail": message}
        response = JSONResponse(payload, status_code=413)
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
            if message["type"] == HTTP_RESPONSE_START:
                headers = MutableHeaders(scope=message)
                for name, value in rate_headers.items():
                    headers[name] = value
            await send(message)

        await self.app(scope, receive, send_with_rate_headers)
