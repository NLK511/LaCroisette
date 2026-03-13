from __future__ import annotations

from pathlib import Path

import pytest

from lacroisette.core.errors import ValidationError
from lacroisette.skills.document_ingestion import ingest_document, ingest_file


FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "ingestion"


def test_ingest_markdown_fixture_produces_document_and_chunks() -> None:
    doc, chunks = ingest_file(FIXTURE_DIR / "brand_guide.md")

    assert doc.source_type == "markdown"
    assert doc.title == "LaCroisette Brand Guide"
    assert doc.text
    assert len(chunks) >= 1
    assert chunks[0].document_id == doc.document_id


def test_ingest_text_fixture_produces_document_and_chunks() -> None:
    doc, chunks = ingest_file(FIXTURE_DIR / "faq.txt")

    assert doc.source_type == "text"
    assert doc.title.startswith("What is LaCroisette?")
    assert len(chunks) == 1


def test_ingest_json_fixture_normalizes_metadata() -> None:
    doc, chunks = ingest_file(FIXTURE_DIR / "brief.json")

    assert doc.source_type == "json"
    assert doc.title == "Q2 Campaign Brief"
    assert doc.metadata == {"owner": "marketing", "priority": "high"}
    assert len(chunks) == 1


def test_ingest_product_sheet_fixture_supported() -> None:
    doc, chunks = ingest_file(FIXTURE_DIR / "product_sheet.json")

    assert doc.title.startswith("Product Sheet")
    assert doc.metadata["category"] == "product"
    assert len(chunks) == 1


def test_ingest_document_rejects_unsupported_type() -> None:
    with pytest.raises(ValidationError, match="unsupported source type"):
        ingest_document("notes.csv", "a,b,c")


def test_ingest_document_rejects_invalid_json_shape() -> None:
    with pytest.raises(ValidationError, match="requires non-empty string field 'title'"):
        ingest_document("bad.json", '{"title":"", "body":"x"}')
