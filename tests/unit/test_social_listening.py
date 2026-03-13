import pytest

from lacroisette.skills.social_listening import ingest_social_mentions


def test_ingest_social_mentions_normalizes_records_and_summary() -> None:
    raw_mentions = [
        {
            "id": "m1",
            "source": "X",
            "username": "sam",
            "message": "Love this launch #AI #Launch great work.",
            "timestamp": "2026-01-10T10:00:00Z",
        },
        {
            "id": "m2",
            "platform": "linkedin",
            "author": "pat",
            "text": "Competitor AcmeCorp is slow, your product is awesome #AI",
            "created_at": "2026-01-10T11:00:00+00:00",
        },
    ]

    records, clusters, summary = ingest_social_mentions(raw_mentions, competitors=["AcmeCorp"])

    assert len(records) == 2
    assert records[0].platform == "x"
    assert records[0].hashtags == ["#ai", "#launch"]
    assert records[1].competitor_references == ["acmecorp"]
    assert clusters
    assert summary.total_mentions == 2
    assert "#ai" in summary.trending_hashtags
    assert summary.top_competitors == ["acmecorp"]


def test_ingest_social_mentions_detects_negative_sentiment() -> None:
    records, _, summary = ingest_social_mentions(
        [
            {
                "id": "m3",
                "platform": "x",
                "author": "lee",
                "text": "This release is bad and slow and awful",
                "created_at": "2026-01-10T12:00:00Z",
            }
        ]
    )

    assert records[0].sentiment == "negative"
    assert records[0].sentiment_score < 0
    assert summary.sentiment_breakdown["negative"] == 1


def test_ingest_social_mentions_rejects_invalid_payloads() -> None:
    with pytest.raises(ValueError, match="raw_mentions must not be empty"):
        ingest_social_mentions([])

    with pytest.raises(ValueError, match="mention text is required"):
        ingest_social_mentions([{"id": "m4", "platform": "x", "author": "kim", "text": "   "}])

    with pytest.raises(ValueError, match="ISO-8601"):
        ingest_social_mentions([
            {"id": "m5", "platform": "x", "author": "kim", "text": "hello", "created_at": "yesterday"}
        ])
