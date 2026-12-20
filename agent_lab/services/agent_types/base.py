import asyncio
import json
import logging
import os
import shlex
import uuid
from abc import ABC, abstractmethod
from datetime import timedelta, datetime, timezone
from urllib.parse import urlparse

import anthropic
import anyio
import anyio.to_thread
import hvac
import icalendar
import openai
from browser_use import (
    llm as browser_use_llm,
    Agent as BrowserAgent,
    Browser,
    ChatOpenAI as BrowserChatOpenAI,
    ChatAnthropic as BrowserChatAnthropic,
)
from dependency_injector.providers import Configuration
from fastapi import HTTPException
from jinja2 import Environment, DictLoader, select_autoescape
from langchain_anthropic import ChatAnthropic
from langchain_core.embeddings import Embeddings
from langchain_core.exceptions import OutputParserException
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import tool, BaseTool
from langchain_xai import ChatXAI
from langchain_community.tools import DuckDuckGoSearchResults
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from markitdown import MarkItDown
from langgraph.constants import END
from langgraph.graph import MessagesState
from langgraph.types import Command
from openai import OpenAI
from pydantic import Field
from typesafe_sdk import Choice, Noul, TypeSafeClient
from typing_extensions import Annotated, Callable, List, Literal, TypeVar

from agent_lab.domain.exceptions.base import (
    ConfigurationError,
    LanguageModelProviderError,
    ResourceNotFoundError,
)
from agent_lab.domain.models import Agent, Integration, LanguageModel
from agent_lab.infrastructure.database.checkpoints import GraphPersistenceFactory
from agent_lab.infrastructure.database.vectors import DocumentRepository
from agent_lab.infrastructure.metrics.tracing import (
    trace_agent_message,
    set_current_trace_io,
)
from agent_lab.interface.api.messages.schema import MessageRequest, Message
from agent_lab.services.agent_settings import AgentSettingService
from agent_lab.services.agents import AgentService
from agent_lab.services.agent_types.schema import BinaryDecision
from agent_lab.services.attachments import AttachmentService
from agent_lab.services.endpoint_guard import validate_integration_endpoint
from agent_lab.services.integrations import IntegrationService
from agent_lab.services.language_model_settings import LanguageModelSettingService
from agent_lab.services.language_models import LanguageModelService
from agent_lab.services.stream_context import current_stream_id
from agent_lab.services.tasks import TaskNotificationService, TaskProgress


def join_messages(left: List, right: List) -> List:
    if not isinstance(left, list):
        left = [left]
    if not isinstance(right, list):
        right = [right]

    combined = left + right

    unique_messages = []
    for msg in combined:
        if msg not in unique_messages:
            unique_messages.append(msg)

    return unique_messages


def format_browser_result(history) -> str:
    # keep the last 3 non-empty step errors, cut so a failed run can't flood
    # the calling model's context
    errors = [error[:500] for error in history.errors() if error]
    return json.dumps(
        {
            "result_content": history.final_result(),
            "success": history.is_successful() is True,
            "errors": errors[-3:],
        }
    )


def _structured_output_method(lm_settings_dict: dict) -> str | None:
    # absent (pre-existing models) or "default" keeps the library default
    method = lm_settings_dict.get("structured_output_method")
    return None if method in (None, "default") else method


# attempts for a structured output call before giving up
STRUCTURED_OUTPUT_ATTEMPTS = 3


class StructuredOutputMissingError(Exception):
    """The model answered without the requested structured output."""


def _require_structured_output(result):
    if result is None:
        raise StructuredOutputMissingError("model returned no structured output")
    return result


# structured output method used when an engine rejects the library default
STRUCTURED_OUTPUT_FALLBACK_METHOD = "function_calling"


def _is_response_format_unsupported(error: BaseException) -> bool:
    if not isinstance(error, openai.BadRequestError):
        return False
    message = str(error).lower()
    # "invalid schema for response_format" means one schema isn't strict
    # compatible, not that the engine lacks response_format support
    if "invalid schema" in message:
        return False
    return any(
        token in message for token in ("response_format", "json_schema", "guided_")
    )


class StructuredOutputChatOpenAI(ChatOpenAI):
    # default with_structured_output method, set per language model; models
    # differ in which method they handle reliably (e.g. gpt-oss needs
    # function_calling on ollama). None keeps the library default.
    structured_output_method: str | None = None
    # called with STRUCTURED_OUTPUT_FALLBACK_METHOD the first time an engine
    # rejects the library default; the agent saves it on the language model.
    on_structured_output_fallback: Callable[[str], None] | None = Field(
        default=None, exclude=True
    )

    def with_structured_output(self, schema=None, **kwargs):
        if self.structured_output_method is not None:
            kwargs.setdefault("method", self.structured_output_method)
        if self.structured_output_method is None and "method" not in kwargs:
            runnable = self._with_structured_output_fallback(schema, **kwargs)
        else:
            runnable = super().with_structured_output(schema, **kwargs)
        if kwargs.get("include_raw"):
            # callers asking for the raw output handle parsing failures themselves
            return runnable
        # openai-compatible servers such as ollama don't enforce tool_choice, so
        # models occasionally answer in plain text; retry instead of returning None
        return (runnable | RunnableLambda(_require_structured_output)).with_retry(
            retry_if_exception_type=(
                StructuredOutputMissingError,
                OutputParserException,
            ),
            stop_after_attempt=STRUCTURED_OUTPUT_ATTEMPTS,
        )

    def _switch_to_structured_output_fallback(self) -> None:
        logger = logging.getLogger(__name__)
        logger.warning(
            "engine for model %s rejected the default structured "
            "output method; falling back to %s",
            self.model_name,
            STRUCTURED_OUTPUT_FALLBACK_METHOD,
        )
        self.structured_output_method = STRUCTURED_OUTPUT_FALLBACK_METHOD
        if self.on_structured_output_fallback is not None:
            # saving the setting is an optimisation for later runs;
            # never let it fail the current call
            try:
                self.on_structured_output_fallback(STRUCTURED_OUTPUT_FALLBACK_METHOD)
            except Exception:
                logger.warning(
                    "could not save structured_output_method=%s for model %s",
                    STRUCTURED_OUTPUT_FALLBACK_METHOD,
                    self.model_name,
                    exc_info=True,
                )

    def _with_structured_output_fallback(self, schema, **kwargs):
        primary = super().with_structured_output(schema, **kwargs)
        fallback = super().with_structured_output(
            schema, method=STRUCTURED_OUTPUT_FALLBACK_METHOD, **kwargs
        )

        def invoke_with_fallback(input, config=None):
            # already switched (earlier call or retry): skip the known 400
            if self.structured_output_method == STRUCTURED_OUTPUT_FALLBACK_METHOD:
                return fallback.invoke(input, config)
            try:
                return primary.invoke(input, config)
            except Exception as error:
                if not _is_response_format_unsupported(error):
                    raise
                if self.structured_output_method is None:
                    self._switch_to_structured_output_fallback()
                return fallback.invoke(input, config)

        return RunnableLambda(invoke_with_fallback)


# minimum jev noul probability for a 'yes' decision
JEV_DECISION_THRESHOLD = 0.5

DecisionT = TypeVar("DecisionT")

# Agent runs are synchronous and long: they run on worker threads with their own
# limiter so they never take anyio's default tokens (used by sync endpoints
# such as the status probes), and stay below the checkpointer pool (max 20).
AGENT_RUN_LIMITER = anyio.CapacityLimiter(16)


def _provider_error_reason(error) -> str:
    body = getattr(error, "body", None)
    if isinstance(body, dict):
        error_body = body.get("error")
        if isinstance(error_body, dict):
            message = error_body.get("message")
            if isinstance(message, str):
                return message
    return getattr(error, "message", None) or str(error)


def _as_provider_error(error: BaseException) -> LanguageModelProviderError | None:
    visited: set[int] = set()
    stack = [error]
    while stack:
        current = stack.pop()
        if current is None or id(current) in visited:
            continue
        visited.add(id(current))
        if isinstance(current, HTTPException):
            return None
        if isinstance(current, (openai.APIStatusError, anthropic.APIStatusError)):
            return LanguageModelProviderError(
                _provider_error_reason(current),
                provider_status=current.status_code,
            )
        if isinstance(current, (openai.APITimeoutError, anthropic.APITimeoutError)):
            return LanguageModelProviderError(
                _provider_error_reason(current), status_code=504
            )
        if isinstance(
            current, (openai.APIConnectionError, anthropic.APIConnectionError)
        ):
            return LanguageModelProviderError(_provider_error_reason(current))
        # pop() takes the last item: check __cause__ before __context__, and
        # skip the context when "raise ... from" suppressed it
        if not current.__suppress_context__:
            stack.append(current.__context__)
        stack.append(current.__cause__)
    return None


async def run_agent(agent: "AgentBase", message_request, schema: str):
    try:
        return await anyio.to_thread.run_sync(
            agent.process_message, message_request, schema, limiter=AGENT_RUN_LIMITER
        )
    except Exception as error:
        mapped = _as_provider_error(error)
        if mapped is None:
            raise
        agent_type = getattr(agent, "agent_type", type(agent).__name__)
        logging.getLogger(__name__).warning(
            f"Language model provider error for agent type '{agent_type}': "
            f"{mapped.detail}"
        )
        raise mapped from error


class DecisionState(MessagesState):
    agent_id: str
    schema: str
    decision_engine: str
    jev_integration_id: str


class AgentUtils:
    def __init__(
        self,
        agent_service: AgentService,
        agent_setting_service: AgentSettingService,
        attachment_service: AttachmentService,
        language_model_service: LanguageModelService,
        language_model_setting_service: LanguageModelSettingService,
        integration_service: IntegrationService,
        vault_client: hvac.Client,
        graph_persistence_factory: GraphPersistenceFactory,
        document_repository: DocumentRepository,
        task_notification_service: TaskNotificationService,
        config: Configuration,
    ):
        self.config = config
        self.agent_service = agent_service
        self.agent_setting_service = agent_setting_service
        self.attachment_service = attachment_service
        self.language_model_service = language_model_service
        self.language_model_setting_service = language_model_setting_service
        self.integration_service = integration_service
        self.vault_client = vault_client
        self.graph_persistence_factory = graph_persistence_factory
        self.document_repository = document_repository
        self.task_notification_service = task_notification_service


class AgentBase(ABC):
    # engine for is_yes/choose decisions: "llm" or "jev" (jev needs a
    # typesafe_api_v1 integration and falls back to the llm otherwise)
    default_decision_engine = "llm"

    def __init__(self, agent_utils: AgentUtils):
        self.base_url = agent_utils.config.get("api_base_url")
        self.agent_service = agent_utils.agent_service
        self.agent_setting_service = agent_utils.agent_setting_service
        self.attachment_service = agent_utils.attachment_service
        self.document_repository = agent_utils.document_repository
        self.language_model_service = agent_utils.language_model_service
        self.language_model_setting_service = agent_utils.language_model_setting_service
        self.integration_service = agent_utils.integration_service
        self.task_notification_service = agent_utils.task_notification_service
        self.vault_client = agent_utils.vault_client
        self.allow_private_integration_endpoints = bool(
            (agent_utils.config.get("security") or {}).get(
                "allow_private_integration_endpoints", False
            )
        )
        self.logger = logging.getLogger(__name__)

    @abstractmethod
    def create_default_settings(self, agent_id: str, schema: str):
        pass

    @abstractmethod
    def get_input_params(self, message_request: MessageRequest, schema: str) -> dict:
        pass

    @abstractmethod
    def process_message(self, message_request: MessageRequest, schema: str) -> Message:
        pass

    def invoke_workflow(
        self, workflow, inputs: dict, config: dict, agent_id: str
    ) -> dict:
        if current_stream_id() is None:
            return workflow.invoke(inputs, config)
        for chunk, _metadata in workflow.stream(inputs, config, stream_mode="messages"):
            text = self._chunk_text(chunk)
            if text:
                self.task_notification_service.publish_delta(agent_id, text)
        return workflow.get_state(config).values

    def _chunk_text(self, chunk) -> str:
        content = getattr(chunk, "content", "")
        if isinstance(content, str):
            return content
        if not isinstance(content, list):
            return ""
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif (
                isinstance(block, dict)
                and block.get("type") == "text"
                and isinstance(block.get("text"), str)
            ):
                parts.append(block["text"])
        return "".join(parts)

    def format_response(self, workflow_state: MessagesState) -> (str, dict):
        response_data = {
            "messages": [
                json.loads(message.model_dump_json())
                for message in workflow_state["messages"]
            ]
        }
        return response_data["messages"][-1]["content"], response_data

    def get_language_model_integration(
        self, agent: Agent, schema: str
    ) -> (LanguageModel, Integration):
        language_model = self.language_model_service.get_language_model_by_id(
            agent.language_model_id, schema
        )
        integration = self.integration_service.get_integration_by_id(
            language_model.integration_id, schema
        )
        return language_model, integration

    def get_integration_credentials(
        self, integration: Integration, validate_endpoint: bool = True
    ) -> (str, str):
        secrets = self.vault_client.secrets.kv.read_secret_version(
            path=f"integration_{integration.id}", raise_on_deleted_version=False
        )
        api_endpoint = secrets["data"]["data"]["api_endpoint"]
        api_key = secrets["data"]["data"]["api_key"]
        if validate_endpoint:
            validate_integration_endpoint(
                api_endpoint, self.allow_private_integration_endpoints
            )
        return api_endpoint, api_key

    def get_embeddings_model(self, agent_id, schema: str) -> Embeddings:
        agent = self.agent_service.get_agent_by_id(agent_id, schema)
        language_model, integration = self.get_language_model_integration(agent, schema)
        override = os.getenv("EMBEDDINGS_ENDPOINT")
        if override:
            _, api_key = self.get_integration_credentials(
                integration, validate_endpoint=False
            )
            api_endpoint = override
        else:
            api_endpoint, api_key = self.get_integration_credentials(integration)

        lm_settings = self.language_model_setting_service.get_language_model_settings(
            language_model.id, schema
        )

        lm_settings_dict = {
            setting.setting_key: setting.setting_value for setting in lm_settings
        }

        return OpenAIEmbeddings(
            model=lm_settings_dict["embeddings"],
            openai_api_base=api_endpoint,
            openai_api_key=api_key,
            check_embedding_ctx_length=False,
            chunk_size=100,
        )

    def get_chat_model(
        self, agent_id, schema: str, language_model_tag: str = None
    ) -> BaseChatModel:
        agent = self.agent_service.get_agent_by_id(agent_id, schema)
        language_model, integration = self.get_language_model_integration(agent, schema)
        api_endpoint, api_key = self.get_integration_credentials(integration)

        if language_model_tag is None:
            language_model_tag = language_model.language_model_tag

        lm_settings = self.language_model_setting_service.get_language_model_settings(
            language_model.id, schema
        )

        lm_settings_dict = {
            setting.setting_key: setting.setting_value for setting in lm_settings
        }

        # generation guardrails, set as language model settings on creation;
        # absent settings (pre-existing models) keep provider defaults
        guardrail_kwargs = {}
        if "max_tokens" in lm_settings_dict:
            guardrail_kwargs["max_tokens"] = int(lm_settings_dict["max_tokens"])
        if "timeout" in lm_settings_dict:
            guardrail_kwargs["timeout"] = float(lm_settings_dict["timeout"])

        if integration.integration_type == "openai_api_v1":
            structured_output_method = _structured_output_method(lm_settings_dict)
            chat_model = StructuredOutputChatOpenAI(
                model_name=language_model_tag,
                openai_api_base=api_endpoint,
                openai_api_key=api_key,
                structured_output_method=structured_output_method,
                **guardrail_kwargs,
            )
            if structured_output_method is None:

                def save_structured_output_fallback(method: str):
                    if "structured_output_method" in lm_settings_dict:
                        self.language_model_setting_service.update_by_key(
                            language_model_id=language_model.id,
                            setting_key="structured_output_method",
                            setting_value=method,
                            schema=schema,
                        )
                    else:
                        self.language_model_setting_service.create_language_model_setting(
                            language_model_id=language_model.id,
                            setting_key="structured_output_method",
                            setting_value=method,
                            schema=schema,
                        )

                chat_model.on_structured_output_fallback = (
                    save_structured_output_fallback
                )
            return chat_model
        elif integration.integration_type == "xai_api_v1":
            return ChatXAI(
                model=language_model_tag,
                xai_api_base=api_endpoint,
                xai_api_key=api_key,
                **guardrail_kwargs,
            )
        elif integration.integration_type == "anthropic_api_v1":
            return ChatAnthropic(
                model=language_model_tag,
                anthropic_api_url=api_endpoint,
                anthropic_api_key=api_key,
                **guardrail_kwargs,
            )
        else:
            raise ConfigurationError(
                f"unsupported integration type: {integration.integration_type}"
            )

    def get_openai_client(self, agent_id: str, schema: str) -> OpenAI:
        agent = self.agent_service.get_agent_by_id(agent_id, schema)
        language_model, integration = self.get_language_model_integration(agent, schema)
        api_endpoint, api_key = self.get_integration_credentials(integration)

        # same tenant "timeout" guardrail as get_chat_model; absent keeps SDK default
        lm_settings = self.language_model_setting_service.get_language_model_settings(
            language_model.id, schema
        )
        lm_settings_dict = {
            setting.setting_key: setting.setting_value for setting in lm_settings
        }
        client_kwargs = (
            {"timeout": float(lm_settings_dict["timeout"])}
            if "timeout" in lm_settings_dict
            else {}
        )

        return OpenAI(
            api_key=api_key,
            base_url=api_endpoint,
            **client_kwargs,
        )

    def read_file_content(self, file_path: str) -> str:
        if not os.path.exists(file_path):
            raise ResourceNotFoundError(file_path)

        with open(file_path, "r") as file:
            return file.read().strip()

    def parse_prompt_template(
        self, settings_dict: dict, prompt_key: str, template_vars: dict
    ) -> str:
        env = Environment(
            loader=DictLoader(settings_dict),
            autoescape=select_autoescape(),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        template = env.get_template(prompt_key)
        return template.render(template_vars)

    def create_decision_settings(self, agent_id: str, schema: str):
        self.agent_setting_service.create_agent_setting(
            agent_id=agent_id,
            setting_key="decision_engine",
            setting_value=self.default_decision_engine,
            schema=schema,
        )
        self.agent_setting_service.create_agent_setting(
            agent_id=agent_id,
            setting_key="jev_integration_id",
            setting_value="",
            schema=schema,
        )

    def get_decision_params(self, settings_dict: dict) -> dict:
        # agents created before these settings existed get the defaults
        return {
            "decision_engine": settings_dict.get(
                "decision_engine", self.default_decision_engine
            ),
            "jev_integration_id": settings_dict.get("jev_integration_id", ""),
        }

    def is_yes(self, state: dict, instructions: str, context: dict) -> bool:
        def jev_fn() -> bool:
            answer = self._ask_jev(state, context, Noul(instructions=instructions))
            return answer.noul >= JEV_DECISION_THRESHOLD

        def llm_fn() -> bool:
            result = self._ask_llm(state, instructions, context, BinaryDecision)
            return result is not None and result.get("binary_score") == "yes"

        return self._decide(state, jev_fn, llm_fn)

    def choose(
        self,
        state: dict,
        instructions: str,
        options: dict[str, str],
        context: dict,
        fallback: str,
    ) -> str:
        def jev_fn() -> str:
            question = Choice(instructions=instructions, criteria=options)
            return self._ask_jev(state, context, question).choice

        def llm_fn() -> str | None:
            output_schema = {
                "title": "Choice",
                "description": "Select exactly one option.",
                "type": "object",
                "properties": {
                    "choice": {
                        "type": "string",
                        "enum": list(options),
                        "description": "; ".join(
                            f"{label}: {desc}" for label, desc in options.items()
                        ),
                    }
                },
                "required": ["choice"],
            }
            result = self._ask_llm(state, instructions, context, output_schema)
            return None if result is None else result.get("choice")

        choice = self._decide(state, jev_fn, llm_fn)
        if choice not in options:
            self.logger.warning(
                f"Agent[{state['agent_id']}] -> Invalid choice {choice!r}, using {fallback!r}"
            )
            return fallback
        return choice

    def _decide(
        self,
        state: dict,
        jev_fn: Callable[[], DecisionT],
        llm_fn: Callable[[], DecisionT],
    ) -> DecisionT:
        if state.get("decision_engine") == "jev" and state.get("jev_integration_id"):
            try:
                return jev_fn()
            except Exception as e:
                self.logger.warning(
                    f"Agent[{state['agent_id']}] -> JEV decision failed, falling back to LLM -> {e}"
                )
        return llm_fn()

    def _ask_jev(self, state: dict, context: dict, question):
        integration = self.integration_service.get_integration_by_id(
            state["jev_integration_id"], state["schema"]
        )
        api_endpoint, api_key = self.get_integration_credentials(integration)
        with TypeSafeClient(api_key=api_key, base_url=api_endpoint) as client:
            return client.system_one(
                state=context, questions={"decision": question}
            ).answers["decision"]

    def _ask_llm(self, state: dict, instructions: str, context: dict, output_schema):
        # instructions go in as a variable so literal braces are never parsed
        prompt = ChatPromptTemplate.from_messages(
            [("system", "{instructions}"), ("human", "{context}")]
        )
        chat_model = self.get_chat_model(state["agent_id"], state["schema"])
        return (prompt | chat_model.with_structured_output(output_schema)).invoke(
            {
                "instructions": instructions,
                "context": "\n".join(
                    f"<{key}>{value}</{key}>" for key, value in context.items()
                ),
            }
        )


class WorkflowAgentBase(AgentBase, ABC):
    QUERY_FORMAT = "<query>{query}</query>"
    WORKER_TURN_PROMPT = "Continue with your task based on the conversation above."

    def __init__(self, agent_utils: AgentUtils):
        super().__init__(agent_utils)
        self.graph_persistence_factory = agent_utils.graph_persistence_factory

    def get_worker_prompt(self, system_prompt: str) -> Callable[[dict], list]:
        # workers run on the shared history, which usually ends with the previous
        # node's assistant message; some chat templates (e.g. gpt-oss on ollama)
        # generate nothing after a trailing assistant turn, so hand the turn back
        # to the worker without persisting the extra message in the graph state
        def prompt(state: dict) -> list:
            messages = [SystemMessage(content=system_prompt), *state["messages"]]
            if isinstance(messages[-1], AIMessage):
                messages.append(HumanMessage(content=self.WORKER_TURN_PROMPT))
            return messages

        return prompt

    @abstractmethod
    def get_workflow_builder(self, agent_id: str):
        pass

    def get_config(self, agent_id: str) -> dict:
        return {
            "configurable": {
                "thread_id": agent_id,
            },
            "recursion_limit": 30,
        }

    def create_thought_chain(
        self,
        human_input: str,
        ai_response: str,
        connection: str = None,
        llm: BaseChatModel = None,
        token_limit: int = 1024,
    ):
        # Build the chain of thought
        if llm is not None:
            prompt = (
                f"Summarize the text delimited by <ai_resp></ai_resp> using at most {token_limit} tokens.\n"
                f"<ai_resp>{ai_response}</ai_resp>"
            )
            processed_response = llm.invoke(prompt).content
        else:
            processed_response = ai_response

        thought_chain = (
            f"First: The human asked or stated - {human_input}\n"
            f"Then: The AI responded with - {processed_response}\n"
        )

        if connection is not None:
            thought_chain += f"Connection: {connection}"

        return thought_chain

    @trace_agent_message
    def process_message(self, message_request: MessageRequest, schema: str) -> Message:
        agent_id = message_request.agent_id
        checkpointer = self.graph_persistence_factory.build_checkpoint_saver()
        workflow = self.get_workflow_builder(agent_id).compile(
            checkpointer=checkpointer
        )

        config = self.get_config(agent_id)
        self.logger.info(f"Agent[{agent_id}] -> Config -> {config}")

        inputs = self.get_input_params(message_request, schema)
        self.logger.info(f"Agent[{agent_id}] -> Input -> {inputs}")

        self.task_notification_service.publish_update(
            task_progress=TaskProgress(
                agent_id=agent_id,
                status="in_progress",
                message_content="...",
            )
        )

        workflow_result = self.invoke_workflow(workflow, inputs, config, agent_id)
        self.logger.info(f"Agent[{agent_id}] -> Result -> {workflow_result}")
        response_content, response_data = self.format_response(workflow_result)

        self.task_notification_service.publish_update(
            task_progress=TaskProgress(
                agent_id=agent_id,
                status="completed",
                message_content=response_content,
                response_data=response_data,
            )
        )

        # Langfuse trace output formatting
        set_current_trace_io(
            input_value=message_request.message_content,
            output_value=response_content,
            metadata={
                "agent_id": agent_id,
                "agent_class": self.__class__.__name__,
                "schema": schema,
            },
        )

        return Message(
            message_role="assistant",
            message_content=response_content,
            response_data=response_data,
            agent_id=agent_id,
        )

    def get_image_analysis_chain(
        self, llm, execution_system_prompt, image_content_type
    ):
        generate_prompt = ChatPromptTemplate.from_messages(
            [
                ("system", execution_system_prompt),
                (
                    "human",
                    [
                        {
                            "type": "text",
                            "text": WorkflowAgentBase.QUERY_FORMAT,
                        },
                        {
                            "type": "image_url",
                            "image_url": f"data:{image_content_type};base64,"
                            + "{image_base64}",
                        },
                    ],
                ),
            ]
        )
        return generate_prompt | llm

    _REDIRECT_OPS = {"<", ">", ">>", "<<", "2>", "2>>", "&>", "&>>"}

    @staticmethod
    def _classify_shell_token(token, redirect_ops):
        if token == "|":
            return "pipe"
        if token in (";", "&&", "||"):
            return "separator"
        if token in redirect_ops:
            return "redirection"
        if "=" in token and not token.startswith("-"):
            parts = token.split("=", 1)
            if parts[0].isidentifier():
                return "variable"
        if token.startswith(("$(", "`")):
            return "subshell"
        return "command"

    @staticmethod
    def _apply_shell_token(kind, token, state):
        if kind in ("pipe", "separator") and state["current_cmd"]:
            state["commands"].append(" ".join(state["current_cmd"]))
            state["current_cmd"] = []

        if kind == "pipe":
            state["pipes"] += 1
        elif kind == "redirection":
            state["redirections"].append(token)
        elif kind == "variable":
            state["variables"].append(token.split("=", 1)[0])
        elif kind == "subshell":
            state["subshells"] += 1
            state["current_cmd"].append(token)
        elif kind == "command":
            state["current_cmd"].append(token)

    @staticmethod
    def _analyze_shell(script):
        try:
            tokens = shlex.split(script)
        except ValueError as e:
            return None, str(e)

        classify = WorkflowAgentBase._classify_shell_token
        ops = WorkflowAgentBase._REDIRECT_OPS
        apply_token = WorkflowAgentBase._apply_shell_token

        state = {
            "commands": [],
            "current_cmd": [],
            "pipes": 0,
            "redirections": [],
            "variables": [],
            "subshells": 0,
        }

        for token in tokens:
            apply_token(classify(token, ops), token, state)

        if state["current_cmd"]:
            state["commands"].append(" ".join(state["current_cmd"]))

        return {
            "commands": state["commands"],
            "pipes": state["pipes"],
            "redirections": state["redirections"],
            "variables": state["variables"],
            "subshells": state["subshells"],
        }, None

    def get_bash_tool(self) -> BaseTool:
        @tool("bash_tool")
        def bash_tool_call(
            cmd: Annotated[str, "The bash script to analyze."],
        ):
            """Use this to analyze bash script structure and validate syntax.
            This tool parses the script and returns its structure (commands, pipes,
            redirections, variables) without executing it. Use it to verify script
            correctness and understand its components."""

            if not isinstance(cmd, str):
                error_msg = f"Invalid input: cmd must be a string, got {type(cmd)}"
                self.logger.error(error_msg)
                return f"Error analyzing script: {error_msg}"

            self.logger.info("Analyzing Bash script")
            result, error = self._analyze_shell(cmd)

            if error:
                self.logger.error(f"Shell parse error: {error}")
                return f"Parse error in script:\n```bash\n{cmd}\n```\nError: {error}"

            summary = [
                "Syntax: valid",
                f"Lines: {len(cmd.splitlines())}",
            ]
            if result["commands"]:
                summary.append(f"Commands: {'; '.join(result['commands'])}")
            if result["pipes"]:
                summary.append(f"Pipes: {result['pipes']}")
            if result["redirections"]:
                summary.append(f"Redirections: {', '.join(result['redirections'])}")
            if result["variables"]:
                summary.append(f"Variables: {', '.join(result['variables'])}")
            if result["subshells"]:
                summary.append(f"Subshells: {result['subshells']}")

            analysis = "\n".join(summary)
            self.logger.info("Script analysis successful")
            return f"Analysis of:\n```bash\n{cmd}\n```\n{analysis}"

        return bash_tool_call

    def get_last_interaction_messages(self, messages):
        subarray = []
        found_human_message = False

        for message in reversed(messages):
            subarray.insert(0, message)
            if isinstance(message, HumanMessage):
                found_human_message = True
                break

        return subarray if found_human_message else []


class ContactSupportAgentBase(WorkflowAgentBase, ABC):
    def __init__(self, agent_utils: AgentUtils):
        super().__init__(agent_utils)

    @abstractmethod
    def get_person_search_tool(self) -> BaseTool:
        pass

    @abstractmethod
    def get_person_details_tool(self) -> BaseTool:
        pass

    def get_ical_attachment_tool(self) -> BaseTool:
        @tool("ical_attachment")
        def ical_attachment_tool_call(
            event_name: Annotated[str, "The name of the event."],
            event_description: Annotated[str, "The description of the event."],
            event_start_datetime: Annotated[datetime, "The start date of the event."],
            event_duration_minutes: Annotated[
                int, "The duration of the event in minutes."
            ],
            event_attendees: Annotated[
                list[str], "The attendees of the event in the format 'name <email>'"
            ],
        ):
            """
            Creates an iCalendar attachment and returns a link to download it.
            Use this tool to create appointments or other types of events per user request.
            This tool generates an attachment with corresponding URL, you must forward it to the user so
            they can download it.
            """
            event_attachment_id = str(uuid.uuid4())

            if event_start_datetime.tzinfo is None:
                event_start_datetime = event_start_datetime.replace(tzinfo=timezone.utc)

            event_end_datetime = event_start_datetime + timedelta(
                minutes=event_duration_minutes
            )

            # Create calendar
            cal = icalendar.Calendar()
            cal.add("prodid", "-//Agent-Lab//ical_attachment_tool")
            cal.add("version", "2.0")

            if event_attendees:
                cal.add("method", "REQUEST")
            else:
                cal.add("method", "PUBLISH")

            # Create event
            event = icalendar.Event()
            event.add("summary", event_name)
            event.add("description", event_description)
            event.add("dtstart", event_start_datetime)
            event.add("dtend", event_end_datetime)
            event.add("uid", event_attachment_id)
            event.add("dtstamp", datetime.now(timezone.utc))

            for attendee in event_attendees:
                event.add("attendee", attendee)

            cal.add_component(event)
            ical_result = cal.to_ical()
            parsed_ical_result = ical_result.decode("utf-8")
            self.attachment_service.create_attachment_with_content(
                raw_content=ical_result,
                parsed_content=parsed_ical_result,
                file_name=f"{event_attachment_id}.ics",
                attachment_id=event_attachment_id,
                schema="public",
            )

            return f"{self.base_url}/attachments/download/{event_attachment_id}"

        return ical_attachment_tool_call


class WebAgentBase(WorkflowAgentBase, ABC):
    def __init__(self, agent_utils: AgentUtils):
        self.cdp_url = agent_utils.config["cdp_url"]
        super().__init__(agent_utils)

    def get_browser_chat_model(
        self, agent_id, schema: str, language_model_tag: str = None
    ) -> browser_use_llm.base.BaseChatModel:
        agent = self.agent_service.get_agent_by_id(agent_id, schema)
        language_model, integration = self.get_language_model_integration(agent, schema)
        api_endpoint, api_key = self.get_integration_credentials(integration)

        if language_model_tag is None:
            language_model_tag = language_model.language_model_tag

        if integration.integration_type == "openai_api_v1":
            lm_settings_dict = {
                setting.setting_key: setting.setting_value
                for setting in self.language_model_setting_service.get_language_model_settings(
                    language_model.id, schema
                )
            }
            # browser_use always sends response_format; a structured output
            # method override marks engines without it, so the schema goes in
            # the system prompt instead
            schema_in_prompt = _structured_output_method(lm_settings_dict) is not None
            return BrowserChatOpenAI(
                model=language_model_tag,
                base_url=api_endpoint,
                api_key=api_key,
                temperature=1,
                reasoning_effort="medium",
                frequency_penalty=None,
                dont_force_structured_output=schema_in_prompt,
                add_schema_to_system_prompt=schema_in_prompt,
            )
        elif integration.integration_type == "anthropic_api_v1":
            return BrowserChatAnthropic(
                model=language_model_tag,
                base_url=api_endpoint,
                api_key=api_key,
            )
        else:
            raise ConfigurationError(
                f"unsupported integration type: {integration.integration_type}"
            )

    def get_web_browser_tool(self, agent_id: str, schema: str) -> BaseTool:
        chat_model = self.get_browser_chat_model(agent_id, schema)

        @tool("browser_tool")
        def browser_tool_call(  # pragma: no cover - drives a live browser session
            instruction: Annotated[str, "The instruction to use browser."],
        ):
            """
            "Use this tool to interact with web browsers. Input should be a natural language description of
            what you want to do with the browser, such as 'Go to google.com and search for browser-use', or 'Navigate
            to Reddit and find the top post about AI'."
            The result reports "success" and any "errors"; if success is false, tell the user the browser task failed and why instead of answering from memory.
            """

            self.task_notification_service.publish_update(
                task_progress=TaskProgress(
                    agent_id=agent_id,
                    status="in_progress",
                    message_content="Starting headless browser tool...",
                )
            )

            browser = Browser(cdp_url=self.cdp_url)

            browser_agent = BrowserAgent(
                task=instruction, llm=chat_model, browser=browser
            )

            loop = asyncio.new_event_loop()
            try:
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(browser_agent.run())
                json_result = format_browser_result(result)

            finally:
                loop.close()

            if json.loads(json_result)["success"]:
                self.logger.info(
                    f"Browser tool completed successfully, result: {json_result}"
                )
            else:
                self.logger.warning(f"Browser tool failed, result: {json_result}")

            return json_result

        return browser_tool_call

    def get_web_crawl_tool(self) -> BaseTool:
        @tool("web_crawl")
        def web_crawl_tool_call(
            urls: Annotated[List[str], "The URLs to read content from."],
        ):
            """
            Extracts content from web pages based on provided URLs and returns
            it as markdown. Input should be a list of one or more URLs.
            """
            markitdown = MarkItDown()
            results = []
            for url in urls:
                parsed = urlparse(url)
                if parsed.scheme not in ("http", "https") or not parsed.netloc:
                    results.append(
                        {
                            "url": url,
                            "error": "unsupported source: expected an http(s) URL",
                        }
                    )
                    continue
                try:
                    results.append(
                        {"url": url, "content": markitdown.convert(url).text_content}
                    )
                except Exception as e:
                    results.append({"url": url, "error": str(e)})
            return json.dumps({"results": results}, ensure_ascii=False)

        return web_crawl_tool_call

    def get_web_search_tool(self, max_results=5) -> BaseTool:
        return DuckDuckGoSearchResults(
            name="web_search",
            description=(
                "A web search engine. Useful for when you need to answer "
                "questions about current events. Input should be a search query."
            ),
            num_results=max_results,
            output_format="list",
        )


class SupervisedWorkflowAgentBase(WebAgentBase, ABC):
    # coordinator and supervisor decide with jev by default; agents without a
    # typesafe_api_v1 integration fall back to the llm transparently
    default_decision_engine = "jev"
    # node that receives requests accepted by the coordinator
    coordinator_accept_node = "planner"

    COORDINATOR_QUESTION = (
        "Should this request be accepted and handed off to the team? "
        "Answer yes to accept, no to deny."
    )
    COMPLETION_QUESTION = (
        "Judge the latest work critically: is the work complete according "
        "to the completion criteria?"
    )
    ROUTING_QUESTION = "Which team member should work next?"
    # remaining graph steps at which the supervisor ends instead of deciding
    SUPERVISOR_STEP_RESERVE = 2

    def __init__(self, agent_utils: AgentUtils):
        super().__init__(agent_utils)

    def get_supervised_agents_configuration(self) -> dict:
        # {worker_name: {"desc_for_llm": str, ...}}; required by get_supervisor
        raise NotImplementedError(
            "override get_supervised_agents_configuration to use the base supervisor"
        )

    def get_coordinator_tools(self) -> list:
        return []

    def get_coordinator_context(self, state: dict) -> dict:
        return {"query": state["query"]}

    def get_coordinator(self, state: dict) -> Command:
        agent_id = state["agent_id"]
        query = state["query"]
        self.logger.info(f"Agent[{agent_id}] -> Coordinator -> Query -> {query}")
        self.task_notification_service.publish_update(
            task_progress=TaskProgress(
                agent_id=agent_id,
                status="in_progress",
                message_content=f"Analyzing query: {query}",
            )
        )
        accepted = self.is_yes(
            state,
            f"{state['coordinator_system_prompt']}\n\n{self.COORDINATOR_QUESTION}",
            self.get_coordinator_context(state),
        )
        self.logger.info(f"Agent[{agent_id}] -> Coordinator -> Accepted -> {accepted}")
        if accepted:
            return Command(goto=self.coordinator_accept_node)
        return Command(
            goto=END,
            update={"messages": [self.get_coordinator_denial_reply(state)]},
        )

    def get_coordinator_denial_reply(self, state: dict) -> AIMessage:
        prompt = ChatPromptTemplate.from_messages(
            [("system", "{instructions}"), ("human", WorkflowAgentBase.QUERY_FORMAT)]
        )
        chat_model = self.get_chat_model(state["agent_id"], state["schema"])
        response = (prompt | chat_model).invoke(
            {
                "instructions": (
                    f"{state['coordinator_system_prompt']}\n\n"
                    "This request was denied. Write the reply to the user."
                ),
                "query": state["query"],
            }
        )
        return AIMessage(content=response.content, name="coordinator")

    def get_planner_tools(self) -> list:
        return [self.get_web_search_tool(), self.get_web_crawl_tool()]

    @abstractmethod
    def get_planner(self, state: MessagesState) -> Command[Literal["supervisor"]]:
        pass

    def get_planner_chain(
        self, llm, planner_system_prompt: str, search_results: str = None
    ):
        if search_results is not None:
            planner_input = (
                WorkflowAgentBase.QUERY_FORMAT
                + "\n\n<search_results>{search_results}</search_results>"
            )
        else:
            planner_input = WorkflowAgentBase.QUERY_FORMAT

        planner_prompt = ChatPromptTemplate.from_messages(
            [
                ("system", planner_system_prompt),
                ("human", planner_input),
            ]
        )
        return planner_prompt | llm

    def get_supervisor(self, state: dict) -> Command:
        agent_id = state["agent_id"]
        remaining_steps = state.get("remaining_steps")
        if (
            remaining_steps is not None
            and remaining_steps <= self.SUPERVISOR_STEP_RESERVE
        ):
            self.logger.warning(
                f"Agent[{agent_id}] -> Supervisor -> Step budget exhausted, ending"
            )
            return Command(goto=END, update={"next": END})
        messages = self.get_last_interaction_messages(state["messages"])
        supervisor_system_prompt = state["supervisor_system_prompt"]
        context = {
            "query": state["query"],
            "execution_plan": json.dumps(
                state.get("execution_plan"), ensure_ascii=False
            ),
            # label each message with its author so the completion criteria
            # (e.g. "the reporter has delivered") can be judged
            "latest_work": "\n\n".join(
                f"{getattr(message, 'name', None) or message.type}: {message.content}"
                for message in messages
            ),
        }
        self.logger.info(f"Agent[{agent_id}] -> Supervisor -> Messages -> {messages}")

        # completeness gets its own focused instructions: a classifier judging
        # yes/no against the full routing prompt rejects even finished work
        completion_prompt = state["supervisor_completion_prompt"]
        if self.is_yes(
            state, f"{completion_prompt}\n\n{self.COMPLETION_QUESTION}", context
        ):
            next_node = END
        else:
            team = self.get_supervised_agents_configuration()
            next_node = self.choose(
                state,
                f"{supervisor_system_prompt}\n\n{self.ROUTING_QUESTION}",
                {name: config["desc_for_llm"] for name, config in team.items()},
                context,
                fallback=END,
            )
        self.logger.info(f"Agent[{agent_id}] -> Supervisor -> Next -> {next_node}")
        return Command(goto=next_node, update={"next": next_node})

    @abstractmethod
    def get_reporter(self, state: MessagesState) -> Command[Literal["supervisor"]]:
        pass

    def get_reporter_tools(self) -> list:
        return []
