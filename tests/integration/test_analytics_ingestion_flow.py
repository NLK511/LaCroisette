from lacroisette.skills.analytics_ingestion import ingest_post_metrics


def test_cross_platform_metrics_to_analytics_summary_flow() -> None:
    payload = [
        {
            "id": "li-1",
            "platform": "linkedin",
            "impressions": 1800,
            "reach": 1400,
            "likes": 85,
            "comments": 22,
            "shares": 25,
            "clicks": 35,
            "saves": 7,
        },
        {
            "id": "x-1",
            "network": "x",
            "views": 2200,
            "likes": 25,
            "replies": 6,
            "reposts": 4,
            "clicks": 10,
        },
        {
            "id": "ig-1",
            "platform": "instagram",
            "impressions": 1600,
            "likes": 10,
            "comments": 1,
            "shares": 0,
            "clicks": 1,
        },
    ]

    records, comparisons, summary = ingest_post_metrics(payload)

    assert len(records) == 3
    assert comparisons
    assert summary.total_posts == 3
    assert summary.platform_breakdown["linkedin"] == 1
    assert summary.platform_breakdown["x"] == 1
    assert summary.platform_breakdown["instagram"] == 1
    assert summary.top_post_id == "li-1"
    assert "ig-1" in summary.underperforming_post_ids
