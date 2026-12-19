from typing import List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator

MAX_CHOICES = 16
MAX_MESSAGES = 100
MAX_MESSAGE_CHARS = 32_000
MAX_TOTAL_CHARS = 100_000
MAX_MODEL_NAME_LENGTH = 255


class ChatContentPart(BaseModel):
    """One content part of an OpenAI chat message."""

    model_config = ConfigDict(extra="allow")

    type: str
    text: Optional[str] = Field(default=None, max_length=MAX_MESSAGE_CHARS)


class ChatMessage(BaseModel):
    """An OpenAI chat completion message."""

    model_config = ConfigDict(extra="allow")

    role: Literal["system", "developer", "user", "assistant", "tool", "function"]
    content: Optional[Union[str, List[ChatContentPart]]] = None
    name: Optional[str] = None
    tool_call_id: Optional[str] = None
    tool_calls: Optional[List[dict]] = None
    function_call: Optional[dict] = None
    refusal: Optional[str] = None
    audio: Optional[dict] = None

    @model_validator(mode="after")
    def validate_content_length(self):
        text = self.text_content()
        if text is not None and len(text) > MAX_MESSAGE_CHARS:
            raise ValueError(
                f"message content exceeds the maximum of {MAX_MESSAGE_CHARS} characters"
            )
        return self

    def text_content(self) -> Optional[str]:
        if isinstance(self.content, str):
            return self.content
        if isinstance(self.content, list):
            texts = [
                part.text
                for part in self.content
                if part.type in ("text", "input_text") and part.text is not None
            ]
            if texts:
                return "\n".join(texts)
        return None


class OpenAIModel(BaseModel):
    id: str
    object: Literal["model"] = "model"
    created: int
    owned_by: str = "agent-lab"


class OpenAIModelList(BaseModel):
    object: Literal["list"] = "list"
    data: List[OpenAIModel]


class StreamOptions(BaseModel):
    model_config = ConfigDict(extra="allow")

    include_usage: bool = False


class ChatCompletionRequest(BaseModel):
    """OpenAI-compatible POST /v1/chat/completions request body.

    Standard generation parameters (temperature, tools, response_format, ...)
    are accepted via extra="allow"; the agent owns model configuration, so only
    the fields the adapter acts on are modelled explicitly.
    """

    model_config = ConfigDict(extra="allow")

    model: str = Field(
        min_length=1,
        max_length=MAX_MODEL_NAME_LENGTH,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )
    messages: List[ChatMessage] = Field(min_length=1, max_length=MAX_MESSAGES)
    stream: bool = False
    stream_options: Optional[StreamOptions] = None
    n: int = Field(default=1, ge=1, le=MAX_CHOICES)

    @model_validator(mode="after")
    def validate_total_text_length(self):
        total = sum(len(message.text_content() or "") for message in self.messages)
        if total > MAX_TOTAL_CHARS:
            raise ValueError(
                f"total message text exceeds the maximum of {MAX_TOTAL_CHARS} characters"
            )
        return self

    def prompt_content(self) -> str:
        """Extract the text handed to the agent's post-message flow.

        System/developer instructions are prepended to the latest user turn:
        existing conversation history lives server-side in the agent's
        checkpointer, so replayed assistant/tool turns are not re-submitted.
        """
        instructions = []
        last_user_content = None
        for message in self.messages:
            if message.role in ("system", "developer"):
                text = message.text_content()
                if text:
                    instructions.append(text)
            elif message.role == "user":
                last_user_content = message.text_content()

        if last_user_content is None:
            raise ValueError("messages must contain a user message with text content")

        return "\n\n".join([*instructions, last_user_content])
