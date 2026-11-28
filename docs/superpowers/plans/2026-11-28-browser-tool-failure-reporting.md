# Browser Tool Failure Reporting Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** When the inner browser-use agent fails, `browser_tool` tells the calling agent so, with the errors, instead of returning `{"result_content": null}` as if nothing went wrong.

**Architecture:** A pure function `format_browser_result(history)` in `agent_lab/services/agent_types/base.py` turns browser-use's `AgentHistoryList` into the tool's JSON result, including `success` and `errors`. `browser_tool_call`, which is excluded from coverage because it drives a live browser, uses it and logs failures. The tool's docstring tells the calling model to report a failed browser task rather than guess.

**Tech Stack:** browser-use 0.11.13 (`AgentHistoryList.final_result() / is_successful() / errors()`), langchain-core tools, pytest.

**Spec:** No separate design doc. Source: the 2026-11-28 simulation debugging session. In the LangWatch browser test the inner agent logged `❌ Result failed 1/6 … 6/6` (each a gateway 400 error), and the tool still returned `{"result_content": null}`. The outer agent carried on, and in one run it passed raw tool-call markup to the user.

## Global Constraints

- Worktree: `/Users/bsantanna/dev/workspace/projects/agent-lab-browser-tool-failure-reporting`, branch `feat/browser-tool-failure-reporting`, based on `208611b`.
- Don't commit, push, or open PRs: the repo owner handles git. End each task at its review checkpoint.
- The unit tests start a Keycloak container on fixed port `18080`, so only one worktree can run pytest at a time. Before running tests, check that `docker ps --filter publish=18080 -q` prints nothing.
- The JSON keys are exactly `result_content` (kept for compatibility), `success` and `errors`. `errors` holds the last 3 non-empty step errors, each cut to 500 characters.
- Non-goals: retry counts (`max_failures`), handling of exceptions raised by `browser_agent.run()` (LangGraph's ToolNode already returns those to the model), and the gateway's tool-call markup leak.
- Lint gate: `uv run ruff check agent_lab tests && uv run ruff format --check agent_lab tests`.

## Review Focus

1. **A successful run that still had step errors** (for example, one retry, then done). `success` is true, the `result_content` is kept, and the earlier errors are listed but must not make the result look failed. Covered by `test_success_with_recovered_errors`.
2. **A run that stopped without finishing** (`is_successful()` returns `None` and there's no final result). Report `success: false`, not `null`, so the model gets a clear signal. Covered by `test_not_done_reports_failure`.
3. **An empty history** (the browser never got a step in). Don't raise; report `success: false` with no errors. Covered by `test_empty_history`.
4. **Very long error strings** (gateway errors are several hundred characters). Cut them so the tool result doesn't take over the context window. Covered by `test_errors_truncated_and_limited`.
5. **Non-ASCII page text in `result_content`**, for example the Portuguese and accented text the voice memos and Wikipedia tasks produce. It must round-trip through `json.loads` unchanged. Covered by `test_unicode_result_round_trips`.

---

### Task 1: Report browser success and errors from `browser_tool`

**Files:**
- Modify: `agent_lab/services/agent_types/base.py`. Add `format_browser_result` at module level near the other helpers (about line 92), and change `get_web_browser_tool` / `browser_tool_call` (about lines 850-895): the result line and the docstring.
- Test: `tests/unit/test_agent_base_models.py`. Add a class `TestFormatBrowserResult` next to `TestWebAgentBase`.

**Interfaces:**
- Produces: `format_browser_result(history) -> str`. `history` is anything with `final_result() -> str | None`, `is_successful() -> bool | None` and `errors() -> list[str | None]` (browser-use's `AgentHistoryList`). It returns `json.dumps({"result_content": ..., "success": bool, "errors": list[str]})`. `success` is `history.is_successful() is True`.
- `browser_tool_call` returns `format_browser_result(result)` and logs `warning` when `success` is false.
- Docstring addition (exact copy): `The result reports "success" and any "errors"; if success is false, tell the user the browser task failed and why instead of answering from memory.`

- [ ] **Step 1: Write the failing tests**

Use `MagicMock(final_result=MagicMock(return_value=...), is_successful=MagicMock(return_value=...), errors=MagicMock(return_value=[...]))`.

```python
def test_successful_result(self):
    data = json.loads(format_browser_result(history(final="Paris", success=True, errors=[None, None])))
    assert data == {"result_content": "Paris", "success": True, "errors": []}

def test_failed_run_reports_errors(self):
    # final=None, success=None, errors=["e1", "e2", "e3", "e4"]
    assert data == {"result_content": None, "success": False, "errors": ["e2", "e3", "e4"]}

def test_success_with_recovered_errors(self):
    # final="done", success=True, errors=["timeout", None]
    assert data["success"] is True and data["result_content"] == "done" and data["errors"] == ["timeout"]

def test_not_done_reports_failure(self):    # final=None, success=None, errors=[None, None] (steps ran, none finished) -> success False, errors []
def test_empty_history(self):               # final=None, success=None, errors=[] (no steps) -> no raise, success False
def test_errors_truncated_and_limited(self):# 5 errors of 2000 chars -> 3 errors, each len 500
def test_unicode_result_round_trips(self):  # final="Reunião às 11h" -> json.loads(...)["result_content"] == "Reunião às 11h"

def test_browser_tool_docstring_mentions_failure(self):
    tool = TestWebAgentBase()._agent("openai_api_v1").get_web_browser_tool("agent-1", "test")  # mock get_browser_chat_model, as in test_get_web_browser_tool_returns_tool
    assert 'if success is false, tell the user the browser task failed' in tool.description
```

- [ ] **Step 2: Run the tests and check they fail**

Run: `uv run --group test pytest tests/unit/test_agent_base_models.py -k "FormatBrowserResult or docstring_mentions_failure" -p no:cacheprovider -q`
Expected: an ImportError for `format_browser_result`, and the docstring test fails.

- [ ] **Step 3: Implement `format_browser_result`, use it in `browser_tool_call`, and extend the docstring**

- [ ] **Step 4: Run the tests and check they pass**

Run: `uv run --group test pytest tests/unit -p no:cacheprovider -q`
Expected: all pass. The baseline at `208611b` is 529 passing tests.

- [ ] **Step 5: Live check (optional; needs `.env` and the CDP browser)**

Run: `env -u LANGWATCH_ENDPOINT -u LANGWATCH_API_KEY uv run --env-file .env --group test pytest tests/simulation/scenario/reference_agents/test_browser_automation_agent.py -m agent_test -p no:cacheprovider`
Expected: PASS, and the log line `Browser tool completed successfully, result: {"result_content": ..., "success": true, ...}`.

- [ ] **Step 6: Checkpoint.** Run the lint gate, then stop for review.
