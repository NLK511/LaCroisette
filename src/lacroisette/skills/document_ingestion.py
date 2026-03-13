"""Deterministic document ingestion primitives."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

from lacroisette.core.errors import ValidationError
from lacroisette.skills.text_primitives import normalize_text


@dataclass(frozen=True)
class DocumentRecord:
    """Normalized source document record."""

    document_id: str
    source_name: str
    source_type: str
    title: str
    text: str
    metadata: dict[str, str]


@dataclass(frozen=True)
class ChunkRecord:
    """Normalized chunk record derived from a document."""

    chunk_id: str
    document_id: str
    chunk_index: int
    text: str


def ingest_document(source_name: str, raw_text: str) -> tuple[DocumentRecord, list[ChunkRecord]]:
    """Ingest markdown/txt/json source into document and chunk records."""

    source_type = _detect_source_type(source_name)
    title, normalized_text, metadata = _parse_source(source_type, raw_text)
    document_id = _stable_hash(f"{source_name}|{title}|{normalized_text}")

    document = DocumentRecord(
        document_id=document_id,
        source_name=source_name,
        source_type=source_type,
        title=title,
        text=normalized_text,
        metadata=metadata,
    )

    chunks = _chunk_document(document)
    return document, chunks


def ingest_file(path: str | Path) -> tuple[DocumentRecord, list[ChunkRecord]]:
    """Ingest a local file by extension."""

    file_path = Path(path)
    raw_text = file_path.read_text(encoding="utf-8")
    return ingest_document(file_path.name, raw_text)


def _detect_source_type(source_name: str) -> str:
    suffix = Path(source_name).suffix.lower()
    if suffix in {".md", ".markdown"}:
        return "markdown"
    if suffix == ".txt":
        return "text"
    if suffix == ".json":
        return "json"
    raise ValidationError(f"unsupported source type for '{source_name}'")


def _parse_source(source_type: str, raw_text: str) -> tuple[str, str, dict[str, str]]:
    if source_type == "json":
        return _parse_json_source(raw_text)

    normalized_text = normalize_text(raw_text)
    if not normalized_text:
        raise ValidationError("document text must not be empty")

    first_line = normalized_text.split("\n", maxsplit=1)[0]
    if source_type == "markdown" and first_line.startswith("#"):
        title = first_line.lstrip("#").strip() or "untitled"
    else:
        title = first_line[:80]

    return title, normalized_text, {}


def _parse_json_source(raw_text: str) -> tuple[str, str, dict[str, str]]:
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValidationError(f"invalid JSON document: {exc.msg}") from exc

    if not isinstance(payload, dict):
        raise ValidationError("JSON document must be an object")

    title = payload.get("title")
    body = payload.get("body")
    metadata = payload.get("metadata", {})

    if not isinstance(title, str) or not title.strip():
        raise ValidationError("JSON document requires non-empty string field 'title'")
    if not isinstance(body, str) or not body.strip():
        raise ValidationError("JSON document requires non-empty string field 'body'")
    if not isinstance(metadata, dict):
        raise ValidationError("JSON document field 'metadata' must be an object")

    normalized_text = normalize_text(body)
    normalized_metadata = {
        str(key): str(value)
        for key, value in metadata.items()
        if str(key).strip() and str(value).strip()
    }
    return title.strip(), normalized_text, normalized_metadata


def _chunk_document(document: DocumentRecord, *, chunk_size_words: int = 60) -> list[ChunkRecord]:
    words = document.text.split()
    if not words:
        return []

    chunks: list[ChunkRecord] = []
    for index in range(0, len(words), chunk_size_words):
        part = words[index : index + chunk_size_words]
        chunk_text = " ".join(part)
        chunk_index = index // chunk_size_words
        chunk_id = _stable_hash(f"{document.document_id}|{chunk_index}|{chunk_text}")
        chunks.append(
            ChunkRecord(
                chunk_id=chunk_id,
                document_id=document.document_id,
                chunk_index=chunk_index,
                text=chunk_text,
            )
        )
    return chunks


def _stable_hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:16]
