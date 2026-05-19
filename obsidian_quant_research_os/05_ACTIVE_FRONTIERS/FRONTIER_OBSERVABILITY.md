# Frontier: Observability

## Purpose

Track observability quality across dashboards, replay artifacts, Hermes summaries, and operator-facing intelligence.

## Evidence / Source

- [[REPLAY_INTELLIGENCE_SUMMARY]]
- [[HERMES_RUNTIME_ARCHITECTURE]]
- [[DASHBOARD_USEFULNESS_REVIEW]]

## Current State

- Status marker: `ACTIVE_FRONTIER`
- Confidence: `MEDIUM`
- Evidence tier: `CANDIDATE`
- Governance status: `RESEARCH_ONLY`
- Hermes dashboards can summarize research state and task queue.
- Replay artifacts still miss EV, identity, liquidity, and excursion fields needed for deeper cognition.

## Unresolved Questions

- Which dashboard fields most reduce operator review time?
- Which artifact fields are required before contradiction-aware cognition can improve?
- How should Telegram signal quality be scored without creating alert fatigue?

## Weak Signals

- Research-state and task-queue summaries are operational.
- Telegram is notification-only and can report governed startup status.
- Observability gaps remain the main limiter for EV and lifecycle cognition.

## Contradiction Links

- [[CONTRADICTION_INDEX]]: some contradictions may be observability artifacts.
- [[FRONTIER_EV_BLINDNESS]]: EV blindness is an observability failure mode.

## Evidence Gaps

- Dashboard usefulness scoring.
- Telegram signal quality review.
- Long-runtime stability observations.

## Next Research Targets

- Maintain [[DASHBOARD_USEFULNESS_REVIEW]] after each major workflow phase.
- Track operator usability in [[TELEGRAM_SIGNAL_QUALITY]].
- Convert recurring gaps into [[RESEARCH_PROPOSAL_TEMPLATE]] proposals.

## Linked Replay Intelligence

- [[REPLAY_INTELLIGENCE_SUMMARY]]
- [[EV_BLINDNESS_ARCHETYPES]]

## Governance-Safe Status Markers

- `OBSERVABILITY_ONLY`
- `NO_RUNTIME_MUTATION`
- `NO_AUTONOMOUS_CONCLUSIONS`

## Timestamp

Added: 2026-05-19 (Phase 26)
