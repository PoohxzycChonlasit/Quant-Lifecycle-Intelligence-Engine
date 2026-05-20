# Proposal State Machine

## Purpose

Specify allowed proposal transitions without autonomous activation.

## Allowed States

- `DRAFT`
- `REVIEWED`
- `STALE`
- `ESCALATED`
- `REJECTED`
- `ARCHIVED`

## Allowed Transitions

- `DRAFT` -> `REVIEWED`
- `DRAFT` -> `STALE`
- `DRAFT` -> `REJECTED`
- `REVIEWED` -> `ESCALATED`
- `REVIEWED` -> `ARCHIVED`
- `STALE` -> `REVIEWED`
- `STALE` -> `ARCHIVED`
- `ESCALATED` -> `REVIEWED`
- `ESCALATED` -> `REJECTED`
- `REJECTED` -> `ARCHIVED`

## Transition Authority

Only the operator can approve a semantic transition. Hermes may suggest a candidate transition as a proposal-history signal.

## Prohibited Transitions

- any state -> runtime execution
- any state -> replay execution
- any state -> FACT
- any state -> strategy change

