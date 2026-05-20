# Proposal Memory Ledger

## Purpose

Track proposal lifecycle history without granting Hermes activation authority.

## Governance Status

- status: `PROPOSAL_MEMORY_LEDGER`
- authority: `ADVISORY_ONLY`
- proposal_activation_authority: `NONE`
- operator_review_required: `YES`

## Linked Proposal System

- [[PROPOSAL_ENGINE_ARCHITECTURE]]
- [[PROPOSAL_GENERATION_WORKFLOW]]
- [[PROPOSAL_REVIEW_LIFECYCLE]]
- [[PROPOSAL_CONFIDENCE_MODEL]]
- [[PROPOSAL_LIFECYCLE_MODEL]]

## Tracked Proposal States

- `DRAFT`
- `REVIEWED`
- `STALE`
- `ESCALATED`
- `REJECTED`
- `ARCHIVED`

## Memory Fields

- proposal_id
- prior_state
- current_state
- review_timestamp
- linked_frontier
- linked_contradiction
- linked_canonical_entity
- operator_decision
- next_safe_action

## 2026-05-19 Initial Entry

Existing assisted cognition proposals remain DRAFT-only. Hermes may report aging and unresolved review state, but cannot activate, execute, or promote any proposal.

