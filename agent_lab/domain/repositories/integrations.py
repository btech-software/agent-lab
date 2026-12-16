import logging
from datetime import datetime
from uuid import uuid4

import hvac
from typing_extensions import Iterator

from agent_lab.domain.exceptions.base import NotFoundError
from agent_lab.domain.models import Agent, Integration, LanguageModel
from agent_lab.infrastructure.database.sql import Database

logger = logging.getLogger(__name__)


class IntegrationRepository:
    def __init__(
        self,
        db: Database,
        vault_client: hvac.Client,
    ) -> None:
        self.db = db
        self.vault_client = vault_client

    def get_all(self, schema: str) -> Iterator[Integration]:
        with self.db.session(schema_name=schema) as session:
            return session.query(Integration).filter(Integration.is_active).all()

    def get_by_id(self, integration_id: str, schema: str) -> Integration:
        with self.db.session(schema_name=schema) as session:
            integration = (
                session.query(Integration)
                .filter(Integration.id == integration_id, Integration.is_active)
                .first()
            )
            if not integration:
                raise IntegrationNotFoundError(integration_id)
            return integration

    def add(
        self, integration_type: str, api_endpoint: str, api_key: str, schema: str
    ) -> Integration:
        gen_id = uuid4()
        self.vault_client.secrets.kv.v2.create_or_update_secret(
            path=f"integration_{gen_id}",
            secret={"api_endpoint": api_endpoint, "api_key": api_key},
        )

        committed = False
        try:
            with self.db.session(schema_name=schema) as session:
                integration = Integration(
                    id=str(gen_id),
                    created_at=datetime.now(),
                    is_active=True,
                    integration_type=integration_type,
                )
                session.add(integration)
                session.commit()
                committed = True
                session.refresh(integration)
                return integration
        except Exception:
            # only an uncommitted row leaves the secret orphaned
            if not committed:
                self._discard_secret(str(gen_id))
            raise

    def delete_by_id(self, integration_id: str, schema: str) -> None:
        with self.db.session(schema_name=schema) as session:
            entity: Integration = (
                session.query(Integration)
                .filter(Integration.id == integration_id, Integration.is_active)
                .first()
            )
            if not entity:
                raise IntegrationNotFoundError(integration_id)

            entity.is_active = False
            language_model_ids = []
            for language_model in (
                session.query(LanguageModel)
                .filter(
                    LanguageModel.integration_id == integration_id,
                    LanguageModel.is_active,
                )
                .all()
            ):
                language_model.is_active = False
                language_model_ids.append(language_model.id)
            if language_model_ids:
                session.query(Agent).filter(
                    Agent.language_model_id.in_(language_model_ids)
                ).update({Agent.language_model_id: None}, synchronize_session=False)
            session.commit()
        self._discard_secret(integration_id)

    def _discard_secret(self, integration_id: str) -> None:
        # best effort: a Vault failure must not mask the caller's outcome
        path = f"integration_{integration_id}"
        try:
            self.vault_client.secrets.kv.v2.delete_metadata_and_all_versions(path=path)
        except Exception:
            logger.exception(f"Could not delete Vault secret {path}")


class IntegrationNotFoundError(NotFoundError):
    entity_name: str = "Integration"
