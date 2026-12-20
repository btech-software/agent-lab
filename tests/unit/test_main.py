import os
import re
import time
from unittest.mock import MagicMock, patch

import pytest
from fastapi import APIRouter, FastAPI, HTTPException, Request, Response
from fastapi.testclient import TestClient

from agent_lab.app_factory import (
    DEFAULT_MAX_BODY_BYTES,
    OPENAI_CHAT_MAX_BODY_BYTES,
    UPLOAD_MAX_BODY_BYTES,
    RouterMount,
    _setup_spa_fallback,
    _spa_auth_exclude_pattern,
    setup_auth,
    setup_middleware,
)
from agent_lab.infrastructure.http.middleware import (
    SECURITY_HEADERS,
    MaxBodySizeMiddleware,
    RateLimitMiddleware,
)
from agent_lab.main import app


@pytest.fixture
def client():
    return TestClient(app)


def _auth_headers():
    return {"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"}


def _cors_app(cors_config: dict | None) -> FastAPI:
    config = {"broker": {"url": "memory://"}, "rate_limit": {"enabled": False}}
    if cors_config is not None:
        config["cors"] = cors_config
    container = MagicMock()
    container.config.return_value = config
    app = FastAPI()

    @app.get("/ping")
    def ping():
        return {"ok": True}

    setup_middleware(container, app)
    return app


class TestCors:
    def test_no_cors_headers_when_allowlist_absent(self):
        client = TestClient(_cors_app(None))
        response = client.get("/ping", headers={"Origin": "https://attacker.com"})
        assert "access-control-allow-origin" not in response.headers

    def test_allowed_origin_is_echoed_with_credentials(self):
        client = TestClient(_cors_app({"allow_origins": ["https://app.example.com"]}))
        response = client.get("/ping", headers={"Origin": "https://app.example.com"})
        assert (
            response.headers["access-control-allow-origin"] == "https://app.example.com"
        )
        assert response.headers["access-control-allow-credentials"] == "true"

    def test_lookalike_origin_not_echoed(self):
        client = TestClient(_cors_app({"allow_origins": ["https://app.example.com"]}))
        response = client.get(
            "/ping", headers={"Origin": "https://app.example.com.evil.com"}
        )
        assert "access-control-allow-origin" not in response.headers

    def test_null_origin_not_echoed(self):
        client = TestClient(_cors_app({"allow_origins": ["https://app.example.com"]}))
        response = client.get("/ping", headers={"Origin": "null"})
        assert "access-control-allow-origin" not in response.headers

    def test_preflight_from_unlisted_origin_rejected(self):
        client = TestClient(_cors_app({"allow_origins": ["https://app.example.com"]}))
        response = client.options(
            "/ping",
            headers={
                "Origin": "https://attacker.com",
                "Access-Control-Request-Method": "GET",
            },
        )
        assert response.status_code == 400
        assert "access-control-allow-origin" not in response.headers

    def test_wildcard_origin_rejected_at_boot(self):
        with pytest.raises(ValueError, match="explicit origins"):
            _cors_app({"allow_origins": ["*"]})


def _limited_cors_app() -> FastAPI:
    config = {
        "broker": {"url": "memory://"},
        "rate_limit": {"enabled": True, "storage_uri": "memory://"},
        "cors": {"allow_origins": ["https://app.example.com"]},
    }
    container = MagicMock()
    container.config.return_value = config
    application = FastAPI()

    @application.post("/auth/login")
    async def login(request: Request):
        return {"n": len(await request.body())}

    setup_middleware(container, application)
    return application


class TestCorsOrdering:
    ORIGIN = {"Origin": "https://app.example.com"}

    def test_preflights_do_not_consume_rate_limit(self):
        client = TestClient(_limited_cors_app())
        for _ in range(11):
            response = client.options(
                "/auth/login",
                headers={**self.ORIGIN, "Access-Control-Request-Method": "POST"},
            )
            assert response.status_code == 200
        statuses = [
            client.post("/auth/login", headers=self.ORIGIN).status_code
            for _ in range(10)
        ]
        assert 429 not in statuses

    def test_429_carries_cors_header(self):
        client = TestClient(_limited_cors_app())
        responses = [client.post("/auth/login", headers=self.ORIGIN) for _ in range(11)]
        assert responses[10].status_code == 429
        assert (
            responses[10].headers["access-control-allow-origin"]
            == "https://app.example.com"
        )

    def test_413_carries_cors_header(self):
        response = TestClient(_limited_cors_app()).post(
            "/auth/login", headers=self.ORIGIN, content=b"x" * 2 * 1024 * 1024
        )
        assert response.status_code == 413
        assert (
            response.headers["access-control-allow-origin"] == "https://app.example.com"
        )


class TestSecurityHeaders:
    @staticmethod
    def _client() -> TestClient:
        config = {"broker": {"url": "memory://"}, "rate_limit": {"enabled": False}}
        container = MagicMock()
        container.config.return_value = config
        application = FastAPI()

        @application.get("/ping")
        def ping():
            return {"ok": True}

        @application.get("/deny")
        def deny():
            raise HTTPException(401, "x")

        @application.get("/own-csp")
        def own_csp():
            return Response(
                "x", headers={"Content-Security-Policy": "default-src 'none'"}
            )

        setup_middleware(container, application)
        return TestClient(application)

    def _assert_headers(self, response):
        for name, value in SECURITY_HEADERS.items():
            assert response.headers[name] == value

    def test_headers_on_success(self):
        self._assert_headers(self._client().get("/ping"))

    def test_headers_on_404(self):
        self._assert_headers(self._client().get("/missing"))

    def test_headers_on_401(self):
        self._assert_headers(self._client().get("/deny"))

    def test_route_set_header_is_preserved(self):
        response = self._client().get("/own-csp")
        assert response.headers["content-security-policy"] == "default-src 'none'"


class TestMaxBodySize:
    handler_calls: list = []

    @classmethod
    def _build(cls, application: FastAPI) -> FastAPI:
        async def handler(request: Request):
            cls.handler_calls.append(1)
            body = await request.body()
            return {"n": len(body)}

        application.add_api_route("/echo", handler, methods=["POST"])
        application.add_api_route("/attachments/upload", handler, methods=["POST"])
        return application

    @classmethod
    def _client(cls) -> TestClient:
        cls.handler_calls.clear()
        application = cls._build(FastAPI())
        application.add_middleware(
            MaxBodySizeMiddleware,
            default_max_bytes=1024,
            path_limits={"/attachments/upload": 4096},
        )
        return TestClient(application)

    def test_declared_oversize_rejected_before_handler(self):
        response = self._client().post("/echo", content=b"x" * 2048)
        assert response.status_code == 413
        assert response.json() == {
            "detail": "Request body exceeds the maximum allowed size of 1024 bytes"
        }
        assert self.handler_calls == []

    def test_chunked_oversize_rejected(self):
        response = self._client().post("/echo", content=iter([b"x" * 800, b"x" * 800]))
        assert response.status_code == 413

    def test_within_limit_passes(self):
        response = self._client().post("/echo", content=b"x" * 1000)
        assert response.status_code == 200
        assert response.json() == {"n": 1000}

    def test_upload_path_allows_ten_mebibytes(self):
        application = self._build(FastAPI())
        application.add_middleware(
            MaxBodySizeMiddleware,
            default_max_bytes=DEFAULT_MAX_BODY_BYTES,
            path_limits={"/attachments/upload": UPLOAD_MAX_BODY_BYTES},
        )
        response = TestClient(application).post(
            "/attachments/upload", content=b"x" * (10 * 1024 * 1024)
        )
        assert response.status_code == 200

    def test_openai_body_limit_returns_openai_413_envelope(self):
        config = {"broker": {"url": "memory://"}, "rate_limit": {"enabled": False}}
        container = MagicMock()
        container.config.return_value = config
        application = self._build(FastAPI())
        application.add_api_route(
            "/v1/chat/completions",
            lambda request: {"ok": True},
            methods=["POST"],
        )
        setup_middleware(container, application)
        response = TestClient(application).post(
            "/v1/chat/completions",
            content=b"x" * (OPENAI_CHAT_MAX_BODY_BYTES + 1),
        )
        assert response.status_code == 413
        assert response.json() == {
            "error": {
                "message": (
                    "Request body exceeds the maximum allowed size of "
                    f"{OPENAI_CHAT_MAX_BODY_BYTES} bytes"
                ),
                "type": "invalid_request_error",
                "param": None,
                "code": "request_too_large",
            }
        }

    def test_non_v1_body_limit_keeps_detail_shape(self):
        config = {"broker": {"url": "memory://"}, "rate_limit": {"enabled": False}}
        container = MagicMock()
        container.config.return_value = config
        application = self._build(FastAPI())
        setup_middleware(container, application)
        response = TestClient(application).post(
            "/echo", content=b"x" * (DEFAULT_MAX_BODY_BYTES + 1)
        )
        assert response.status_code == 413
        assert response.json() == {
            "detail": (
                "Request body exceeds the maximum allowed size of "
                f"{DEFAULT_MAX_BODY_BYTES} bytes"
            )
        }

    def test_413_carries_security_headers(self):
        config = {"broker": {"url": "memory://"}, "rate_limit": {"enabled": False}}
        container = MagicMock()
        container.config.return_value = config
        application = self._build(FastAPI())
        setup_middleware(container, application)
        response = TestClient(application).post("/echo", content=b"x" * 2 * 1024 * 1024)
        assert response.status_code == 413
        assert response.headers["x-content-type-options"] == "nosniff"


class TestMaxBodySizeBehindBaseHTTPMiddleware:
    """Chunked bodies must yield 413 through BaseHTTPMiddleware layers."""

    @staticmethod
    def _client(route: str) -> TestClient:
        from pydantic import BaseModel

        from agent_lab.infrastructure.http.middleware import SecurityHeadersMiddleware

        class Payload(BaseModel):
            text: str

        application = FastAPI()

        @application.post("/raw")
        async def raw(request: Request):
            return {"n": len(await request.body())}

        @application.post("/model")
        async def model(payload: Payload):
            return {"n": len(payload.text)}

        @application.middleware("http")
        async def passthrough(request: Request, call_next):
            return await call_next(request)

        application.add_middleware(
            MaxBodySizeMiddleware, default_max_bytes=1024, path_limits={}
        )
        application.add_middleware(SecurityHeadersMiddleware)
        return TestClient(application)

    def test_chunked_raw_body_route_gets_413_with_security_headers(self):
        response = self._client("/raw").post(
            "/raw", content=iter([b"x" * 800, b"x" * 800])
        )
        assert response.status_code == 413
        assert response.json() == {
            "detail": "Request body exceeds the maximum allowed size of 1024 bytes"
        }
        assert response.headers["x-content-type-options"] == "nosniff"

    def test_chunked_pydantic_body_route_gets_413(self):
        chunks = [b'{"text": "', b"x" * 800, b"x" * 800, b'"}']
        response = self._client("/model").post(
            "/model",
            content=iter(chunks),
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 413

    def test_unrelated_exception_still_propagates(self):
        application = FastAPI()

        @application.post("/boom")
        async def boom(request: Request):
            raise RuntimeError("boom")

        application.add_middleware(
            MaxBodySizeMiddleware, default_max_bytes=1024, path_limits={}
        )
        client = TestClient(application, raise_server_exceptions=False)
        assert client.post("/boom", content=b"x").status_code == 500


class TestExceptionHandler:
    def test_http_exception_with_status_prefix(self, client):
        """Exception detail starting with 'NNN:' should override the status code."""
        # The auth endpoint raises AuthenticationError with status 401
        # and detail "Authentication failed: ...". We test via a real endpoint.
        response = client.post(
            "/auth/login",
            json={"username": "nonexistent", "password": "wrong"},
        )
        assert response.status_code == 401
        assert "detail" in response.json()

    def test_http_exception_with_409_prefix(self, client):
        """Exception detail starting with '409:' should return 409 status."""

        @client.app.get("/test-409-prefix")
        async def trigger_409():
            raise HTTPException(status_code=500, detail="409: Conflict occurred")

        response = client.get("/test-409-prefix", headers=_auth_headers())
        assert response.status_code == 409
        assert response.json()["detail"] == "Conflict occurred"

    def test_http_exception_without_prefix(self, client):
        """Exception without numeric prefix should keep original status code."""

        @client.app.get("/test-plain-error")
        async def trigger_plain():
            raise HTTPException(status_code=422, detail="Validation failed")

        response = client.get("/test-plain-error", headers=_auth_headers())
        assert response.status_code == 422
        assert response.json()["detail"] == "Validation failed"


class TestMcpSlashRewrite:
    def test_mcp_path_rewrite(self, client):
        """GET /mcp should be rewritten to /mcp/ and not return 404."""
        response = client.get("/mcp")
        # The MCP app is mounted at /mcp — a rewrite to /mcp/ should reach it
        assert response.status_code != 404

    def test_mcp_slash_path_works(self, client):
        """GET /mcp/ should work directly."""
        response = client.get("/mcp/")
        assert response.status_code != 404


class TestMcpAuthorizeState:
    URL = (
        "/mcp/authorize?client_id=x&response_type=code&redirect_uri=http://localhost/cb"
    )
    BODY = {
        "error": "invalid_request",
        "error_description": "state parameter is required",
    }

    def test_missing_state_rejected(self, client):
        response = client.get(self.URL, follow_redirects=False)
        assert response.status_code == 400
        assert response.json() == self.BODY

    def test_missing_state_response_has_security_headers(self, client):
        response = client.get(self.URL, follow_redirects=False)
        assert response.status_code == 400
        assert response.headers["x-content-type-options"] == "nosniff"

    def test_blank_state_rejected(self, client):
        response = client.get(self.URL + "&state=%20", follow_redirects=False)
        assert response.status_code == 400
        assert response.json() == self.BODY

    def test_post_rejected_with_405(self, client):
        response = client.post(
            "/mcp/authorize",
            data={"client_id": "x", "response_type": "code"},
            follow_redirects=False,
        )
        assert response.status_code == 405
        assert response.json() == {"detail": "Method not allowed"}
        assert response.headers["allow"] == "GET"
        assert response.headers["x-content-type-options"] == "nosniff"

    def test_present_state_passes_check(self, client):
        response = client.get(self.URL + "&state=abc", follow_redirects=False)
        assert "state parameter is required" not in response.text


class TestStaticBranding:
    def test_logo_served_with_svg_content_type(self, client):
        response = client.get("/static/logo.svg")
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("image/svg+xml")

    def test_logo_has_cache_control_header(self, client):
        response = client.get("/static/logo.svg")
        assert "max-age" in response.headers.get("cache-control", "")


def _spa_app(static_config):
    container = MagicMock()
    container.config.return_value = (
        {"static": static_config} if static_config is not None else {}
    )
    application = FastAPI()
    _setup_spa_fallback(container, application)
    return application


class TestSpaFallback:
    def test_no_static_config_is_a_no_op(self):
        application = _spa_app(None)
        client = TestClient(application)
        assert client.get("/anything").status_code == 404

    def test_disabled_is_a_no_op(self, tmp_path):
        application = _spa_app({"enabled": False, "directory": str(tmp_path)})
        client = TestClient(application)
        assert client.get("/anything").status_code == 404

    def test_serves_static_files_when_enabled(self, tmp_path):
        (tmp_path / "asset.txt").write_text("asset-content")
        application = _spa_app({"enabled": True, "directory": str(tmp_path)})
        client = TestClient(application)
        response = client.get("/asset.txt")
        assert response.status_code == 200
        assert response.text == "asset-content"

    def test_html_404_falls_back_to_index(self, tmp_path):
        (tmp_path / "index.html").write_text("<html>spa-shell</html>")
        application = _spa_app({"enabled": True, "directory": str(tmp_path)})
        client = TestClient(application)
        response = client.get("/client/route", headers={"accept": "text/html"})
        assert response.status_code == 200
        assert "spa-shell" in response.text

    def test_non_html_404_stays_404(self, tmp_path):
        (tmp_path / "index.html").write_text("<html>spa-shell</html>")
        application = _spa_app({"enabled": True, "directory": str(tmp_path)})
        client = TestClient(application)
        response = client.get("/missing.json", headers={"accept": "application/json"})
        assert response.status_code == 404

    def test_custom_index_file(self, tmp_path):
        (tmp_path / "index.csr.html").write_text("<html>csr-shell</html>")
        application = _spa_app(
            {
                "enabled": True,
                "directory": str(tmp_path),
                "index_file": "index.csr.html",
            }
        )
        client = TestClient(application)
        response = client.get("/client/route", headers={"accept": "text/html"})
        assert "csr-shell" in response.text


class TestResourceMetadata:
    def test_oauth_protected_resource_metadata(self, client):
        response = client.get("/.well-known/oauth-protected-resource/mcp")
        assert response.status_code == 200
        data = response.json()
        assert "resource" in data
        assert "authorization_servers" in data
        assert "scopes_supported" in data
        assert "bearer_methods_supported" in data

    def test_oauth_protected_resource_metadata_trailing_slash(self, client):
        response = client.get("/.well-known/oauth-protected-resource/mcp/")
        assert response.status_code == 200

    def test_oauth_authorization_server_metadata(self, client):
        response = client.get("/.well-known/oauth-authorization-server/mcp")
        assert response.status_code == 200
        data = response.json()
        assert "issuer" in data
        assert "authorization_endpoint" in data
        assert "token_endpoint" in data
        assert "registration_endpoint" in data
        assert "code_challenge_methods_supported" in data
        assert "S256" in data["code_challenge_methods_supported"]

    def test_oauth_authorization_server_metadata_trailing_slash(self, client):
        response = client.get("/.well-known/oauth-authorization-server/mcp/")
        assert response.status_code == 200


class TestPublicPathAuth:
    @pytest.mark.parametrize("path", ["/status/liveness", "/status/readiness"])
    def test_status_probes_are_anonymous(self, client, path):
        assert client.get(path).status_code != 401

    @pytest.mark.parametrize(
        "path", ["/agents/list", "/static-evil/x", "/statusx", "/x/.well-known/y"]
    )
    def test_non_public_paths_still_require_auth(self, client, path):
        assert client.get(path).status_code == 401


class TestAuthDisabled:
    def test_get_user_is_anonymous_when_auth_disabled(self):
        from fastapi import Depends
        from fastapi_keycloak_middleware import get_user

        container = MagicMock()
        container.config.return_value = {"auth": {"enabled": False}}
        application = FastAPI()

        @application.get("/whoami")
        async def whoami(user=Depends(get_user)):
            return {"anonymous": user is None}

        setup_auth(container, application, [])

        response = TestClient(application).get("/whoami")
        assert response.status_code == 200
        assert response.json() == {"anonymous": True}


class TestSpaAuthExclude:
    _mounts = [
        RouterMount(APIRouter(), "/agents", ["agents"]),
        RouterMount(APIRouter(), "/messages", ["messages"]),
        RouterMount(APIRouter(), "/auth", ["auth"]),
    ]

    def _pattern(self, static_config):
        return _spa_auth_exclude_pattern(self._mounts, static_config)

    def test_disabled_returns_none(self):
        assert self._pattern({"enabled": False}) is None

    def test_missing_config_returns_none(self):
        assert self._pattern({}) is None

    def test_sub_path_mount_returns_none(self):
        # Only a root-mounted SPA flips into the public-by-default model.
        assert self._pattern({"enabled": True, "mount_path": "/app"}) is None

    def test_public_paths_are_excluded(self):
        pattern = re.compile(self._pattern({"enabled": True}))
        for path in ("/", "/index.html", "/main-ABC123.js", "/favicon.ico"):
            assert pattern.match(path), path

    def test_spa_deep_links_are_excluded(self):
        pattern = re.compile(self._pattern({"enabled": True}))
        for path in ("/sobre", "/clientes/42", "/relatorios/2026/anual"):
            assert pattern.match(path), path

    def test_api_and_reserved_paths_are_not_excluded(self):
        pattern = re.compile(self._pattern({"enabled": True}))
        for path in (
            "/agents",
            "/agents/123",
            "/messages/abc",
            "/auth/token",
            "/mcp/",
            "/docs",
            "/openapi.json",
        ):
            assert not pattern.match(path), path


class TestRateLimit:
    @staticmethod
    def _app() -> FastAPI:
        application = FastAPI()

        @application.post("/auth/login")
        def login():
            return {"ok": True}

        @application.get("/other")
        def other():
            return {"ok": True}

        application.add_middleware(
            RateLimitMiddleware,
            rules={"/auth/login": "2/minute"},
            storage_uri="memory://",
        )
        return application

    def test_third_request_is_429(self):
        client = TestClient(self._app())
        responses = [client.post("/auth/login") for _ in range(3)]
        assert [r.status_code for r in responses] == [200, 200, 429]
        assert responses[2].json() == {"detail": "Too many requests"}
        retry_after = responses[2].headers["Retry-After"]
        assert retry_after.isdigit()
        assert int(retry_after) >= 1

    def test_unlisted_path_not_limited(self):
        client = TestClient(self._app())
        assert [client.get("/other").status_code for _ in range(5)] == [200] * 5

    def test_buckets_are_per_client_ip(self):
        application = self._app()
        first = TestClient(application, client=("1.1.1.1", 1))
        second = TestClient(application, client=("2.2.2.2", 1))
        statuses = [first.post("/auth/login").status_code for _ in range(2)]
        statuses.append(second.post("/auth/login").status_code)
        assert statuses == [200, 200, 200]

    def test_disabled_by_config(self):
        application = _cors_app(None)
        assert RateLimitMiddleware not in [m.cls for m in application.user_middleware]

    def test_rate_limit_headers_on_allowed_and_limited(self):
        client = TestClient(self._app())
        before = time.time()
        responses = [client.post("/auth/login") for _ in range(3)]
        after = time.time()
        assert [r.headers["X-RateLimit-Limit"] for r in responses] == ["2"] * 3
        assert [r.headers["X-RateLimit-Remaining"] for r in responses] == [
            "1",
            "0",
            "0",
        ]
        for response in responses:
            reset = response.headers["X-RateLimit-Reset"]
            assert reset.isdigit()
            assert before - 1 <= int(reset) <= after + 61

    def test_no_rate_limit_headers_on_unlisted_path(self):
        response = TestClient(self._app()).get("/other")
        assert "x-ratelimit-limit" not in response.headers

    def test_storage_failure_fails_open(self):
        client = TestClient(self._app())
        with patch(
            "limits.strategies.FixedWindowRateLimiter.hit",
            side_effect=ConnectionError("redis down"),
        ):
            response = client.post("/auth/login")
        assert response.status_code == 200
        assert "x-ratelimit-limit" not in response.headers

    def test_429_carries_security_headers(self):
        config = {
            "broker": {"url": "memory://"},
            "rate_limit": {"enabled": True, "storage_uri": "memory://"},
        }
        container = MagicMock()
        container.config.return_value = config
        application = FastAPI()

        @application.post("/auth/login")
        def login():
            return {"ok": True}

        setup_middleware(container, application)
        client = TestClient(application)
        statuses = [client.post("/auth/login") for _ in range(11)]
        assert statuses[9].status_code == 200
        assert statuses[10].status_code == 429
        assert statuses[10].headers["x-content-type-options"] == "nosniff"
