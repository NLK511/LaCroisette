import pytest

from lacroisette.skills.analytics_ingestion import ingest_post_metrics


def test_ingest_post_metrics_normalizes_and_computes_engagement_rate() -> None:
    normalized, comparisons, summary = ingest_post_metrics(
        [
            {
                "post_id": "p1",
                "platform": "LinkedIn",
                "impressions": 1000,
                "reach": 800,
                "likes": 40,
                "comments": 10,
                "shares": 8,
                "clicks": 20,
                "saves": 2,
            },
            {
                "post_id": "p2",
                "network": "x",
                "views": 1200,
                "likes": "6",
                "replies": 1,
                "reposts": 1,
                "clicks": 2,
            },
        ]
    )

    assert len(normalized) == 2
    assert normalized[0].engagement_rate == 0.1
    assert normalized[1].platform == "x"
    assert comparisons[0].winner_post_id == "p1"
    assert summary.top_post_id == "p1"
    assert summary.total_posts == 2


def test_ingest_post_metrics_handles_sparse_metrics() -> None:
    normalized, comparisons, summary = ingest_post_metrics(
        [
            {
                "post_id": "p3",
                "platform": "instagram",
                "impressions": 500,
            }
        ]
    )

    assert normalized[0].likes == 0
    assert normalized[0].engagement_rate == 0.0
    assert comparisons == []
    assert summary.winning_patterns


def test_ingest_post_metrics_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError, match="raw_metrics must not be empty"):
        ingest_post_metrics([])

    with pytest.raises(ValueError, match="platform is required"):
        ingest_post_metrics([{"post_id": "p4", "impressions": 10}])

    with pytest.raises(ValueError, match="non-negative integer"):
        ingest_post_metrics([{"post_id": "p5", "platform": "x", "likes": "five"}])
