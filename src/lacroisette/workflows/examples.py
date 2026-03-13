"""Example workflows built on the deterministic workflow engine."""

from __future__ import annotations

from lacroisette.skills.analytics_ingestion import ingest_post_metrics
from lacroisette.skills.brand_profile import parse_brand_profile_json
from lacroisette.skills.community_reply import InboundMessage, build_reply_package
from lacroisette.skills.content_packaging import ContentProvenance, assemble_content_package
from lacroisette.skills.copy_generation import CopyInput, generate_copy_units
from lacroisette.skills.copy_refinement import RefinementInput, refine_copy
from lacroisette.skills.copy_validation import validate_copy_units
from lacroisette.skills.document_ingestion import ingest_file
from lacroisette.skills.ideation import IdeaInput, generate_ideas
from lacroisette.skills.moderation_escalation import moderate_message
from lacroisette.skills.platform_adaptation import adapt_copy_to_platform
from lacroisette.skills.reporting import build_structured_report
from lacroisette.skills.retrieval import (
    ChunkSearchResult,
    ContextBundle,
    InMemoryVectorStore,
    create_embedding_payload,
    retrieve_context_bundle,
)
from lacroisette.skills.social_listening import ingest_social_mentions
from lacroisette.workflows.engine import WorkflowRunResult, WorkflowStep, run_workflow


def run_reporting_example_workflow(
    *,
    period_label: str,
    report_kind: str,
    content_packages: list,
    raw_mentions: list[dict[str, str]],
    raw_metrics: list[dict[str, int | str]],
    moderation_decisions: list,
    competitors: list[str] | None = None,
) -> WorkflowRunResult:
    """Example explicit step-sequence workflow for reporting artifact generation."""

    def _ingest_listening(state: dict[str, object]) -> object:
        return ingest_social_mentions(
            raw_mentions=state["input"]["raw_mentions"],
            competitors=state["input"].get("competitors", []),
        )

    def _ingest_analytics(state: dict[str, object]) -> object:
        return ingest_post_metrics(raw_metrics=state["input"]["raw_metrics"])

    def _assemble_report(state: dict[str, object]) -> object:
        _, _, listening_summary = state["ingest_listening"]
        _, _, analytics_summary = state["ingest_analytics"]
        return build_structured_report(
            period_label=state["input"]["period_label"],
            report_kind=state["input"]["report_kind"],
            content_packages=state["input"]["content_packages"],
            listening_summary=listening_summary,
            analytics_summary=analytics_summary,
            moderation_decisions=state["input"]["moderation_decisions"],
        )

    return run_workflow(
        workflow_name="reporting_example_workflow",
        workflow_input={
            "period_label": period_label,
            "report_kind": report_kind,
            "content_packages": content_packages,
            "raw_mentions": raw_mentions,
            "raw_metrics": raw_metrics,
            "moderation_decisions": moderation_decisions,
            "competitors": competitors or [],
        },
        steps=[
            WorkflowStep(name="ingest_listening", executor=_ingest_listening, retries=1, checkpoint=True),
            WorkflowStep(name="ingest_analytics", executor=_ingest_analytics, retries=1, checkpoint=True),
            WorkflowStep(name="assemble_report", executor=_assemble_report, retries=0, checkpoint=True),
        ],
    )


def run_content_example_workflow(
    *,
    brand_profile_json: str,
    brief_file_path: str,
    query: str,
    brief_prompt: str,
    platforms: list[str],
    metadata: dict[str, str],
) -> WorkflowRunResult:
    """End-to-end brief-to-content-package example workflow using existing primitives only."""

    def _parse_brand(state: dict[str, object]) -> object:
        return parse_brand_profile_json(state["input"]["brand_profile_json"])

    def _ingest_brief(state: dict[str, object]) -> object:
        return ingest_file(state["input"]["brief_file_path"])

    def _retrieve_context(state: dict[str, object]) -> object:
        document, chunks = state["ingest_brief"]
        store = InMemoryVectorStore()
        store.upsert_chunks(chunks)
        payload = create_embedding_payload(state["input"]["query"], filters={"document_id": document.document_id})
        bundle = retrieve_context_bundle(store, payload)
        return {"bundle": bundle, "document": document}

    def _generate_idea(state: dict[str, object]) -> object:
        ideas = generate_ideas(
            IdeaInput(
                brief=state["input"]["brief_prompt"],
                brand=state["parse_brand"],
                context_bundle=state["retrieve_context"]["bundle"],
            )
        )
        return ideas[0]

    def _generate_copy(state: dict[str, object]) -> object:
        return generate_copy_units(CopyInput(idea=state["generate_idea"], brand=state["parse_brand"]))

    def _validate_before_refine(state: dict[str, object]) -> object:
        return validate_copy_units(state["generate_copy"], state["parse_brand"])

    def _refine_copy(state: dict[str, object]) -> object:
        return refine_copy(RefinementInput(copy=state["generate_copy"], brand=state["parse_brand"]))

    def _validate_after_refine(state: dict[str, object]) -> object:
        return validate_copy_units(state["refine_copy"].copy, state["parse_brand"])

    def _adapt_and_package(state: dict[str, object]) -> object:
        refined_copy = state["refine_copy"].copy
        adapted_items = [adapt_copy_to_platform(refined_copy, platform) for platform in state["input"]["platforms"]]
        idea = state["generate_idea"]
        return assemble_content_package(
            source_copy=refined_copy,
            adapted_items=adapted_items,
            metadata=state["input"]["metadata"],
            provenance=ContentProvenance(
                idea_id=idea.idea_id,
                generation_path="workflow:content_example",
                artifact_refs=[f"idea:{idea.idea_id}", f"doc:{state['retrieve_context']['document'].document_id}"],
            ),
        )

    return run_workflow(
        workflow_name="content_example_workflow",
        workflow_input={
            "brand_profile_json": brand_profile_json,
            "brief_file_path": brief_file_path,
            "query": query,
            "brief_prompt": brief_prompt,
            "platforms": platforms,
            "metadata": metadata,
        },
        steps=[
            WorkflowStep(name="parse_brand", executor=_parse_brand, retries=0, checkpoint=True),
            WorkflowStep(name="ingest_brief", executor=_ingest_brief, retries=0, checkpoint=True),
            WorkflowStep(name="retrieve_context", executor=_retrieve_context, retries=0, checkpoint=True),
            WorkflowStep(name="generate_idea", executor=_generate_idea, retries=0, checkpoint=True),
            WorkflowStep(name="generate_copy", executor=_generate_copy, retries=0, checkpoint=True),
            WorkflowStep(name="validate_before_refine", executor=_validate_before_refine, retries=0, checkpoint=True),
            WorkflowStep(name="refine_copy", executor=_refine_copy, retries=0, checkpoint=True),
            WorkflowStep(name="validate_after_refine", executor=_validate_after_refine, retries=0, checkpoint=True),
            WorkflowStep(name="adapt_and_package", executor=_adapt_and_package, retries=0, checkpoint=True),
        ],
    )


def run_community_example_workflow(
    *,
    brand_profile_json: str,
    message_id: str,
    author: str,
    inbound_text: str,
    context_texts: list[str] | None = None,
) -> WorkflowRunResult:
    """Inbound-message-to-reply-or-escalation workflow with moderation gating."""

    def _parse_brand(state: dict[str, object]) -> object:
        return parse_brand_profile_json(state["input"]["brand_profile_json"])

    def _build_inbound(state: dict[str, object]) -> object:
        return InboundMessage(
            message_id=state["input"]["message_id"],
            text=state["input"]["inbound_text"],
            author=state["input"]["author"],
        )

    def _moderate(state: dict[str, object]) -> object:
        inbound: InboundMessage = state["build_inbound"]
        return moderate_message(message_id=inbound.message_id, text=inbound.text)

    def _build_context_bundle(state: dict[str, object]) -> object:
        texts = state["input"].get("context_texts", [])
        hits = []
        for idx, text in enumerate(texts):
            hits.append(
                {
                    "chunk_id": f"ctx-{idx + 1}",
                    "document_id": "community_context",
                    "score": 0.5,
                    "text": text,
                }
            )
        typed_hits = [ChunkSearchResult(**hit) for hit in hits]
        return ContextBundle(
            query=state["input"]["inbound_text"],
            hits=typed_hits,
            low_confidence=not bool(typed_hits),
            warnings=[] if typed_hits else ["No context provided"],
        )

    def _produce_outcome(state: dict[str, object]) -> object:
        moderation_output = state["moderate"]
        if moderation_output.decision.action in {"escalate", "block"}:
            return {
                "mode": "escalation",
                "moderation_decision": moderation_output.decision,
                "escalation_ticket": moderation_output.escalation_ticket,
                "reply_package": None,
            }

        inbound = state["build_inbound"]
        brand = state["parse_brand"]
        context_bundle = state["build_context_bundle"]
        reply_package = build_reply_package(inbound=inbound, brand=brand, context_bundle=context_bundle)

        if reply_package.escalate:
            return {
                "mode": "escalation",
                "moderation_decision": moderation_output.decision,
                "escalation_ticket": {
                    "ticket_id": f"esc-community-{inbound.message_id}",
                    "message_id": inbound.message_id,
                    "reason": reply_package.escalation_reason or "community_escalation",
                },
                "reply_package": reply_package,
            }

        return {
            "mode": "reply",
            "moderation_decision": moderation_output.decision,
            "escalation_ticket": None,
            "reply_package": reply_package,
        }

    return run_workflow(
        workflow_name="community_example_workflow",
        workflow_input={
            "brand_profile_json": brand_profile_json,
            "message_id": message_id,
            "author": author,
            "inbound_text": inbound_text,
            "context_texts": context_texts or [],
        },
        steps=[
            WorkflowStep(name="parse_brand", executor=_parse_brand, retries=0, checkpoint=True),
            WorkflowStep(name="build_inbound", executor=_build_inbound, retries=0, checkpoint=True),
            WorkflowStep(name="moderate", executor=_moderate, retries=0, checkpoint=True),
            WorkflowStep(name="build_context_bundle", executor=_build_context_bundle, retries=0, checkpoint=True),
            WorkflowStep(name="produce_outcome", executor=_produce_outcome, retries=0, checkpoint=True),
        ],
    )


def run_reporting_end_to_end_workflow(
    *,
    period_label: str,
    report_kind: str,
    content_packages: list,
    raw_mentions: list[dict[str, str]],
    raw_metrics: list[dict[str, int | str]],
    moderation_decisions: list,
    competitors: list[str] | None = None,
) -> WorkflowRunResult:
    """End-to-end reporting workflow with explicit JSON and markdown exports."""

    def _ingest_listening(state: dict[str, object]) -> object:
        return ingest_social_mentions(
            raw_mentions=state["input"]["raw_mentions"],
            competitors=state["input"].get("competitors", []),
        )

    def _ingest_analytics(state: dict[str, object]) -> object:
        return ingest_post_metrics(raw_metrics=state["input"]["raw_metrics"])

    def _summarize_content(state: dict[str, object]) -> object:
        packages = state["input"]["content_packages"]
        total = len(packages)
        approved = sum(1 for package in packages if package.review_state == "approved")
        platforms = sorted({platform for package in packages for platform in package.adapted_copy.keys()})
        return {
            "total_packages": total,
            "approved_packages": approved,
            "platforms": platforms,
        }

    def _assemble_report(state: dict[str, object]) -> object:
        _, _, listening_summary = state["ingest_listening"]
        _, _, analytics_summary = state["ingest_analytics"]
        content_snapshot = state["summarize_content"]

        bundle = build_structured_report(
            period_label=state["input"]["period_label"],
            report_kind=state["input"]["report_kind"],
            content_packages=state["input"]["content_packages"],
            listening_summary=listening_summary,
            analytics_summary=analytics_summary,
            moderation_decisions=state["input"]["moderation_decisions"],
        )

        json_export = {
            "report": bundle.report,
            "content_snapshot": content_snapshot,
        }
        markdown_export = bundle.markdown
        return {
            "bundle": bundle,
            "json_export": json_export,
            "markdown_export": markdown_export,
        }

    return run_workflow(
        workflow_name="reporting_end_to_end_workflow",
        workflow_input={
            "period_label": period_label,
            "report_kind": report_kind,
            "content_packages": content_packages,
            "raw_mentions": raw_mentions,
            "raw_metrics": raw_metrics,
            "moderation_decisions": moderation_decisions,
            "competitors": competitors or [],
        },
        steps=[
            WorkflowStep(name="ingest_listening", executor=_ingest_listening, retries=1, checkpoint=True),
            WorkflowStep(name="ingest_analytics", executor=_ingest_analytics, retries=1, checkpoint=True),
            WorkflowStep(name="summarize_content", executor=_summarize_content, retries=0, checkpoint=True),
            WorkflowStep(name="assemble_report", executor=_assemble_report, retries=0, checkpoint=True),
        ],
    )
