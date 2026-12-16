import argparse
import json
import os
import sys

from sqlalchemy import exists
from sqlalchemy.orm import aliased
from sqlalchemy.sql import text

from agent_lab.domain.models import Agent, Integration, LanguageModel, Message
from agent_lab.infrastructure.database.sql import Database

DB_URL_ENV = "AGENT_LAB_DB_URL"


def repair_dangling_references(
    db: Database, schema: str, dry_run: bool = False
) -> dict[str, int]:
    """Repair rows orphaned by deletes made before the cascades existed."""
    parent_message = aliased(Message)
    with db.session(schema) as session:
        language_models = (
            session.query(LanguageModel)
            .filter(
                LanguageModel.is_active,
                LanguageModel.integration_id.isnot(None),
                ~exists().where(
                    Integration.id == LanguageModel.integration_id,
                    Integration.is_active,
                ),
            )
            .update({LanguageModel.is_active: False}, synchronize_session=False)
        )
        agents = (
            session.query(Agent)
            .filter(
                Agent.language_model_id.isnot(None),
                ~exists().where(
                    LanguageModel.id == Agent.language_model_id,
                    LanguageModel.is_active,
                ),
            )
            .update({Agent.language_model_id: None}, synchronize_session=False)
        )
        by_agent = (
            session.query(Message)
            .filter(
                Message.is_active,
                ~exists().where(Agent.id == Message.agent_id, Agent.is_active),
            )
            .update({Message.is_active: False}, synchronize_session=False)
        )
        by_reply = (
            session.query(Message)
            .filter(
                Message.is_active,
                Message.replies_to.isnot(None),
                ~exists().where(
                    parent_message.id == Message.replies_to,
                    parent_message.is_active,
                ),
            )
            .update({Message.is_active: False}, synchronize_session=False)
        )
        if dry_run:
            session.rollback()
        else:
            session.commit()
    return {
        "language_models_deactivated": language_models,
        "agents_detached": agents,
        "messages_deactivated_by_agent": by_agent,
        "messages_deactivated_by_reply": by_reply,
    }


def list_tenant_schemas(db: Database) -> list[str]:
    with db.engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT DISTINCT table_schema FROM information_schema.tables "
                "WHERE table_name = 'agents' ORDER BY 1"
            )
        )
        return [row[0] for row in rows]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Repair dangling references in every tenant schema. "
            f"Reads the database URL from the {DB_URL_ENV} environment variable."
        )
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    # The URL carries credentials: take it from the environment, never argv
    # (visible in process listings and shell history).
    db_url = os.environ.get(DB_URL_ENV, "").strip()
    if not db_url:
        print(f"{DB_URL_ENV} is not set", file=sys.stderr)
        return 2

    db = Database(db_url)
    try:
        for schema in list_tenant_schemas(db):
            counts = repair_dangling_references(db, schema, dry_run=args.dry_run)
            print(f"{schema} {json.dumps(counts)}")
    finally:
        db.engine.dispose()
    return 0


if __name__ == "__main__":
    sys.exit(main())
