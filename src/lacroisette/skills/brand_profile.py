"""Brand profile schema and parsing primitives."""

from __future__ import annotations

from dataclasses import dataclass
import json

from lacroisette.core.errors import ValidationError


@dataclass(frozen=True)
class BrandProfile:
    """Normalized brand profile consumed by downstream skills."""

    brand_name: str
    voice_rules: list[str]
    forbidden_phrases: list[str]
    preferred_cta_patterns: list[str]


def parse_brand_profile_json(raw_text: str) -> BrandProfile:
    """Parse JSON source into a validated BrandProfile."""

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise ValidationError(f"invalid JSON brand profile: {exc.msg}") from exc

    return _validate_profile_payload(payload)


def parse_brand_profile_markdown(raw_text: str) -> BrandProfile:
    """Parse markdown sections into a validated BrandProfile."""

    sections = _parse_markdown_sections(raw_text)
    payload = {
        "brand_name": sections.get("brand_name", ""),
        "voice_rules": _split_bullets(sections.get("voice_rules", "")),
        "forbidden_phrases": _split_bullets(sections.get("forbidden_phrases", "")),
        "preferred_cta_patterns": _split_bullets(sections.get("preferred_cta_patterns", "")),
    }
    return _validate_profile_payload(payload)


def _parse_markdown_sections(markdown: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current_key: str | None = None
    current_lines: list[str] = []

    for raw_line in markdown.splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            if current_key is not None:
                sections[current_key] = "\n".join(current_lines).strip()
            current_key = line[3:].strip().lower().replace(" ", "_")
            current_lines = []
            continue

        if current_key is not None:
            current_lines.append(line)

    if current_key is not None:
        sections[current_key] = "\n".join(current_lines).strip()

    return sections


def _split_bullets(section_text: str) -> list[str]:
    items: list[str] = []
    for line in section_text.splitlines():
        cleaned = line.strip()
        if cleaned.startswith("- "):
            cleaned = cleaned[2:].strip()
        if cleaned:
            items.append(cleaned)
    return items


def _validate_profile_payload(payload: object) -> BrandProfile:
    if not isinstance(payload, dict):
        raise ValidationError("brand profile must be a JSON object")

    brand_name = payload.get("brand_name")
    if not isinstance(brand_name, str) or not brand_name.strip():
        raise ValidationError("brand_name must be a non-empty string")

    voice_rules = _validate_string_list(payload.get("voice_rules"), field_name="voice_rules")
    forbidden_phrases = _validate_string_list(
        payload.get("forbidden_phrases"), field_name="forbidden_phrases"
    )
    preferred_cta_patterns = _validate_string_list(
        payload.get("preferred_cta_patterns"), field_name="preferred_cta_patterns"
    )

    return BrandProfile(
        brand_name=brand_name.strip(),
        voice_rules=voice_rules,
        forbidden_phrases=forbidden_phrases,
        preferred_cta_patterns=preferred_cta_patterns,
    )


def _validate_string_list(value: object, *, field_name: str) -> list[str]:
    if not isinstance(value, list):
        raise ValidationError(f"{field_name} must be a list of non-empty strings")

    cleaned: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise ValidationError(f"{field_name} must be a list of non-empty strings")
        cleaned.append(item.strip())

    return cleaned
