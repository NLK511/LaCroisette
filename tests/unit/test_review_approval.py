from __future__ import annotations

import pytest

from lacroisette.core.errors import ValidationError
from lacroisette.skills.content_packaging import ContentProvenance, assemble_content_package
from lacroisette.skills.copy_generation import CopyUnits
from lacroisette.skills.platform_adaptation import PlatformAdaptedCopy
from lacroisette.skills.review_approval import apply_review_decision, create_review_task, ensure_publishable


def _package():
    source = CopyUnits(
        hook="h",
        title="t",
        caption="Caption Learn more",
        cta="Learn more",
        hashtags=["#x"],
    )
    adapted = [
        PlatformAdaptedCopy(
            platform="linkedin",
            title="t",
            caption="c",
            cta="Learn more",
            hashtags=["#x"],
            rationale="r",
        )
    ]
    return assemble_content_package(
        source_copy=source,
        adapted_items=adapted,
        metadata={},
        provenance=ContentProvenance(idea_id="idea_1", generation_path="x", artifact_refs=[]),
    )


def test_review_task_creation_and_approval_transition() -> None:
    package = _package()
    task = create_review_task(package, "alice")

    outcome = apply_review_decision(
        package,
        task,
        reviewer="alice",
        decision="approved",
        summary="Looks good",
    )

    assert outcome.package.review_state == "approved"
    ensure_publishable(outcome.package)


def test_rejected_package_is_not_publishable() -> None:
    package = _package()
    task = create_review_task(package, "alice")

    outcome = apply_review_decision(
        package,
        task,
        reviewer="alice",
        decision="rejected",
        summary="Needs edits",
        feedback=["Shorten caption"],
    )

    assert outcome.package.review_state == "rejected"
    with pytest.raises(ValidationError, match="not approved"):
        ensure_publishable(outcome.package)


def test_review_decision_reviewer_must_match_assignment() -> None:
    package = _package()
    task = create_review_task(package, "alice")

    with pytest.raises(ValidationError, match="assigned reviewer"):
        apply_review_decision(
            package,
            task,
            reviewer="bob",
            decision="approved",
            summary="ok",
        )
