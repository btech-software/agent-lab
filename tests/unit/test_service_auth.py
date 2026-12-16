import base64
import hashlib
import json
import time
from unittest.mock import MagicMock, patch

import pytest
import requests

from agent_lab.domain.exceptions.base import (
    AuthenticationError,
    IdentityProviderError,
)
from agent_lab.interface.api.auth.schema import AuthResponse
from agent_lab.services.auth import (
    CONSUMED_REFRESH_KEY_PREFIX,
    DEFAULT_REFRESH_TTL_SECONDS,
    AuthService,
    _refresh_token_ttl,
)


@pytest.fixture
def auth_service():
    with patch(
        "agent_lab.services.auth.redis.Redis.from_url", return_value=MagicMock()
    ):
        yield AuthService(
            enabled=True,
            url="http://keycloak:8080",
            realm="test-realm",
            client_id="test-client",
            client_secret="test-secret",
            redis_url="redis://x",
        )


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _jwt(payload: dict) -> str:
    return ".".join(
        [_b64url(b'{"alg":"none"}'), _b64url(json.dumps(payload).encode()), "sig"]
    )


class TestAuthService:
    def test_init(self, auth_service):
        assert auth_service.enabled is True
        assert auth_service.url == "http://keycloak:8080"
        assert auth_service.realm == "test-realm"
        assert auth_service.client_id == "test-client"
        assert auth_service.client_secret == "test-secret"
        assert (
            auth_service.token_url
            == "http://keycloak:8080/realms/test-realm/protocol/openid-connect/token"
        )

    @patch("agent_lab.services.auth.requests.post")
    def test_login_success(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "access-123",
            "refresh_token": "refresh-456",
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        result = auth_service.login(username="user", password="pass")

        assert isinstance(result, AuthResponse)
        assert result.access_token == "access-123"
        assert result.refresh_token == "refresh-456"
        mock_post.assert_called_once_with(
            url=auth_service.token_url,
            data={
                "grant_type": "password",
                "client_id": "test-client",
                "client_secret": "test-secret",
                "username": "user",
                "password": "pass",
                "scope": "offline_access",
            },
            timeout=10,
        )

    @patch("agent_lab.services.auth.requests.post")
    def test_login_missing_access_token(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "refresh_token": "refresh-456",
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        with pytest.raises(AuthenticationError):
            auth_service.login(username="user", password="pass")

    @patch("agent_lab.services.auth.requests.post")
    def test_login_missing_refresh_token(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "access-123",
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        with pytest.raises(AuthenticationError):
            auth_service.login(username="user", password="pass")

    @patch("agent_lab.services.auth.requests.post")
    def test_login_request_exception(self, mock_post, auth_service):
        mock_post.side_effect = requests.exceptions.ConnectionError("Connection failed")

        with pytest.raises(IdentityProviderError):
            auth_service.login(username="user", password="pass")

    @patch("agent_lab.services.auth.requests.post")
    def test_login_http_error(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            "401 Unauthorized"
        )
        mock_post.return_value = mock_response

        with pytest.raises(IdentityProviderError):
            auth_service.login(username="user", password="wrong")

    @patch("agent_lab.services.auth.requests.post")
    def test_renew_success(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "new-access-123",
            "refresh_token": "new-refresh-456",
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        result = auth_service.renew(refresh_token="old-refresh")

        assert isinstance(result, AuthResponse)
        assert result.access_token == "new-access-123"
        assert result.refresh_token == "new-refresh-456"
        mock_post.assert_called_once_with(
            url=auth_service.token_url,
            data={
                "grant_type": "refresh_token",
                "client_id": "test-client",
                "client_secret": "test-secret",
                "refresh_token": "old-refresh",
            },
            timeout=10,
        )

    @patch("agent_lab.services.auth.requests.post")
    def test_renew_missing_access_token(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {}
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        with pytest.raises(AuthenticationError):
            auth_service.renew(refresh_token="old-refresh")

    @patch("agent_lab.services.auth.requests.post")
    def test_renew_request_exception(self, mock_post, auth_service):
        mock_post.side_effect = requests.exceptions.ConnectionError("Connection failed")

        with pytest.raises(IdentityProviderError):
            auth_service.renew(refresh_token="old-refresh")

    @patch("agent_lab.services.auth.requests.post")
    def test_renew_reused_token_rejected_without_upstream_call(
        self, mock_post, auth_service
    ):
        auth_service.redis_client.set.return_value = None

        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.renew(refresh_token="old-refresh")

        assert exc_info.value.detail == "Authentication failed: invalid_grant"
        mock_post.assert_not_called()

    @patch("agent_lab.services.auth.requests.post")
    def test_renew_claims_token_atomically(self, mock_post, auth_service):
        auth_service.redis_client.set.return_value = True
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "a",
            "refresh_token": "r",
        }
        mock_post.return_value = mock_response

        auth_service.renew(refresh_token="old-refresh")

        digest = hashlib.sha256(b"old-refresh").hexdigest()
        auth_service.redis_client.set.assert_called_once()
        call = auth_service.redis_client.set.call_args
        assert call.args == (f"{CONSUMED_REFRESH_KEY_PREFIX}{digest}", 1)
        assert call.kwargs["nx"] is True
        assert isinstance(call.kwargs["ex"], int)
        assert call.kwargs["ex"] >= 60

    @patch("agent_lab.services.auth.requests.post")
    def test_renew_upstream_failure_releases_token(self, mock_post, auth_service):
        auth_service.redis_client.set.return_value = True
        mock_post.side_effect = requests.exceptions.ConnectionError("down")

        with pytest.raises(IdentityProviderError):
            auth_service.renew(refresh_token="old-refresh")

        digest = hashlib.sha256(b"old-refresh").hexdigest()
        auth_service.redis_client.delete.assert_called_once_with(
            f"{CONSUMED_REFRESH_KEY_PREFIX}{digest}"
        )

    def test_refresh_token_ttl_uses_exp_claim(self):
        token = _jwt({"exp": int(time.time()) + 3600})

        assert 3500 <= _refresh_token_ttl(token) <= 3600

    def test_refresh_token_ttl_without_exp_falls_back(self):
        assert _refresh_token_ttl(_jwt({"sub": "x"})) == DEFAULT_REFRESH_TTL_SECONDS
        assert _refresh_token_ttl("not-a-jwt") == DEFAULT_REFRESH_TTL_SECONDS

    def test_refresh_token_ttl_non_positive_exp_falls_back(self):
        assert _refresh_token_ttl(_jwt({"exp": 0})) == DEFAULT_REFRESH_TTL_SECONDS
        assert _refresh_token_ttl(_jwt({"exp": -5})) == DEFAULT_REFRESH_TTL_SECONDS

    # -- exchange --

    @patch("agent_lab.services.auth.requests.post")
    def test_exchange_success(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "access-abc",
            "refresh_token": "refresh-def",
        }
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        result = auth_service.exchange(
            code="auth-code",
            code_verifier="verifier",
            redirect_uri="http://localhost/cb",
        )

        assert isinstance(result, AuthResponse)
        assert result.access_token == "access-abc"
        assert result.refresh_token == "refresh-def"
        mock_post.assert_called_once_with(
            url=auth_service.token_url,
            data={
                "grant_type": "authorization_code",
                "client_id": "test-client",
                "client_secret": "test-secret",
                "code": "auth-code",
                "code_verifier": "verifier",
                "redirect_uri": "http://localhost/cb",
            },
            timeout=10,
        )

    @patch("agent_lab.services.auth.requests.post")
    def test_exchange_missing_access_token(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {"refresh_token": "refresh-def"}
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        with pytest.raises(AuthenticationError):
            auth_service.exchange(
                code="auth-code",
                code_verifier="verifier",
                redirect_uri="http://localhost/cb",
            )

    @patch("agent_lab.services.auth.requests.post")
    def test_exchange_missing_refresh_token(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {"access_token": "access-abc"}
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        with pytest.raises(AuthenticationError):
            auth_service.exchange(
                code="auth-code",
                code_verifier="verifier",
                redirect_uri="http://localhost/cb",
            )

    @patch("agent_lab.services.auth.requests.post")
    def test_exchange_request_exception(self, mock_post, auth_service):
        mock_post.side_effect = requests.exceptions.ConnectionError("Connection failed")

        with pytest.raises(IdentityProviderError):
            auth_service.exchange(
                code="auth-code",
                code_verifier="verifier",
                redirect_uri="http://localhost/cb",
            )

    @patch("agent_lab.services.auth.requests.post")
    def test_exchange_http_error(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            "400 Bad Request"
        )
        mock_post.return_value = mock_response

        with pytest.raises(IdentityProviderError):
            auth_service.exchange(
                code="bad-code",
                code_verifier="verifier",
                redirect_uri="http://localhost/cb",
            )

    # -- _get_service_account_token --

    @patch("agent_lab.services.auth.requests.post")
    def test_get_service_account_token_success(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {"access_token": "sa-token-123"}
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        result = auth_service._get_service_account_token()

        assert result == "sa-token-123"
        mock_post.assert_called_once_with(
            url=auth_service.token_url,
            data={
                "grant_type": "client_credentials",
                "client_id": "test-client",
                "client_secret": "test-secret",
            },
            timeout=10,
        )

    @patch("agent_lab.services.auth.requests.post")
    def test_get_service_account_token_missing(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {}
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        with pytest.raises(AuthenticationError):
            auth_service._get_service_account_token()

    @patch("agent_lab.services.auth.requests.post")
    def test_get_service_account_token_request_exception(self, mock_post, auth_service):
        mock_post.side_effect = requests.exceptions.ConnectionError("Connection failed")

        with pytest.raises(IdentityProviderError):
            auth_service._get_service_account_token()

    # -- get_user_profile --

    @patch("agent_lab.services.auth.requests.get")
    @patch.object(AuthService, "_get_service_account_token", return_value="sa-token")
    def test_get_user_profile_success(self, mock_sa_token, mock_get, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "username": "testuser",
            "email": "test@example.com",
            "firstName": "Test",
            "lastName": "User",
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        result = auth_service.get_user_profile(user_id="id_abc-def-123")

        assert result.username == "testuser"
        assert result.email == "test@example.com"
        assert result.first_name == "Test"
        assert result.last_name == "User"
        mock_get.assert_called_once_with(
            url=f"{auth_service.admin_users_url}/abc-def-123",
            headers={"Authorization": "Bearer sa-token"},
            timeout=10,
        )

    @patch("agent_lab.services.auth.requests.get")
    @patch.object(AuthService, "_get_service_account_token", return_value="sa-token")
    def test_get_user_profile_request_exception(
        self, mock_sa_token, mock_get, auth_service
    ):
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")

        with pytest.raises(IdentityProviderError):
            auth_service.get_user_profile(user_id="id_abc-def-123")

    @patch("agent_lab.services.auth.requests.get")
    @patch.object(AuthService, "_get_service_account_token", return_value="sa-token")
    def test_get_user_profile_http_error(self, mock_sa_token, mock_get, auth_service):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            "404 Not Found"
        )
        mock_get.return_value = mock_response

        with pytest.raises(IdentityProviderError):
            auth_service.get_user_profile(user_id="id_abc-def-123")

    # -- update_user_profile --

    @patch("agent_lab.services.auth.requests.put")
    @patch.object(AuthService, "_get_service_account_token", return_value="sa-token")
    def test_update_user_profile_success(self, mock_sa_token, mock_put, auth_service):
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_put.return_value = mock_response

        result = auth_service.update_user_profile(
            user_id="id_abc-def-123",
            username="newuser",
            email="new@example.com",
            first_name="New",
            last_name="Name",
        )

        assert result.username == "newuser"
        assert result.email == "new@example.com"
        assert result.first_name == "New"
        assert result.last_name == "Name"
        mock_put.assert_called_once_with(
            url=f"{auth_service.admin_users_url}/abc-def-123",
            headers={
                "Authorization": "Bearer sa-token",
                "Content-Type": "application/json",
            },
            json={
                "username": "newuser",
                "email": "new@example.com",
                "firstName": "New",
                "lastName": "Name",
            },
            timeout=10,
        )

    @patch("agent_lab.services.auth.requests.put")
    @patch.object(AuthService, "_get_service_account_token", return_value="sa-token")
    def test_update_user_profile_conflict_409(
        self, mock_sa_token, mock_put, auth_service
    ):
        mock_response = MagicMock()
        mock_response.status_code = 409
        http_error = requests.exceptions.HTTPError("409 Conflict")
        http_error.response = mock_response
        mock_response.raise_for_status.side_effect = http_error
        mock_put.return_value = mock_response

        with pytest.raises(AuthenticationError, match="409"):
            auth_service.update_user_profile(
                user_id="id_abc-def-123",
                username="taken",
                email="taken@example.com",
                first_name="A",
                last_name="B",
            )

    @patch("agent_lab.services.auth.requests.put")
    @patch.object(AuthService, "_get_service_account_token", return_value="sa-token")
    def test_update_user_profile_http_error_non_409(
        self, mock_sa_token, mock_put, auth_service
    ):
        mock_response = MagicMock()
        mock_response.status_code = 500
        http_error = requests.exceptions.HTTPError("500 Internal Server Error")
        http_error.response = mock_response
        mock_response.raise_for_status.side_effect = http_error
        mock_put.return_value = mock_response

        with pytest.raises(IdentityProviderError):
            auth_service.update_user_profile(
                user_id="id_abc-def-123",
                username="user",
                email="u@example.com",
                first_name="A",
                last_name="B",
            )

    @patch("agent_lab.services.auth.requests.put")
    @patch.object(AuthService, "_get_service_account_token", return_value="sa-token")
    def test_update_user_profile_request_exception(
        self, mock_sa_token, mock_put, auth_service
    ):
        mock_put.side_effect = requests.exceptions.ConnectionError("Connection failed")

        with pytest.raises(IdentityProviderError):
            auth_service.update_user_profile(
                user_id="id_abc-def-123",
                username="user",
                email="u@example.com",
                first_name="A",
                last_name="B",
            )

    # -- init admin_users_url --

    def test_admin_users_url(self, auth_service):
        assert (
            auth_service.admin_users_url
            == "http://keycloak:8080/admin/realms/test-realm/users"
        )


def _http_error(status_code, body=None, text="boom"):
    response = MagicMock()
    response.status_code = status_code
    if body is None:
        response.json.side_effect = ValueError("not json")
    else:
        response.json.return_value = body
    error = requests.exceptions.HTTPError(text)
    error.response = response
    return error


class TestAuthServiceUpstreamErrors:
    @patch("agent_lab.services.auth.requests.post")
    def test_exchange_invalid_grant_maps_to_error_code_only(
        self, mock_post, auth_service
    ):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = _http_error(
            400, {"error": "invalid_grant", "error_description": "Code not valid"}
        )
        mock_post.return_value = mock_response

        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.exchange("bad", "verifier", "http://localhost/cb")

        assert exc_info.value.detail == "Authentication failed: invalid_grant"

    @patch("agent_lab.services.auth.requests.post")
    def test_login_upstream_error_detail_has_no_url(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            "401 Client Error: Unauthorized for url: http://kc/realms/x/token"
        )
        mock_post.return_value = mock_response

        with pytest.raises(Exception) as exc_info:
            auth_service.login("user", "pass")

        detail = exc_info.value.detail
        assert "http" not in detail
        assert "/realms/" not in detail

    @patch("agent_lab.services.auth.requests.post")
    def test_login_connection_error_maps_to_502(self, mock_post, auth_service):
        mock_post.side_effect = requests.exceptions.ConnectionError("down")

        with pytest.raises(IdentityProviderError) as exc_info:
            auth_service.login("user", "pass")

        assert exc_info.value.status_code == 502
        assert exc_info.value.detail == "Identity provider request failed"

    @patch("agent_lab.services.auth.requests.post")
    def test_upstream_500_maps_to_502(self, mock_post, auth_service):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = _http_error(
            500, {"error": "server_error"}
        )
        mock_post.return_value = mock_response

        with pytest.raises(IdentityProviderError):
            auth_service.login("user", "pass")

    @patch("agent_lab.services.auth.requests.get")
    @patch("agent_lab.services.auth.requests.post")
    def test_get_profile_admin_403_maps_to_502(self, mock_post, mock_get, auth_service):
        token_response = MagicMock()
        token_response.json.return_value = {"access_token": "sa-token"}
        mock_post.return_value = token_response
        admin_response = MagicMock()
        admin_response.raise_for_status.side_effect = _http_error(403, {})
        mock_get.return_value = admin_response

        with pytest.raises(IdentityProviderError):
            auth_service.get_user_profile("id_abc-def-123")

    @patch("agent_lab.services.auth.requests.put")
    @patch.object(AuthService, "_get_service_account_token", return_value="sa-token")
    def test_update_profile_conflict_still_409(
        self, mock_sa_token, mock_put, auth_service
    ):
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = _http_error(409, {})
        mock_put.return_value = mock_response

        with pytest.raises(AuthenticationError) as exc_info:
            auth_service.update_user_profile("id_abc", "u", "u@e.com", "A", "B")

        assert exc_info.value.detail.startswith("Authentication failed: 409:")

    @patch("agent_lab.services.auth.requests.get")
    @patch("agent_lab.services.auth.requests.post")
    def test_every_upstream_call_has_timeout(self, mock_post, mock_get, auth_service):
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "a",
            "refresh_token": "r",
        }
        mock_post.return_value = mock_response
        mock_get.return_value = mock_response

        auth_service.login("user", "pass")
        auth_service.exchange("code", "verifier", "http://localhost/cb")
        auth_service.renew("refresh")
        auth_service.get_user_profile("id_abc-def-123")

        assert mock_post.call_count == 4
        for call in mock_post.call_args_list:
            assert call.kwargs["timeout"] == 10
        assert mock_get.call_args.kwargs["timeout"] == 10
