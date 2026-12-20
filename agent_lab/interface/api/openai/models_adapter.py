from datetime import datetime

from agent_lab.interface.api.openai.schema import OpenAIModel, OpenAIModelList
from agent_lab.services.agents import AgentService


class OpenAIModelsAdapter:
    """OpenAI Models adapter backed by the configured agents list.

    Each configured agent is exposed as an OpenAI model whose id is the agent
    name, so clients can pass a discovered model directly as `model` to
    `POST /v1/chat/completions`.
    """

    def __init__(self, agent_service: AgentService) -> None:
        self.agent_service = agent_service

    def list_models(self, schema: str) -> OpenAIModelList:
        return OpenAIModelList(
            data=[
                OpenAIModel(
                    id=agent.agent_name,
                    created=_created_timestamp(agent.created_at),
                    owned_by="agent-lab",
                )
                for agent in self.agent_service.get_agents(schema)
            ]
        )


def _created_timestamp(created_at) -> int:
    if isinstance(created_at, datetime):
        return int(created_at.timestamp())
    return 0
