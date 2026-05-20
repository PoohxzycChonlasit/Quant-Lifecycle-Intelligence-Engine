# Proposal Review Lifecycle

## Purpose

Define the governed lifecycle of a cognition proposal.

## Lifecycle States

| State | Meaning | Authority |
|---|---|---|
| `DRAFT` | Hermes or operator drafted proposal | No execution |
| `OPERATOR_REVIEW` | Awaiting human review | No execution |
| `APPROVED_FOR_RESEARCH` | Approved for reading, synthesis, or review | No replay or runtime authority |
| `REJECTED` | Not useful or unsafe | No action |
| `ARCHIVED` | Retired for continuity | No action |

## Review Requirements

- lineage present
- contradiction status listed
- confidence class assigned
- frontier pressure noted
- safe next action is non-executing

## Related Links

- [[PROPOSAL_ENGINE_ARCHITECTURE]]
- [[PROPOSAL_CONFIDENCE_MODEL]]
- [[FACT_CANDIDATE_REVIEW_WORKFLOW]]

## Timestamp

Added: 2026-05-19 (Phase 27)
