# Proposal Lifecycle Model

## Purpose

Define governed proposal lifecycle tracking for Hermes-assisted cognition.

## Governance Status

- status: `PROPOSAL_LIFECYCLE_MODEL`
- authority: `ADVISORY_ONLY`
- activation_authority: `NONE`
- autonomous_execution: `NO`

## State Model

- `DRAFT`: generated or recorded proposal awaiting review
- `REVIEWED`: operator reviewed, not automatically approved
- `STALE`: proposal needs revalidation before use
- `ESCALATED`: proposal needs higher operator attention
- `REJECTED`: proposal should not be advanced
- `ARCHIVED`: retained for history only

## Linked Notes

- [[PROPOSAL_MEMORY_LEDGER]]
- [[PROPOSAL_REVIEW_LIFECYCLE]]
- [[PROPOSAL_STATE_MACHINE]]
- [[PROPOSAL_AGING_MODEL]]
- [[PROPOSAL_ESCALATION_RULES]]

## 2026-05-19 Initial Entry

Proposal lifecycle is advisory. No state grants replay execution, runtime authority, or truth-promotion authority.

