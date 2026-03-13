"""Deterministic social listening ingestion primitives."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
import re

from lacroisette.core.logger import get_logger


@dataclass(frozen=True)
class MentionRecord:
    """Normalized social mention artifact."""

    mention_id: str
    platform: str
    author: str
    text: str
    created_at: str
    sentiment: str
    sentiment_score: float
    hashtags: list[str]
    competitor_references: list[str]


@dataclass(frozen=True)
class MentionCluster:
    """Cluster of mentions grouped by deterministic topic key."""

    topic_key: str
    mention_ids: list[str]
    count: int


@dataclass(frozen=True)
class ListeningSummary:
    """Aggregate listening summary for downstream workflows and reporting."""

    total_mentions: int
    sentiment_breakdown: dict[str, int]
    top_topics: list[str]
    top_competitors: list[str]
    trending_hashtags: list[str]


POSITIVE_TERMS = ("great", "love", "awesome", "helpful", "fast", "thanks")
NEGATIVE_TERMS = ("bad", "hate", "awful", "broken", "scam", "slow", "angry")


def ingest_social_mentions(
    raw_mentions: list[dict[str, str]], *, competitors: list[str] | None = None
) -> tuple[list[MentionRecord], list[MentionCluster], ListeningSummary]:
    """Normalize raw mention payloads and return records, clusters, and summary."""

    if not raw_mentions:
        raise ValueError("raw_mentions must not be empty")

    logger = get_logger("lacroisette.skills.social_listening")
    logger.info(f"social_listening_ingest_started count={len(raw_mentions)}")

    competitor_catalog = [name.lower() for name in (competitors or []) if name.strip()]
    records: list[MentionRecord] = []

    for idx, raw in enumerate(raw_mentions):
        records.append(_normalize_mention(raw, idx=idx, competitors=competitor_catalog))

    clusters = _cluster_mentions(records)
    summary = _build_summary(records, clusters)

    logger.info(
        "social_listening_ingest_finished "
        f"mentions={len(records)} clusters={len(clusters)} topics={len(summary.top_topics)}"
    )
    return records, clusters, summary


def _normalize_mention(raw: dict[str, str], *, idx: int, competitors: list[str]) -> MentionRecord:
    platform = _first_non_empty(raw, "platform", "source", "network")
    author = _first_non_empty(raw, "author", "username", "user")
    text = _first_non_empty(raw, "text", "body", "message")
    mention_id = _first_non_empty(raw, "mention_id", "id", "post_id", default=f"mention-{idx + 1}")

    if not platform:
        raise ValueError("mention platform is required")
    if not author:
        raise ValueError("mention author is required")
    if not text:
        raise ValueError("mention text is required")

    created_at = _normalize_timestamp(_first_non_empty(raw, "created_at", "timestamp", "time"))
    hashtags = [f"#{tag.lower()}" for tag in re.findall(r"#([A-Za-z0-9_]+)", text)]
    sentiment_score = _sentiment_score(text)
    sentiment = _sentiment_label(sentiment_score)
    competitor_references = _competitor_references(text, competitors)

    return MentionRecord(
        mention_id=mention_id,
        platform=platform.lower(),
        author=author,
        text=text.strip(),
        created_at=created_at,
        sentiment=sentiment,
        sentiment_score=sentiment_score,
        hashtags=sorted(set(hashtags)),
        competitor_references=competitor_references,
    )


def _first_non_empty(raw: dict[str, str], *keys: str, default: str = "") -> str:
    for key in keys:
        value = raw.get(key, "")
        if isinstance(value, str) and value.strip():
            return value.strip()
    return default


def _normalize_timestamp(value: str) -> str:
    if not value:
        return datetime.now(tz=timezone.utc).isoformat()
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("mention timestamp must be ISO-8601") from exc
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).isoformat()


def _sentiment_score(text: str) -> float:
    lowered = text.lower()
    tokens = re.findall(r"[A-Za-z0-9']+", lowered)
    if not tokens:
        return 0.0

    pos = sum(1 for token in tokens if token in POSITIVE_TERMS)
    neg = sum(1 for token in tokens if token in NEGATIVE_TERMS)
    score = (pos - neg) / max(1, len(tokens)) * 4
    return round(max(-1.0, min(1.0, score)), 3)


def _sentiment_label(score: float) -> str:
    if score >= 0.2:
        return "positive"
    if score <= -0.2:
        return "negative"
    return "neutral"


def _competitor_references(text: str, competitors: list[str]) -> list[str]:
    lowered = text.lower()
    return sorted([name for name in competitors if name in lowered])


def _cluster_mentions(records: list[MentionRecord]) -> list[MentionCluster]:
    groups: dict[str, list[str]] = {}
    for record in records:
        topic_key = _topic_key(record)
        groups.setdefault(topic_key, []).append(record.mention_id)

    return [
        MentionCluster(topic_key=topic, mention_ids=ids, count=len(ids))
        for topic, ids in sorted(groups.items(), key=lambda item: len(item[1]), reverse=True)
    ]


def _topic_key(record: MentionRecord) -> str:
    if record.hashtags:
        return record.hashtags[0]

    tokens = [
        token
        for token in re.findall(r"[A-Za-z0-9']+", record.text.lower())
        if len(token) > 4 and token not in {"about", "there", "their", "would", "could", "should"}
    ]
    return tokens[0] if tokens else "general"


def _build_summary(records: list[MentionRecord], clusters: list[MentionCluster]) -> ListeningSummary:
    sentiment_breakdown = {"positive": 0, "neutral": 0, "negative": 0}
    competitor_counter: Counter[str] = Counter()
    hashtag_counter: Counter[str] = Counter()

    for record in records:
        sentiment_breakdown[record.sentiment] += 1
        competitor_counter.update(record.competitor_references)
        hashtag_counter.update(record.hashtags)

    top_topics = [cluster.topic_key for cluster in clusters[:5]]
    top_competitors = [name for name, _ in competitor_counter.most_common(5)]
    trending_hashtags = [tag for tag, _ in hashtag_counter.most_common(5)]

    return ListeningSummary(
        total_mentions=len(records),
        sentiment_breakdown=sentiment_breakdown,
        top_topics=top_topics,
        top_competitors=top_competitors,
        trending_hashtags=trending_hashtags,
    )
