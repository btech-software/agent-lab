import os
import tempfile
from uuid import uuid4
import subprocess
import anyio

import hvac
from fastapi import File
from langchain_community.document_loaders import TextLoader
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import CharacterTextSplitter

from agent_lab.domain.exceptions.base import (
    AudioOptimizationError,
    FileProcessingError,
    UnsupportedFileTypeError,
)
from agent_lab.domain.models import Attachment
from agent_lab.domain.repositories.attachments import AttachmentRepository
from agent_lab.infrastructure.database.vectors import DocumentRepository
from agent_lab.services.document_parser import DocumentParseError, parse_document
from agent_lab.services.endpoint_guard import validate_integration_endpoint
from agent_lab.services.integrations import IntegrationService
from agent_lab.services.language_model_settings import LanguageModelSettingService
from agent_lab.services.language_models import LanguageModelService

AUDIO_EXTENSIONS = frozenset({".mp3", ".wav", ".ogg", ".webm", ".m4a"})
TEXT_EXTENSIONS = frozenset({".txt", ".md", ".csv", ".json", ".html", ".htm"})
DOCUMENT_EXTENSIONS = frozenset(
    {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".pptx", ".zip"}
    | {".jpg", ".jpeg", ".png"}
)
ALLOWED_EXTENSIONS = DOCUMENT_EXTENSIONS | TEXT_EXTENSIONS | AUDIO_EXTENSIONS
CONTENT_SNIFF_BYTES = 8192
AUDIO_TIMEOUT_SECONDS = 120
MAX_FILE_NAME_LENGTH = 255

_OLE2 = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
_PREFIX_SIGNATURES = {
    ".pdf": b"%PDF-",
    ".zip": b"PK\x03\x04",
    ".docx": b"PK\x03\x04",
    ".xlsx": b"PK\x03\x04",
    ".pptx": b"PK\x03\x04",
    ".doc": _OLE2,
    ".xls": _OLE2,
    ".png": b"\x89PNG\r\n\x1a\n",
    ".jpg": b"\xff\xd8\xff",
    ".jpeg": b"\xff\xd8\xff",
    ".ogg": b"OggS",
    ".webm": b"\x1a\x45\xdf\xa3",
}


def sanitize_file_name(file_name: str | None) -> str:
    name = (file_name or "").replace("\\", "/").rsplit("/", 1)[-1]
    name = "".join(c for c in name if ord(c) >= 32 and ord(c) != 127)
    name = name.strip().lstrip(".")
    if len(name) > MAX_FILE_NAME_LENGTH:
        stem, ext = os.path.splitext(name)
        name = stem[: MAX_FILE_NAME_LENGTH - len(ext)] + ext
    return name or "attachment"


def validate_upload(file_name: str | None, content_type: str | None) -> str:
    name = sanitize_file_name(file_name)
    ext = os.path.splitext(name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise UnsupportedFileTypeError(f"extension '{ext or '(none)'}' is not allowed")
    ctype = content_type or "application/octet-stream"
    if ctype.startswith("audio/") != (ext in AUDIO_EXTENSIONS):
        raise UnsupportedFileTypeError(
            f"content type '{ctype}' does not match extension '{ext}'"
        )
    return name


def content_matches_extension(ext: str, head: bytes) -> bool:
    if ext in _PREFIX_SIGNATURES:
        return head.startswith(_PREFIX_SIGNATURES[ext])
    if ext == ".mp3":
        return head.startswith(b"ID3") or (
            len(head) >= 2 and head[0] == 0xFF and (head[1] & 0xE0) == 0xE0
        )
    if ext == ".wav":
        return head[:4] == b"RIFF" and head[8:12] == b"WAVE"
    if ext == ".m4a":
        return head[4:8] == b"ftyp"
    if ext in TEXT_EXTENSIONS:
        return b"\x00" not in head
    return False


class AttachmentService:
    def __init__(
        self,
        attachment_repository: AttachmentRepository,
        document_repository: DocumentRepository,
        language_model_service: LanguageModelService,
        language_model_setting_service: LanguageModelSettingService,
        integration_service: IntegrationService,
        vault_client: hvac.Client,
        allow_private_endpoints: bool = False,
    ) -> None:
        self.attachment_repository = attachment_repository
        self.document_repository = document_repository
        self.language_model_service = language_model_service
        self.language_model_setting_service = language_model_setting_service
        self.integration_service = integration_service
        self.vault_client = vault_client
        self.allow_private_endpoints = bool(allow_private_endpoints)

    def get_attachments(self, schema: str) -> list[Attachment]:
        return self.attachment_repository.get_all(schema)

    def get_attachment_by_id(self, attachment_id: str, schema: str) -> Attachment:
        return self.attachment_repository.get_by_id(attachment_id, schema)

    async def create_attachment_with_file(self, file: File, schema: str) -> Attachment:
        file_name = validate_upload(file.filename, file.content_type)
        ext = os.path.splitext(file_name)[1].lower()
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_file_path = os.path.join(temp_dir, f"temp-{uuid4()}{ext}")

            raw_content = await file.read()
            if not content_matches_extension(ext, raw_content[:CONTENT_SNIFF_BYTES]):
                raise UnsupportedFileTypeError(
                    f"file content does not match extension '{ext}'"
                )
            async with await anyio.open_file(temp_file_path, "wb") as buffer:
                await buffer.write(raw_content)

            if ext not in AUDIO_EXTENSIONS:
                try:
                    parsed_content = await anyio.to_thread.run_sync(
                        parse_document, temp_file_path
                    )
                except DocumentParseError as e:
                    raise FileProcessingError(file_name=file_name, reason=str(e))
            else:
                raw_content = await anyio.to_thread.run_sync(
                    self.optimize_audio, temp_file_path
                )
                file_name = os.path.splitext(file_name)[0] + ".mp3"
                parsed_content = ""

            return self.create_attachment_with_content(
                file_name=file_name,
                raw_content=raw_content,
                parsed_content=parsed_content,
                schema=schema,
            )

    def create_attachment_with_content(
        self,
        file_name: str,
        raw_content: bytes,
        parsed_content: str,
        schema: str,
        attachment_id: str = None,
    ) -> Attachment:
        return self.attachment_repository.add(
            file_name=file_name,
            raw_content=raw_content,
            parsed_content=parsed_content,
            attachment_id=attachment_id,
            schema=schema,
        )

    def delete_attachment_by_id(self, attachment_id: str, schema: str) -> None:
        attachment = self.attachment_repository.get_by_id(attachment_id, schema)
        if attachment.embeddings_collection:
            # deleting vectors needs no embedding calls, so no model is built
            self.document_repository.delete_by_attachment(
                None, attachment.embeddings_collection, attachment_id, schema=schema
            )
        return self.attachment_repository.delete_by_id(attachment_id, schema)

    async def create_embeddings(
        self,
        attachment_id: str,
        language_model_id: str,
        collection_name: str,
        schema: str,
    ) -> Attachment:
        language_model = self.language_model_service.get_language_model_by_id(
            language_model_id, schema
        )
        lm_settings = self.language_model_setting_service.get_language_model_settings(
            language_model.id, schema
        )
        lm_settings_dict = {
            setting.setting_key: setting.setting_value for setting in lm_settings
        }

        integration = self.integration_service.get_integration_by_id(
            language_model.integration_id, schema
        )
        secrets = self.vault_client.secrets.kv.read_secret_version(
            path=f"integration_{integration.id}", raise_on_deleted_version=False
        )

        api_endpoint = secrets["data"]["data"]["api_endpoint"]
        api_key = secrets["data"]["data"]["api_key"]

        if os.getenv("EMBEDDINGS_ENDPOINT"):
            api_endpoint = os.getenv("EMBEDDINGS_ENDPOINT")
        else:
            validate_integration_endpoint(api_endpoint, self.allow_private_endpoints)

        embeddings_model = OpenAIEmbeddings(
            model=lm_settings_dict["embeddings"],
            openai_api_base=api_endpoint,
            openai_api_key=api_key,
            check_embedding_ctx_length=False,
            chunk_size=100,
        )

        attachment = self.attachment_repository.get_by_id(attachment_id, schema)
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_file_path = os.path.join(temp_dir, f"temp-{uuid4()}")
            async with await anyio.open_file(temp_file_path, "wb") as buffer:
                await buffer.write(attachment.parsed_content.encode())

            loader = TextLoader(temp_file_path)
            documents = loader.load_and_split(
                CharacterTextSplitter(chunk_size=512, chunk_overlap=64)
            )

        # re-embedding replaces this attachment's chunks instead of appending:
        # write the new chunks first so a failed embedding keeps the old ones
        for document in documents:
            document.metadata["attachment_id"] = attachment_id
            document.id = str(uuid4())
        # no extractable text (e.g. audio, parsed_content="") yields no chunks
        if documents:
            self.document_repository.add(
                embeddings_model, collection_name, documents, schema=schema
            )
        new_ids = [document.id for document in documents]
        previous_collections = {attachment.embeddings_collection, collection_name}
        for previous_collection in previous_collections - {None, ""}:
            self.document_repository.delete_by_attachment(
                embeddings_model,
                previous_collection,
                attachment_id,
                schema=schema,
                keep_ids=new_ids,
            )
        return self.attachment_repository.update_attachment(
            attachment_id, collection_name, schema
        )

    def optimize_audio(self, file_path: str) -> bytes:
        # write next to the input (the caller's temp dir), never the CWD
        temp_file_path = os.path.join(os.path.dirname(file_path), f"temp-{uuid4()}.mp3")
        try:
            # Run the ffmpeg command to optimize the audio
            subprocess.run(
                [
                    "ffmpeg",
                    "-i",
                    file_path,
                    "-b:a",
                    "64k",
                    "-ac",
                    "1",
                    "-ar",
                    "22050",
                    temp_file_path,
                ],
                check=True,
                timeout=AUDIO_TIMEOUT_SECONDS,
            )
            # Move the output file back to the original file path
            subprocess.run(["mv", temp_file_path, file_path], check=True)

            # Read the optimized audio file as bytes
            with open(file_path, "rb") as file:
                optimized_audio = file.read()

            return optimized_audio
        # FileNotFoundError: the ffmpeg binary is not installed in this image
        except (
            subprocess.CalledProcessError,
            subprocess.TimeoutExpired,
            FileNotFoundError,
        ) as e:
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
            raise AudioOptimizationError(e)
