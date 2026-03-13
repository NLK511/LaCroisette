"""Deterministic analytics ingestion primitives."""

from __future__ import annotations

from dataclasses import dataclass

from lacroisette.core.logger import get_logger


@dataclass(frozen=True)
class NormalizedPostMetrics:
    """Normalized metrics for a single post across platforms."""

    post_id: str
    platform: str
    impressions: int
    reach: int
    likes: int
    comments: int
    shares: int
    clicks: int
    saves: int
    engagement_rate: float


@dataclass(frozen=True)
class VariantComparison:
    """Pairwise performance comparison between variants."""

    winner_post_id: str
    loser_post_id: str
    metric: str
    delta: float


@dataclass(frozen=True)
class AnalyticsSummary:
    """Aggregated analytics summary for planning and reporting."""

    total_posts: int
    average_engagement_rate: float
    top_post_id: str | None
    underperforming_post_ids: list[str]
    winning_patterns: list[str]
    platform_breakdown: dict[str, int]


def ingest_post_metrics(raw_metrics: list[dict[str, int | str]]) -> tuple[
    list[NormalizedPostMetrics],
    list[VariantComparison],
    AnalyticsSummary,
]:
    """Normalize metrics, compare variants, and summarize performance."""

    if not raw_metrics:
        raise ValueError("raw_metrics must not be empty")

    logger = get_logger("lacroisette.skills.analytics_ingestion")
    logger.info(f"analytics_ingestion_started count={len(raw_metrics)}")

    normalized = [_normalize_metric_record(record, idx=index) for index, record in enumerate(raw_metrics)]
    comparisons = _compare_variants(normalized)
    summary = _build_summary(normalized)

    logger.info(
        "analytics_ingestion_finished "
        f"posts={len(normalized)} comparisons={len(comparisons)} underperforming={len(summary.underperforming_post_ids)}"
    )
    return normalized, comparisons, summary


def _normalize_metric_record(raw: dict[str, int | str], *, idx: int) -> NormalizedPostMetrics:
    post_id = _get_string(raw, "post_id", "id", default=f"post-{idx + 1}")
    platform = _get_string(raw, "platform", "network")
    if not platform:
        raise ValueError("platform is required")

    impressions = _get_non_negative_int(raw, "impressions", "views", default=0)
    reach = _get_non_negative_int(raw, "reach", default=impressions)
    likes = _get_non_negative_int(raw, "likes", "reactions", default=0)
    comments = _get_non_negative_int(raw, "comments", "replies", default=0)
    shares = _get_non_negative_int(raw, "shares", "reposts", default=0)
    clicks = _get_non_negative_int(raw, "clicks", default=0)
    saves = _get_non_negative_int(raw, "saves", default=0)

    engagement = likes + comments + shares + clicks + saves
    denominator = reach if reach > 0 else impressions
    engagement_rate = round((engagement / denominator) if denominator > 0 else 0.0, 4)

    return NormalizedPostMetrics(
        post_id=post_id,
        platform=platform.lower(),
        impressions=impressions,
        reach=reach,
        likes=likes,
        comments=comments,
        shares=shares,
        clicks=clicks,
        saves=saves,
        engagement_rate=engagement_rate,
    )


def _get_string(raw: dict[str, int | str], *keys: str, default: str = "") -> str:
    for key in keys:
        value = raw.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return default


def _get_non_negative_int(raw: dict[str, int | str], *keys: str, default: int) -> int:
    for key in keys:
        value = raw.get(key)
        if value is None:
            continue
        if isinstance(value, bool):
            continue
        if isinstance(value, str):
            if not value.strip():
                continue
            if not value.strip().isdigit():
                raise ValueError(f"{key} must be a non-negative integer")
            return int(value.strip())
        if isinstance(value, int):
            if value < 0:
                raise ValueError(f"{key} must be a non-negative integer")
            return value
        raise ValueError(f"{key} must be a non-negative integer")
    return default


def _compare_variants(records: list[NormalizedPostMetrics]) -> list[VariantComparison]:
    if len(records) < 2:
        return []

    sorted_by_rate = sorted(records, key=lambda item: item.engagement_rate, reverse=True)
    top = sorted_by_rate[0]
    bottom = sorted_by_rate[-1]
    if top.post_id == bottom.post_id:
        return []

    return [
        VariantComparison(
            winner_post_id=top.post_id,
            loser_post_id=bottom.post_id,
            metric="engagement_rate",
            delta=round(top.engagement_rate - bottom.engagement_rate, 4),
        )
    ]


def _build_summary(records: list[NormalizedPostMetrics]) -> AnalyticsSummary:
    average_rate = round(sum(record.engagement_rate for record in records) / len(records), 4)
    top = max(records, key=lambda item: item.engagement_rate)

    underperforming = sorted(
        [
            record.post_id
            for record in records
            if record.impressions >= 100 and record.engagement_rate < max(0.02, average_rate * 0.5)
        ]
    )

    winning_patterns: list[str] = []
    if any(record.shares >= 20 for record in records):
        winning_patterns.append("high-share content formats")
    if any(record.clicks >= 30 for record in records):
        winning_patterns.append("strong CTA performance")
    if any(record.comments >= 15 for record in records):
        winning_patterns.append("conversation-driving topics")
    if not winning_patterns:
        winning_patterns.append("steady baseline engagement")

    platform_breakdown: dict[str, int] = {}
    for record in records:
        platform_breakdown[record.platform] = platform_breakdown.get(record.platform, 0) + 1

    return AnalyticsSummary(
        total_posts=len(records),
        average_engagement_rate=average_rate,
        top_post_id=top.post_id if records else None,
        underperforming_post_ids=underperforming,
        winning_patterns=winning_patterns,
        platform_breakdown=platform_breakdown,
    )
