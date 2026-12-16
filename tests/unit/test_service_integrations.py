import socket
from unittest.mock import MagicMock, patch

import pytest

from agent_lab.domain.exceptions.base import InvalidFieldError
from agent_lab.domain.models import Integration
from agent_lab.services.endpoint_guard import validate_integration_endpoint
from agent_lab.services.integrations import IntegrationService

GETADDRINFO = "agent_lab.services.endpoint_guard.socket.getaddrinfo"


def _addr(ip: str):
    family = socket.AF_INET6 if ":" in ip else socket.AF_INET
    return (family, socket.SOCK_STREAM, 6, "", (ip, 443))


@pytest.fixture
def integration_service():
    repo = MagicMock()
    service = IntegrationService(integration_repository=repo)
    return service, repo


class TestEndpointGuard:
    def test_rejects_plain_http_when_private_disallowed(self):
        with pytest.raises(InvalidFieldError) as exc:
            validate_integration_endpoint("http://169.254.169.254/metadata", False)
        assert "must use https" in exc.value.detail

    @pytest.mark.parametrize(
        "ip",
        [
            "169.254.169.254",
            "127.0.0.1",
            "10.0.0.5",
            "172.16.0.1",
            "192.168.1.1",
            "100.64.0.1",
            "::1",
            "fc00::1",
            "::ffff:127.0.0.1",
        ],
    )
    def test_rejects_non_public_resolution(self, ip):
        with patch(GETADDRINFO, return_value=[_addr(ip)]):
            with pytest.raises(InvalidFieldError) as exc:
                validate_integration_endpoint("https://example.test/v1", False)
        assert "resolves to a non-public address" in exc.value.detail

    def test_rejects_if_any_address_private(self):
        with patch(
            GETADDRINFO, return_value=[_addr("104.18.6.192"), _addr("10.0.0.1")]
        ):
            with pytest.raises(InvalidFieldError):
                validate_integration_endpoint("https://example.test/v1", False)

    def test_accepts_public_https(self):
        with patch(GETADDRINFO, return_value=[_addr("104.18.6.192")]):
            assert (
                validate_integration_endpoint("https://example.test/v1", False) is None
            )

    def test_unresolvable_host(self):
        with patch(GETADDRINFO, side_effect=socket.gaierror):
            with pytest.raises(InvalidFieldError) as exc:
                validate_integration_endpoint("https://nope.test/v1", False)
        assert "host does not resolve" in exc.value.detail

    def test_allow_private_skips_resolution(self):
        with patch(GETADDRINFO) as mock_gai:
            assert (
                validate_integration_endpoint("http://localhost:11434/v1", True) is None
            )
        mock_gai.assert_not_called()

    @pytest.mark.parametrize("url", ["ftp://x", "https://"])
    @pytest.mark.parametrize("allow_private", [False, True])
    def test_invalid_format(self, url, allow_private):
        with pytest.raises(InvalidFieldError) as exc:
            validate_integration_endpoint(url, allow_private)
        assert "invalid url format" in exc.value.detail

    def test_create_integration_rejects_private_endpoint(self):
        repo = MagicMock()
        service = IntegrationService(repo, allow_private_endpoints=False)
        with patch(GETADDRINFO, return_value=[_addr("127.0.0.1")]):
            with pytest.raises(InvalidFieldError):
                service.create_integration(
                    "openai_api_v1", "https://127.0.0.1/v1", "k", "s"
                )
        repo.add.assert_not_called()


class TestIntegrationService:
    def test_get_integrations(self, integration_service):
        service, repo = integration_service
        expected = [MagicMock(spec=Integration)]
        repo.get_all.return_value = expected

        result = service.get_integrations(schema="test")

        assert result == expected
        repo.get_all.assert_called_once_with("test")

    def test_get_integration_by_id(self, integration_service):
        service, repo = integration_service
        integration = MagicMock(spec=Integration)
        repo.get_by_id.return_value = integration

        result = service.get_integration_by_id(integration_id="int-1", schema="test")

        assert result == integration
        repo.get_by_id.assert_called_once_with("int-1", "test")

    def test_create_integration(self, integration_service):
        service, repo = integration_service
        integration = MagicMock(spec=Integration)
        repo.add.return_value = integration

        result = service.create_integration(
            integration_type="openai_api_v1",
            api_endpoint="https://api.openai.com",
            api_key="sk-test",
            schema="test",
        )

        assert result == integration
        repo.add.assert_called_once_with(
            integration_type="openai_api_v1",
            api_endpoint="https://api.openai.com",
            api_key="sk-test",
            schema="test",
        )

    def test_delete_integration_by_id(self, integration_service):
        service, repo = integration_service

        service.delete_integration_by_id(integration_id="int-1", schema="test")

        repo.delete_by_id.assert_called_once_with("int-1", "test")


class TestIntegrationCreateRequestEndpoint:
    @pytest.mark.parametrize(
        "endpoint",
        [
            "file:///etc/passwd",
            "gopher://internal:70/x",
            "ftp://host/v1",
            "redis://cache:6379",
        ],
    )
    def test_rejects_non_http_schemes(self, endpoint):
        from agent_lab.domain.exceptions.base import InvalidFieldError
        from agent_lab.interface.api.integrations.schema import IntegrationCreateRequest

        with pytest.raises(InvalidFieldError):
            IntegrationCreateRequest(
                integration_type="openai_api_v1", api_endpoint=endpoint, api_key="k"
            )

    @pytest.mark.parametrize(
        "endpoint", ["https://api.openai.com/v1", "http://192.168.1.10:11434/v1"]
    )
    def test_accepts_http_and_https(self, endpoint):
        from agent_lab.interface.api.integrations.schema import IntegrationCreateRequest

        request = IntegrationCreateRequest(
            integration_type="openai_api_v1", api_endpoint=endpoint, api_key="k"
        )
        assert request.api_endpoint == endpoint
