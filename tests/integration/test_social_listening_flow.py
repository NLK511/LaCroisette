from lacroisette.skills.social_listening import ingest_social_mentions


def test_mock_provider_mentions_to_listening_summary_flow() -> None:
    mock_provider_payload = [
        {
            "post_id": "p-101",
            "network": "instagram",
            "user": "alex",
            "body": "Great tutorial, thanks team! #ai #tutorial",
            "time": "2026-02-01T09:30:00Z",
        },
        {
            "id": "p-102",
            "platform": "x",
            "author": "jules",
            "text": "AcmeCorp pricing feels bad and slow #pricing",
            "created_at": "2026-02-01T10:30:00Z",
        },
        {
            "id": "p-103",
            "platform": "x",
            "author": "riley",
            "text": "We love the new onboarding flow #tutorial",
            "created_at": "2026-02-01T11:00:00Z",
        },
    ]

    records, clusters, summary = ingest_social_mentions(mock_provider_payload, competitors=["AcmeCorp"])

    assert len(records) == 3
    assert len(clusters) >= 1
    assert summary.total_mentions == 3
    assert summary.sentiment_breakdown["positive"] >= 1
    assert summary.sentiment_breakdown["negative"] >= 1
    assert "acmecorp" in summary.top_competitors
    assert "#tutorial" in summary.trending_hashtags
