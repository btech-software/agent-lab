# Provider Error Responses Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** When the language model provider rejects a call or can't be reached during an agent run, the API returns a `502`/`504` saying what the provider said, instead of a bare `500 Internal Server Error`.

**Architecture:** Every agent run, from REST `/messages/post` and from MCP, goes through `run_agent` in `agent_lab/services/agent_types/base.py`. `run_agent` catches exceptions, walks the `__cause__`/`__context__` chain for an openai or anthropic SDK error, and re-raises it as a new domain `HTTPException` subclass. The existing `http_exception_handler` in `agent_lab/app_factory.py:311` already turns `HTTPException` into JSON `{"detail": ...}`, so no handler changes are needed.

**Tech Stack:** FastAPI, anyio, openai and anthropic SDK exceptions, pytest and TestClient.

**Spec:** No separate design doc. Source: the 2026-11-28 simulation debugging session. A gateway `400 … response_format … not supported` escaped `post_message` uncaught: the logs showed `logging_middleware … An error occurred during request processing`, and the client got an opaque 500.

## Global Constraints

- Worktree: `/Users/bsantanna/dev/workspace/projects/agent-lab-provider-error-responses`, branch `feat/provider-error-responses`, based on `208611b`.
- Don't commit, push, or open PRs: the repo owner handles git. End each task at its review checkpoint.
- The unit and integration tests start a Keycloak container on fixed port `18080`, so only one worktree can run pytest at a time. Before running tests, check that `docker ps --filter publish=18080 -q` prints nothing.
- Status codes: `504` for `openai.APITimeoutError` and `anthropic.APITimeoutError`; `502` for every other provider status or connection error.
- Detail text: `Language model provider error (<provider status>): <reason>` when the provider returned a status, and `Language model provider error: <reason>` otherwise. Cut `<reason>` to 500 characters.
- Errors that aren't provider errors propagate exactly as they do today.
- Lint gate: `uv run ruff check agent_lab tests && uv run ruff format --check agent_lab tests`.

## Review Focus

1. **A provider error wrapped in another exception.** LangGraph nodes and tools can re-raise with `raise X from e`. The original must still be found through `__cause__`/`__context__`, with protection against cycles. Covered by Task 1, `test_provider_error_found_in_cause_chain`.
2. **An error body that isn't the OpenAI shape** (`body` is `None` or a string, as some gateways send). Fall back to `error.message`, which must not raise `KeyError` or `TypeError`. Covered by Task 1, `test_reason_from_non_dict_body`.
3. **Domain `HTTPException`s raised during a run**, for example `NotFoundError` or `ConfigurationError`. They must keep their status codes and not be remapped. Covered by Task 1, `test_http_exceptions_pass_through`.
4. **MCP `post_message`** also goes through `run_agent`, so MCP clients get the readable error as their tool error. No new test: the shared code path is covered by Task 1, and `tests/unit/test_mcp_server.py` must stay green.
5. **The human message is already saved when the run fails,** so the conversation has a question with no reply. This is accepted (non-goal). The new test only checks the response, not stored history.

---

### Task 1: Map provider errors in `run_agent`

**Files:**
- Modify: `agent_lab/domain/exceptions/base.py`. Add the class next to `ConfigurationError` and match its style.
- Modify: `agent_lab/services/agent_types/base.py`, `run_agent` at about line 133.
- Test: `tests/unit/test_service_messages.py`. Add a class `TestRunAgentProviderErrors` next to `TestAgentRunLimiter`.

**Interfaces:**
- Produces: `class LanguageModelProviderError(HTTPException)` with `__init__(self, reason: str, provider_status: int | None = None, status_code: int = 502)`. Its detail follows the Global Constraints format.
- Produces: `_as_provider_error(error: BaseException) -> LanguageModelProviderError | None` in `base.py`. It walks `error`, then `__cause__`, then `__context__` (tracking visited ids). For the first `openai.APIStatusError` or `anthropic.APIStatusError` it uses `status_code` and a reason: `body["error"]["message"]` when that's a dict, otherwise `error.message`. Connection errors give `provider_status=None`, and timeouts give `status_code=504`.
- `run_agent(agent, message_request, schema)` keeps its signature. On a mapped error it logs `warning` with the agent type, then does `raise mapped from error`.

- [ ] **Step 1: Write the failing tests**

Build the SDK errors with `httpx.Request("POST", "http://x")` / `httpx.Response(<code>, request=...)`. Use `agent = MagicMock()` with `agent.process_message.side_effect = <error>`.

```python
async def test_status_error_becomes_502(self):
    # openai.BadRequestError(..., body={"error": {"message": "response_format not supported"}})
    with pytest.raises(LanguageModelProviderError) as info: await run_agent(agent, "hi", "test")
    assert info.value.status_code == 502
    assert info.value.detail == "Language model provider error (400): response_format not supported"

async def test_connection_error_becomes_502(self):
    # openai.APIConnectionError(request=...)
    assert info.value.status_code == 502
    assert info.value.detail.startswith("Language model provider error: ")

async def test_timeout_becomes_504(self):          # openai.APITimeoutError(request=...)
async def test_anthropic_status_error_becomes_502(self):  # anthropic.RateLimitError, status 429, "(429)" in detail
async def test_provider_error_found_in_cause_chain(self):
    # side_effect raises RuntimeError("wrapped") from an openai.BadRequestError
    assert info.value.status_code == 502
async def test_reason_from_non_dict_body(self):    # body="upstream exploded" -> detail ends with error.message
async def test_reason_truncated(self):             # 2000-char message -> len(reason part) == 500
async def test_http_exceptions_pass_through(self): # ConfigurationError("x") is raised unchanged, status 500
async def test_other_errors_pass_through(self):    # ValueError("boom") is raised unchanged
```

- [ ] **Step 2: Run the tests and check they fail**

Run: `uv run --group test pytest tests/unit/test_service_messages.py -k ProviderErrors -p no:cacheprovider -q`
Expected: an ImportError for `LanguageModelProviderError`, or the provider-error tests fail.

- [ ] **Step 3: Implement `LanguageModelProviderError`, `_as_provider_error` and the `try/except` in `run_agent`**

- [ ] **Step 4: Run the tests and check they pass**

Run: `uv run --group test pytest tests/unit -p no:cacheprovider -q`
Expected: all pass. The baseline at `208611b` is 529 passing tests. `TestAgentRunLimiter` and `tests/unit/test_mcp_server.py` must stay green.

- [ ] **Step 5: Checkpoint.** Run the lint gate, then stop for review.

### Task 2: End-to-end check through `/messages/post`

**Files:**
- Test: `tests/integration/test_messages_endpoint.py`, class `TestMessagesEndpoints`.
- Modify: the error-responses section of `doc/` that lists `/messages/post` statuses, if there is one (check `grep -rn "messages/post" doc`). Add the 502 and 504 rows. Also add `502` and `504` entries to the `responses=` dict of `post_message` in `agent_lab/interface/api/messages/endpoints.py`, in the same style as the existing `404` entry.

**Interfaces:**
- Consumes: `LanguageModelProviderError` and the mapped `run_agent` from Task 1.

- [ ] **Step 1: Write the failing test**

```python
@pytest.mark.asyncio
async def test_post_message_provider_unreachable_bad_gateway(self, client):
    # integration api_endpoint="http://127.0.0.1:9/v1" (nothing listens), agent_type="react_rag"
    # post a message to it
    assert response.status_code == 502
    assert response.json()["detail"].startswith("Language model provider error")
```

Reuse the `_create_agent` flow with an `agent_type` parameter added (default `"test_echo"`, so existing callers don't change), plus an `api_endpoint` parameter. If `react_rag` fails before it calls the model, use the first agent type whose run calls the chat model straight away, and say which one you chose in the review.

- [ ] **Step 2: Run the test and check it fails**

Run without Task 1's change, using `git stash` on Task 1's files (or check this first, before Task 1): `uv run --group test pytest tests/integration/test_messages_endpoint.py -k provider_unreachable -p no:cacheprovider -q`
Expected: the TestClient re-raises `openai.APIConnectionError`, or the response is 500.

- [ ] **Step 3: Apply the docs and `responses=` changes. The behaviour comes from Task 1.**

- [ ] **Step 4: Run the test and check it passes**

Run: `uv run --group test pytest tests/integration/test_messages_endpoint.py -p no:cacheprovider -q`
Expected: all pass. The SDK retries can make this test take about 10 s.

- [ ] **Step 5: Checkpoint.** Run the lint gate, then stop for review.
