import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from agent_lab.app_factory import bind_agent_registry
from agent_lab.core.config import default_config_source, load_config
from agent_lab.core.container import Container
from agent_lab.domain.models import Agent, Integration, LanguageModel, Message
from agent_lab.infrastructure.database.repair import (
    DB_URL_ENV,
    list_tenant_schemas,
    repair_dangling_references,
)
from agent_lab.infrastructure.database.repair import main as repair_main
from agent_lab.infrastructure.database.sql import Database
from agent_lab.main import app
from agent_lab.services.tasks import TaskProgress


def _websocket_auth_headers():
    # browsers cannot set headers on websockets: fastapi-keycloak-middleware
    # reads the bearer token from the access_token cookie instead
    return {"Cookie": f"access_token=Bearer {os.getenv('ACCESS_TOKEN')}"}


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


class TestAgentsEndpoints:
    def _create_integration(self, client):
        # create integration
        return client.post(
            url="/integrations/create",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "api_endpoint": "https://example.com",
                "api_key": "an_invalid_key",
                "integration_type": "openai_api_v1",
            },
        )

    def _create_language_model(self, client, integration_id):
        # create llm
        return client.post(
            url="/llms/create",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "integration_id": integration_id,
                "language_model_tag": "an_invalid_tag",
            },
        )

    def _create_agent(self, client):
        # create integration
        response = self._create_integration(client)
        integration_id = response.json()["id"]

        # create llm
        response_2 = self._create_language_model(client, integration_id)
        language_model_id = response_2.json()["id"]

        # create agent
        return client.post(
            url="/agents/create",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "language_model_id": language_model_id,
                "agent_type": "test_echo",
                "agent_name": f"agent-{uuid4()}",
            },
        )

    @pytest.mark.asyncio
    async def test_get_list(self, client):
        # when
        response = client.get(
            "/agents/list",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
        )

        # then
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    @pytest.mark.asyncio
    async def test_create_and_read_success(self, client):
        # given
        create_agent_response = self._create_agent(client)
        agent_id = create_agent_response.json()["id"]

        # when
        read_agent_response = client.get(
            f"/agents/{agent_id}",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
        )

        # then
        assert read_agent_response.status_code == 200
        response_json = read_agent_response.json()
        assert "ag_settings" in response_json
        assert isinstance(response_json["ag_settings"], list)

    @pytest.mark.asyncio
    async def test_get_by_id_not_found(self, client):
        # given
        agent_id = "not_existing_id"

        # when
        response = client.get(
            f"/agents/{agent_id}",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
        )

        # then
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_create_and_delete_success(self, client):
        # given
        create_agent_response = self._create_agent(client)
        agent_id = create_agent_response.json()["id"]

        # when
        delete_agent_response = client.delete(
            f"/agents/delete/{agent_id}",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
        )

        # then
        assert delete_agent_response.status_code == 204

    @pytest.mark.asyncio
    async def test_delete_not_found(self, client):
        # given
        agent_id = "not_existing_id"

        # when
        response = client.delete(
            f"/agents/delete/{agent_id}",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
        )

        # then
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_agent_removes_its_messages(self, client):
        # given
        agent_id = self._create_agent(client).json()["id"]
        post_response = client.post(
            "/messages/post",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "message_role": "human",
                "message_content": "a_message",
                "agent_id": agent_id,
                "attachment_id": None,
            },
        )
        assistant_id = post_response.json()["id"]

        # when
        client.delete(
            f"/agents/delete/{agent_id}",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
        )

        # then
        response = client.get(
            f"/messages/{assistant_id}",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_create_invalid_agent_type_bad_request(self, client):
        # given
        create_agent_response = self._create_agent(client)
        language_model_id = create_agent_response.json()["language_model_id"]

        # when
        error_response = client.post(
            url="/agents/create",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "language_model_id": language_model_id,
                "agent_type": "an_invalid_agent_type",
                "agent_name": f"agent-{uuid4()}",
            },
        )

        # then
        assert error_response.status_code == 400

    @pytest.mark.asyncio
    async def test_create_duplicate_agent_name_conflict(self, client):
        # given
        create_response = self._create_agent(client)
        created_agent = create_response.json()

        # when
        duplicate_response = client.post(
            url="/agents/create",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "language_model_id": created_agent["language_model_id"],
                "agent_type": created_agent["agent_type"],
                "agent_name": created_agent["agent_name"],
            },
        )

        # then
        assert duplicate_response.status_code == 409
        assert (
            duplicate_response.json()["detail"]
            == f"Agent with name '{created_agent['agent_name']}' already exists"
        )

    @pytest.mark.asyncio
    async def test_create_invalid_language_model_not_found(self, client):
        # given
        language_model_id = "an_invalid_language_model_id"

        # when
        error_response = client.post(
            url="/agents/create",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "language_model_id": language_model_id,
                "agent_type": "test_echo",
                "agent_name": f"agent-{uuid4()}",
            },
        )

        # then
        assert error_response.status_code == 404

    @pytest.mark.asyncio
    async def test_create_invalid_unprocessable_entity(self, client):
        # when
        error_response = client.post(
            url="/agents/create",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={"foo": "bar"},
        )

        # then
        assert error_response.status_code == 422

    @pytest.mark.asyncio
    async def test_update_invalid_unprocessable_entity(self, client):
        # when
        error_response = client.post(
            url="/agents/update",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={"foo": "bar"},
        )

        # then
        assert error_response.status_code == 422

    @pytest.mark.asyncio
    async def test_update_agent_not_found(self, client):
        # given
        response = self._create_integration(client)
        integration_id = response.json()["id"]
        response_2 = self._create_language_model(client, integration_id)
        language_model_id = response_2.json()["id"]

        agent_id = "not_existing_id"

        # when
        response = client.post(
            url="/agents/update",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "agent_id": agent_id,
                "agent_name": "a_name",
                "language_model_id": language_model_id,
            },
        )

        # then
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_language_model_not_found(self, client):
        # given
        create_response = self._create_agent(client)
        agent_id = create_response.json()["id"]

        # when
        update_response = client.post(
            url="/agents/update",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "agent_id": agent_id,
                "agent_name": f"agent-{uuid4()}",
                "language_model_id": "not_existing_language_model_id",
            },
        )

        # then
        assert update_response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_invalid_agent_name_bad_request(self, client):
        # given
        create_response = self._create_agent(client)
        agent_id = create_response.json()["id"]
        language_model_id = create_response.json()["language_model_id"]

        # when
        update_response = client.post(
            url="/agents/update",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "agent_id": agent_id,
                "agent_name": "a modified_name",
                "language_model_id": language_model_id,
            },
        )

        # then
        assert update_response.status_code == 400

    @pytest.mark.asyncio
    async def test_update_duplicate_agent_name_conflict(self, client):
        # given
        first_agent = self._create_agent(client).json()
        second_agent = self._create_agent(client).json()

        # when
        update_response = client.post(
            url="/agents/update",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "agent_id": second_agent["id"],
                "agent_name": first_agent["agent_name"],
                "language_model_id": second_agent["language_model_id"],
            },
        )

        # then
        assert update_response.status_code == 409
        assert (
            update_response.json()["detail"]
            == f"Agent with name '{first_agent['agent_name']}' already exists"
        )

    @pytest.mark.asyncio
    async def test_update_success(self, client):
        # given
        create_response = self._create_agent(client)
        agent_id = create_response.json()["id"]
        language_model_id = create_response.json()["language_model_id"]
        new_name = f"agent-{uuid4()}"

        # when
        update_response = client.post(
            url="/agents/update",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "agent_id": agent_id,
                "agent_name": new_name,
                "language_model_id": language_model_id,
            },
        )

        # then
        assert update_response.status_code == 200
        assert "id" in update_response.json()
        assert update_response.json()["agent_name"] == new_name

    @pytest.mark.asyncio
    async def test_update_setting_not_found(self, client):
        # given
        agent_id = "not_existing_id"

        # when
        response = client.post(
            url="/agents/update_setting",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "agent_id": agent_id,
                "setting_key": "a_key",
                "setting_value": "a_value",
            },
        )

        # then
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_setting_key_not_found(self, client):
        # given
        create_response = self._create_agent(client)
        agent_id = create_response.json()["id"]

        # when
        update_response = client.post(
            url="/agents/update_setting",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "agent_id": agent_id,
                "setting_key": "a_key",
                "setting_value": "a_value",
            },
        )

        # then
        assert update_response.status_code == 404

    @pytest.mark.asyncio
    async def test_update_setting_success(self, client):
        # given
        client_response = self._create_agent(client)
        agent_id = client_response.json()["id"]

        # when
        update_response = client.post(
            url="/agents/update_setting",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
            json={
                "agent_id": agent_id,
                "setting_key": "dummy_setting",
                "setting_value": "another_dummy_value",
            },
        )

        # then
        assert update_response.status_code == 200
        response_json = update_response.json()
        assert "id" in response_json
        assert any(
            setting["setting_value"] == "another_dummy_value"
            for setting in response_json["ag_settings"]
        )

    @pytest.mark.asyncio
    async def test_reset_settings_success(self, client):
        # given
        create_response = self._create_agent(client)
        agent_id = create_response.json()["id"]

        # when
        reset_response = client.post(
            url=f"/agents/{agent_id}/reset_settings",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
        )

        # then
        assert reset_response.status_code == 200
        response_json = reset_response.json()
        assert response_json["id"] == agent_id
        assert "ag_settings" in response_json
        assert isinstance(response_json["ag_settings"], list)

    @pytest.mark.asyncio
    async def test_reset_settings_not_found(self, client):
        # given
        agent_id = "not_existing_id"

        # when
        response = client.post(
            url=f"/agents/{agent_id}/reset_settings",
            headers={"Authorization": f"Bearer {os.getenv('ACCESS_TOKEN')}"},
        )

        # then
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_task_notification_websocket_receives_messages(
        self, client, container
    ):
        # the endpoint only streams updates for agents in the caller's tenant
        test_agent_id = self._create_agent(client).json()["id"]
        ws_url = f"/agents/ws/task_updates/{test_agent_id}"

        with client.websocket_connect(
            ws_url,
            timeout=10,
            headers=_websocket_auth_headers(),
        ) as websocket:
            task_notification_service = container.task_notification_service()
            task_notification_service.subscribe()
            test_update = TaskProgress(
                agent_id=test_agent_id,
                status="in_progress",
                message_content="Test Message",
            )
            task_notification_service.publish_update(test_update)

            # The endpoint should receive and send back the published message.
            received = websocket.receive_json()
            assert received["agent_id"] == test_agent_id
            assert received["message_content"] == "Test Message"
            websocket.close()

    @pytest.mark.asyncio
    async def test_task_notification_websocket_rejects_unknown_agent(self, client):
        from starlette.websockets import WebSocketDisconnect

        headers = _websocket_auth_headers()
        with pytest.raises(WebSocketDisconnect) as disconnect:
            with client.websocket_connect(
                "/agents/ws/task_updates/agent-of-another-tenant",
                headers=headers,
            ):
                pass
        assert disconnect.value.code == 1008


@pytest.mark.parametrize(
    "token",
    [
        "null",
        "undefined",
        "none",
        "eyJhbGciOiJub25lIn0.eyJzdWIiOiJ4In0.",
        "garbage.jwt.value",
        "abc",
    ],
)
def test_invalid_tokens_get_identical_generic_401(client, token):
    response = client.get(
        url="/agents/list", headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}


class TestRepairDanglingReferences:
    SCHEMA = "repair_test"

    @pytest.fixture
    def db(self):
        db = Database("postgresql://postgres:postgres@localhost:15432/agent_lab")
        with db.engine.begin() as conn:
            conn.execute(text(f"DROP SCHEMA IF EXISTS {self.SCHEMA} CASCADE"))
        with db.session(self.SCHEMA) as session:
            session.add_all(
                [
                    Integration(id="i_dead", is_active=False, integration_type="x"),
                    Integration(id="i_ok", is_active=True, integration_type="x"),
                    LanguageModel(
                        id="lm_orphan",
                        is_active=True,
                        language_model_tag="t",
                        integration_id="i_dead",
                    ),
                    LanguageModel(
                        id="lm_ok",
                        is_active=True,
                        language_model_tag="t",
                        integration_id="i_ok",
                    ),
                    Agent(id="a_dead", is_active=False, agent_name="a", agent_type="t"),
                    Agent(
                        id="a_orphan_lm",
                        is_active=True,
                        agent_name="a",
                        agent_type="t",
                        language_model_id="lm_orphan",
                    ),
                    Agent(
                        id="a_ok",
                        is_active=True,
                        agent_name="a",
                        agent_type="t",
                        language_model_id="lm_ok",
                    ),
                ]
            )
            session.flush()
            session.add_all(
                [
                    self._message("m_dead_agent", True, "a_dead"),
                    self._message("m_human_gone", False, "a_ok"),
                    self._message("m_reply_orphan", True, "a_ok", "m_human_gone"),
                    self._message("m_ok_human", True, "a_ok"),
                    self._message("m_ok_reply", True, "a_ok", "m_ok_human"),
                ]
            )
            session.commit()
        yield db
        with db.engine.begin() as conn:
            conn.execute(text(f"DROP SCHEMA IF EXISTS {self.SCHEMA} CASCADE"))
        db._initialized_schemas.discard(self.SCHEMA)
        db.engine.dispose()

    @staticmethod
    def _message(id, is_active, agent_id, replies_to=None):
        return Message(
            id=id,
            is_active=is_active,
            agent_id=agent_id,
            message_role="human",
            message_content="c",
            replies_to=replies_to,
        )

    def _state(self, db):
        with db.session(self.SCHEMA) as session:
            return {
                "lm": {r.id: r.is_active for r in session.query(LanguageModel)},
                "agent_lm": {r.id: r.language_model_id for r in session.query(Agent)},
                "msg": {r.id: r.is_active for r in session.query(Message)},
            }

    def test_repair_counts_and_states(self, db):
        counts = repair_dangling_references(db, self.SCHEMA)

        assert counts == {
            "language_models_deactivated": 1,
            "agents_detached": 1,
            "messages_deactivated_by_agent": 1,
            "messages_deactivated_by_reply": 1,
        }
        state = self._state(db)
        assert state["lm"] == {"lm_orphan": False, "lm_ok": True}
        assert state["agent_lm"] == {
            "a_dead": None,
            "a_orphan_lm": None,
            "a_ok": "lm_ok",
        }
        assert state["msg"] == {
            "m_dead_agent": False,
            "m_human_gone": False,
            "m_reply_orphan": False,
            "m_ok_human": True,
            "m_ok_reply": True,
        }

    def test_repair_dry_run_changes_nothing(self, db):
        before = self._state(db)

        counts = repair_dangling_references(db, self.SCHEMA, dry_run=True)

        assert counts == {
            "language_models_deactivated": 1,
            "agents_detached": 1,
            "messages_deactivated_by_agent": 1,
            "messages_deactivated_by_reply": 1,
        }
        assert self._state(db) == before

    def test_repair_is_idempotent(self, db):
        repair_dangling_references(db, self.SCHEMA)

        assert repair_dangling_references(db, self.SCHEMA) == {
            "language_models_deactivated": 0,
            "agents_detached": 0,
            "messages_deactivated_by_agent": 0,
            "messages_deactivated_by_reply": 0,
        }

    def test_list_tenant_schemas_includes_seeded_schema(self, db):
        assert self.SCHEMA in list_tenant_schemas(db)

    def test_main_requires_db_url_env(self, monkeypatch, capsys):
        monkeypatch.delenv(DB_URL_ENV, raising=False)

        assert repair_main([]) == 2
        assert DB_URL_ENV in capsys.readouterr().err

    def test_main_dry_run_reads_db_url_from_env(self, db, monkeypatch, capsys):
        monkeypatch.setenv(DB_URL_ENV, db.engine.url.render_as_string(False))
        before = self._state(db)

        assert repair_main(["--dry-run"]) == 0

        out = capsys.readouterr().out
        assert f"{self.SCHEMA} " in out
        assert "postgres:postgres" not in out
        assert self._state(db) == before
