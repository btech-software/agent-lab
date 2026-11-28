import os

import pytest
from starlette.testclient import TestClient

from agent_lab.main import app
from tests.simulation.common.reference_agents import image_vision_document_agent
from tests.simulation.langfuse.runner import run_simulation


@pytest.fixture
def client():
    return TestClient(app)


@pytest.mark.agent_test
@pytest.mark.skipif(
    condition=os.getenv("BUILD_WORKFLOW") == "True", reason="Skip Github CI."
)
def test_image_vision_document_agent(client, langfuse_client):
    results = run_simulation(
        langfuse_client, client, "vision_document", image_vision_document_agent
    )

    failed = [result for result in results if not result["passed"]]
    assert not failed, f"LLM judge rejected items: {failed}"
