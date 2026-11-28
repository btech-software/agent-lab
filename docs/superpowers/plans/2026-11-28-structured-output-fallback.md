# Structured Output Fallback Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A language model left on `structured_output_method=default` works against OpenAI-compatible engines that reject `response_format`: it falls back to tool calling automatically, then remembers that choice.

**Architecture:** `StructuredOutputChatOpenAI.with_structured_output` (in `agent_lab/services/agent_types/base.py`) tries the library default first. If that fails with a "response_format not supported" error, the same call runs again with `method="function_calling"`. A callback injected by `get_chat_model` saves `structured_output_method=function_calling` on the language model. Later runs then skip the failing attempt, and the browser model also switches mode, because `get_browser_chat_model` already maps any non-default method to schema-in-prompt.

**Tech Stack:** Python 3.12, langchain-openai (`ChatOpenAI.with_structured_output`), langchain-core runnables, openai SDK exceptions, pytest.

**Spec:** No separate design doc. Source: the 2026-11-28 simulation debugging session on branch `fix/adjusts-simulations-1`. `DeepSeek-V4.1-Flash-1017` behind a LiteLLM gateway returned `400 … structured output (response_format and the guided_* fields) is not supported by this engine yet`. `json_schema` and `json_mode` failed; `function_calling` worked.

## Global Constraints

- Worktree: `/Users/bsantanna/dev/workspace/projects/agent-lab-structured-output-fallback`, branch `feat/structured-output-fallback`, based on `208611b`.
- Don't commit, push, or open PRs: the repo owner handles git. End each task at its review checkpoint.
- The unit tests start a Keycloak container on fixed port `18080`, so only one worktree can run pytest at a time. Before running tests, check that `docker ps --filter publish=18080 -q` prints nothing.
- An explicit `structured_output_method` setting (anything other than `default`) or an explicit `method=` argument is never overridden and never triggers the fallback.
- Setting values must match `^[a-zA-Z0-9._-]+$`. The saved value is exactly `function_calling`.
- Lint gate: `uv run ruff check agent_lab tests && uv run ruff format --check agent_lab tests`.

## Review Focus

1. **A 400 error unrelated to structured output** (context length, bad model tag) must not trigger the fallback or change the saved setting. It should raise exactly as before. Covered by Task 1, `test_fallback_ignores_unrelated_bad_request`.
2. **A pre-existing language model with no `structured_output_method` row:** the API's `update_by_key` raises `LanguageModelNotFoundError` when the row is missing, so the callback must create the row instead. Covered by Task 2, `test_fallback_creates_missing_setting`.
3. **Several structured calls in one run on the same model instance:** the setting is saved once, and later calls on that instance go straight to `function_calling`. Covered by Task 1, `test_fallback_switches_instance_method`.
4. **The fallback call itself fails** (for example, the engine also lacks tools). The fallback's error propagates, and the setting is still saved, since `response_format` is known to be unsupported. Covered by Task 1, `test_fallback_error_propagates`.
5. **The browser tool in the run where the fallback first happens:** it was built before the setting changed, so it may still fail in that run. The next run is fine. This is accepted and documented in Task 2; no test.

---

### Task 1: Fall back to function calling on unsupported `response_format`

**Files:**
- Modify: `agent_lab/services/agent_types/base.py` (helpers near `_require_structured_output` at about line 92; `StructuredOutputChatOpenAI` at about lines 98-118)
- Test: `tests/unit/test_agent_base_models.py`. Extend the class that holds `test_structured_output_method_setting_applied` (about line 117).

**Interfaces:**
- Produces: `_is_response_format_unsupported(error: BaseException) -> bool`. True only for `openai.BadRequestError` whose `str(error).lower()` contains `"response_format"`, `"json_schema"` or `"guided_"`.
- Produces: the field `StructuredOutputChatOpenAI.on_structured_output_fallback: Callable[[str], None] | None = Field(default=None, exclude=True)`. It's called with `"function_calling"` the first time a fallback happens on the instance.
- Produces: the constant `STRUCTURED_OUTPUT_FALLBACK_METHOD = "function_calling"`.

- [ ] **Step 1: Write the failing tests**

Build the errors with `openai.BadRequestError(msg, response=httpx.Response(400, request=httpx.Request("POST", "http://x")), body=None)`. Patch `ChatOpenAI.with_structured_output`, as the neighbouring tests do, so it returns a `RunnableLambda` that raises or returns depending on the `method` kwarg it received.

```python
def test_fallback_on_unsupported_response_format(self, parent_method): ...
    # default method raises BadRequestError("structured output (response_format ...) is not supported")
    # method="function_calling" returns {"answer": "ok"}
    assert chat_model.with_structured_output(dict).invoke("q") == {"answer": "ok"}
    assert parent_method.call_args_list[-1].kwargs["method"] == "function_calling"
    callback.assert_called_once_with("function_calling")

def test_fallback_ignores_unrelated_bad_request(self, parent_method): ...
    # default raises BadRequestError("maximum context length exceeded")
    with pytest.raises(openai.BadRequestError): chat_model.with_structured_output(dict).invoke("q")
    callback.assert_not_called()

def test_fallback_not_used_with_explicit_method_setting(self, parent_method): ...
    # setting structured_output_method=json_schema, engine raises response_format error
    with pytest.raises(openai.BadRequestError): ...
    callback.assert_not_called()

def test_fallback_switches_instance_method(self, parent_method): ...
    # two with_structured_output(...).invoke calls on the same instance
    assert callback.call_count == 1
    assert chat_model.structured_output_method == "function_calling"

def test_fallback_error_propagates(self, parent_method): ...
    # default raises response_format error; function_calling raises BadRequestError("tools not supported")
    with pytest.raises(openai.BadRequestError, match="tools not supported"): ...
    callback.assert_called_once_with("function_calling")
```

Each test builds the model with `_make_agent("openai_api_v1").get_chat_model(...)` and then sets `chat_model.on_structured_output_fallback = callback = MagicMock()`.

- [ ] **Step 2: Run the tests and check they fail**

Run: `uv run --group test pytest tests/unit/test_agent_base_models.py -k fallback -p no:cacheprovider -q`
Expected: 5 failures. `test_fallback_ignores_unrelated_bad_request` and `test_fallback_not_used_with_explicit_method_setting` may already pass; that's fine.

- [ ] **Step 3: Implement the fallback in `StructuredOutputChatOpenAI.with_structured_output`**

When `self.structured_output_method is None` and `"method" not in kwargs`, build `primary` (the library default) and `fallback` (`method=STRUCTURED_OUTPUT_FALLBACK_METHOD`) with `super().with_structured_output`. Combine them in a `RunnableLambda` that invokes `primary` and, on an error matching `_is_response_format_unsupported`, does three things: sets `self.structured_output_method = STRUCTURED_OUTPUT_FALLBACK_METHOD`, calls `on_structured_output_fallback` once (when it's set), then returns `fallback.invoke(input, config)`. Apply this before the existing `include_raw` early return and the retry wrapper, so both paths get the fallback and retries wrap it unchanged. Log the fallback once at `warning` level through `logging.getLogger(__name__)`.

- [ ] **Step 4: Run the tests and check they pass**

Run: `uv run --group test pytest tests/unit/test_agent_base_models.py -p no:cacheprovider -q`
Expected: all pass, including the existing `test_structured_output_*` tests.

- [ ] **Step 5: Checkpoint.** Run the lint gate, then stop for review.

### Task 2: Save the fallback on the language model

**Files:**
- Modify: `agent_lab/services/agent_types/base.py`, `get_chat_model` (about lines 254-300, the `openai_api_v1` branch)
- Modify: `doc/TUTORIAL.md:289`. One sentence: with `default`, a model whose engine rejects `response_format` switches to `function_calling` automatically and the setting is saved.
- Test: `tests/unit/test_agent_base_models.py`, the same class as Task 1.

**Interfaces:**
- Consumes: `StructuredOutputChatOpenAI.on_structured_output_fallback` and `STRUCTURED_OUTPUT_FALLBACK_METHOD` from Task 1. Also `LanguageModelSettingService.update_by_key(language_model_id, setting_key, setting_value, schema)` and `create_language_model_setting(...)` (same arguments), in `agent_lab/services/language_model_settings.py`.

- [ ] **Step 1: Write the failing tests**

```python
def test_fallback_updates_existing_setting(self): ...
    # settings list contains structured_output_method=default
    chat_model.on_structured_output_fallback("function_calling")
    agent.language_model_setting_service.update_by_key.assert_called_once_with(
        language_model_id=language_model.id, setting_key="structured_output_method",
        setting_value="function_calling", schema="test")

def test_fallback_creates_missing_setting(self): ...
    # settings list has no structured_output_method row
    chat_model.on_structured_output_fallback("function_calling")
    agent.language_model_setting_service.create_language_model_setting.assert_called_once_with(
        language_model_id=language_model.id, setting_key="structured_output_method",
        setting_value="function_calling", schema="test")
    agent.language_model_setting_service.update_by_key.assert_not_called()

def test_explicit_setting_has_no_fallback_callback(self): ...
    # setting structured_output_method=function_calling
    assert chat_model.on_structured_output_fallback is None
```

- [ ] **Step 2: Run the tests and check they fail**

Run: `uv run --group test pytest tests/unit/test_agent_base_models.py -k "fallback or callback" -p no:cacheprovider -q`
Expected: the 3 new tests fail.

- [ ] **Step 3: Pass the callback from `get_chat_model`**

Only when `_structured_output_method(lm_settings_dict) is None`, set `on_structured_output_fallback` to a closure. It calls `update_by_key` if `"structured_output_method" in lm_settings_dict`, otherwise `create_language_model_setting`, using `language_model.id` and `schema`.

- [ ] **Step 4: Run the whole unit suite and check it passes**

Run: `uv run --group test pytest tests/unit -p no:cacheprovider -q`
Expected: all pass. The baseline at `208611b` is 529 passing tests.

- [ ] **Step 5: Live check against the gateway that failed (optional; needs `.env`)**

In `tests/simulation/common/llm_factory.py`, temporarily change `self._structured_output_method = "function_calling"` to `None`. Run `env -u LANGWATCH_ENDPOINT -u LANGWATCH_API_KEY uv run --env-file .env --group test pytest tests/simulation/scenario/reference_agents/test_adaptative_rag_agent.py -m agent_test -p no:cacheprovider`.
Expected: PASS, and the log shows the fallback warning once. Revert the temporary edit afterwards.

- [ ] **Step 6: Checkpoint.** Run the lint gate, then stop for review.
