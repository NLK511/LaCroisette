# Architecture

## System goal
A modular AI social media manager built from small composable skills and explicit workflows.

## Layers
1. **Core**
   - config
   - logging
   - errors
   - base schemas
   - skill runtime
   - workflow runtime

2. **Skills**
   - brand
   - text
   - ingestion
   - retrieval
   - ideation
   - copy_generation
   - copy_validation
   - copy_refinement
   - platform_adaptation
   - packaging
   - review
   - scheduling
   - community
   - moderation
   - listening
   - analytics
   - reporting

3. **Providers**
   - llm provider
   - embedding provider
   - vector store
   - publisher
   - scheduler
   - storage backends

4. **Workflows**
   - brief_to_content_package
   - incoming_comment_to_reply_package
   - approved_package_to_publish_job
   - metrics_to_weekly_report

## Design principles
- Primitive skills first
- Strict schemas
- Side effects isolated in adapters
- Human review before publishing or sending
- Structured intermediate artifacts
- Observability over magic

## Canonical artifacts
- BrandProfile
- DocumentRecord
- ChunkRecord
- ContextBundle
- IdeaRecord
- CopyFeedbackReport
- PlatformProfile
- ContentPackage
- ReviewTask
- SchedulerJob
- ReplyPackage
- ModerationDecision
- EscalationTicket
- MentionRecord
- NormalizedPostMetrics
- WeeklyReport

## Flow summary
Brief + brand + context  
-> ideas  
-> copy units  
-> validation  
-> targeted rewrites  
-> platform adaptation  
-> package assembly  
-> review  
-> scheduling  
-> publisher adapter

Inbound message  
-> classification  
-> moderation  
-> context retrieval  
-> reply draft  
-> tone/risk checks  
-> escalation or reply package

Metrics + listening + content output + risks  
-> reporting