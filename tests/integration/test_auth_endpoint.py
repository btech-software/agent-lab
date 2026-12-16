import os

import pytest
from fastapi.testclient import TestClient

from agent_lab.app_factory import bind_agent_registry
from agent_lab.core.config import default_config_source, load_config
from agent_lab.core.container import Container
from agent_lab.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def container():
    cont = Container()
    load_config(cont, default_config_source())
    bind_agent_registry(cont)
    cont.init_resources()
    return cont


class TestAuthEndpoints:
    @pytest.mark.asyncio
    async def test_login_unauthorized(self, client):
        # when
        response = client.post(
            "/auth/login",
            json={"username": "foo", "password": "baz"},
        )

        # then
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_login_success(self, client):
        # when
        response = client.post(
            "/auth/login",
            json={"username": "foo", "password": "bar"},
        )

        # then
        assert response.status_code == 201
        response_json = response.json()
        assert "access_token" in response_json
        assert "refresh_token" in response_json

    @pytest.mark.asyncio
    async def test_renew_unauthorized(self, client):
        # when
        response = client.post(
            "/auth/renew",
            json={"refresh_token": "invalid_refresh_token"},
        )

        # then
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_renew_success(self, client):
        # given
        response = client.post(
            "/auth/login",
            json={"username": "foo", "password": "bar"},
        )
        valid_refresh_token = response.json()["refresh_token"]

        # when
        response = client.post(
            "/auth/renew",
            json={"refresh_token": valid_refresh_token},
        )

        # then
        assert response.status_code == 201
        response_json = response.json()
        assert "access_token" in response_json
        assert "refresh_token" in response_json

    @pytest.mark.asyncio
    async def test_renew_rejects_reused_refresh_token(self, client):
        # given
        response = client.post(
            "/auth/login",
            json={"username": "foo", "password": "bar"},
        )
        rt1 = response.json()["refresh_token"]
        response = client.post("/auth/renew", json={"refresh_token": rt1})
        assert response.status_code == 201
        rt2 = response.json()["refresh_token"]

        # when
        reused = client.post("/auth/renew", json={"refresh_token": rt1})
        fresh = client.post("/auth/renew", json={"refresh_token": rt2})

        # then
        assert reused.status_code == 401
        assert fresh.status_code == 201

    @pytest.mark.asyncio
    async def test_exchange_invalid_code(self, client):
        # when
        response = client.post(
            "/auth/exchange",
            json={
                "code": "invalid-code",
                "code_verifier": "some-verifier",
                "redirect_uri": "http://localhost/callback",
            },
        )

        # then
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_profile_success(self, client):
        # when
        response = client.get(
            "/auth/profile",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
        )

        # then
        assert response.status_code == 200
        response_json = response.json()
        assert response_json["username"] == "foo"
        assert response_json["email"] == "foo@bar.com"
        assert response_json["first_name"] == "Test"
        assert response_json["last_name"] == "User"

    @pytest.mark.asyncio
    async def test_get_profile_unauthorized(self, client):
        # when
        response = client.get("/auth/profile")

        # then
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_update_profile_success(self, client):
        # when
        response = client.put(
            "/auth/profile",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "username": "foo",
                "email": "foo@bar.com",
                "first_name": "Updated",
                "last_name": "Name",
            },
        )

        # then
        assert response.status_code == 200
        response_json = response.json()
        assert response_json["first_name"] == "Updated"
        assert response_json["last_name"] == "Name"

        # restore original values
        client.put(
            "/auth/profile",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "username": "foo",
                "email": "foo@bar.com",
                "first_name": "Test",
                "last_name": "User",
            },
        )

    @pytest.mark.asyncio
    async def test_update_profile_unauthorized(self, client):
        # when
        response = client.put(
            "/auth/profile",
            json={
                "username": "foo",
                "email": "foo@bar.com",
                "first_name": "Test",
                "last_name": "User",
            },
        )

        # then
        assert response.status_code == 401
