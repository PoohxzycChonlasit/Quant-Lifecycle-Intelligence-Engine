# Proposal Escalation Rules

## Purpose

Define when Hermes may recommend proposal escalation for operator attention.

## Escalation Candidates

- linked contradiction pressure is `P0_BLOCKING`
- linked frontier has unresolved evidence gaps
- proposal remains DRAFT beyond review cadence
- linked canonical entity appears in multiple pressure zones
- replay evidence is contradictory or missing

## Escalation Output

Hermes may produce an advisory escalation summary containing:

- proposal_id
- linked frontier
- linked contradiction
- evidence gap
- reason for attention
- safe next review action

## Prohibitions

- no autonomous execution
- no autonomous replay
- no autonomous approval
- no autonomous truth mutation
- no runtime mutation

