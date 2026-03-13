from __future__ import annotations

from lacroisette.skills.text_primitives import (
    cleanup_formatting,
    detect_language,
    extract_basic_entities,
    normalize_text,
    split_sentences,
    text_metrics,
)


def test_cleanup_formatting_collapses_whitespace_and_blank_lines() -> None:
    text = " Hello   world\r\n\r\nThis   is\t a test.  "

    assert cleanup_formatting(text) == "Hello world\nThis is a test."


def test_split_sentences_handles_terminal_punctuation() -> None:
    text = "First sentence. Second sentence! Third question?"

    assert split_sentences(text) == [
        "First sentence.",
        "Second sentence!",
        "Third question?",
    ]


def test_text_metrics_is_stable_on_normalized_input() -> None:
    metrics = text_metrics("  Hello   world.  ")

    assert metrics.char_count == len("Hello world.")
    assert metrics.word_count == 2
    assert metrics.sentence_count == 1
    assert metrics.avg_word_length == 5.0


def test_detect_language_supports_en_es_fr_heuristics() -> None:
    assert detect_language("Hello and welcome to the product update") == "en"
    assert detect_language("¿Cómo estás? y que tal") == "es"
    assert detect_language("bonjour et merci pour le message") == "fr"


def test_extract_basic_entities_returns_mentions_hashtags_and_urls() -> None:
    entities = extract_basic_entities("Hey @alice check #launch https://example.com/page")

    assert [entity.entity_type for entity in entities] == ["mention", "hashtag", "url"]
    assert [entity.value for entity in entities] == [
        "@alice",
        "#launch",
        "https://example.com/page",
    ]


def test_normalize_text_empty_input_is_stable() -> None:
    assert normalize_text("   \n\n") == ""
