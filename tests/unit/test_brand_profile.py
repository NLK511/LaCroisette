from __future__ import annotations

import pytest

from lacroisette.core.errors import ValidationError
from lacroisette.skills.brand_profile import (
    parse_brand_profile_json,
    parse_brand_profile_markdown,
)


def test_parse_brand_profile_json_normalizes_valid_payload() -> None:
    payload = """
    {
      "brand_name": "LaCroisette",
      "voice_rules": ["Be clear", "Be warm"],
      "forbidden_phrases": ["guaranteed returns"],
      "preferred_cta_patterns": ["Learn more", "Get started"]
    }
    """

    profile = parse_brand_profile_json(payload)

    assert profile.brand_name == "LaCroisette"
    assert profile.voice_rules == ["Be clear", "Be warm"]
    assert profile.forbidden_phrases == ["guaranteed returns"]
    assert profile.preferred_cta_patterns == ["Learn more", "Get started"]


def test_parse_brand_profile_markdown_normalizes_valid_payload() -> None:
    payload = """
## brand_name
LaCroisette

## voice_rules
- Be clear
- Be warm

## forbidden_phrases
- guaranteed returns

## preferred_cta_patterns
- Learn more
- Get started
"""

    profile = parse_brand_profile_markdown(payload)

    assert profile.brand_name == "LaCroisette"
    assert profile.voice_rules == ["Be clear", "Be warm"]
    assert profile.forbidden_phrases == ["guaranteed returns"]
    assert profile.preferred_cta_patterns == ["Learn more", "Get started"]


def test_parse_brand_profile_json_rejects_invalid_shapes() -> None:
    payload = '{"brand_name": "X", "voice_rules": "warm", "forbidden_phrases": [], "preferred_cta_patterns": []}'

    with pytest.raises(ValidationError, match="voice_rules"):
        parse_brand_profile_json(payload)


def test_parse_brand_profile_markdown_rejects_missing_required_sections() -> None:
    payload = """
## brand_name

## voice_rules
- Friendly

## forbidden_phrases
- none
"""

    with pytest.raises(ValidationError, match="brand_name"):
        parse_brand_profile_markdown(payload)
