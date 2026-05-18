# Semantic Linking Skill

## Purpose

Guide deterministic entity registry maintenance, related-note suggestions, and orphan note detection.

## Activation Trigger

Use for entity registry, duplicate entity checks, related note suggestions, link health, or orphan note review.

## Read-First Files

1. `90_MASTER_INDEX/SEMANTIC_ENTITY_REGISTRY.md`
2. `00_DASHBOARD/SEMANTIC_LINK_HEALTH.md`
3. `90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md`

## Inputs

- Starter notes
- Dashboard notes
- Facts, hypotheses, non-edge notes
- Master index

## Workflow

1. Scan only allowed notes.
2. Extract explicit entities and aliases.
3. Link only when evidence exists.
4. Preserve uncertainty for weak or ambiguous entities.
5. Avoid duplicate note creation.

## Evidence Requirements

Every entity must include source notes, confidence, aliases if known, and uncertainty when applicable.

## Output Format

Use canonical entity, aliases, frequency, related notes, confidence, uncertainty, duplicates, and orphan notes.

## Failure Modes

- Full vault scan.
- Hallucinated links.
- Duplicate entities.
- Regular note mutation outside the task scope.

## Do-Not-Touch Boundaries

Do not modify runtime, source project files, replay code, strategy, wallet, risk, execution, logs, or secrets.

## Safety Rules

Deterministic only. No model call. No hallucinated links. No runtime authority.

## Next Action

Update registry or semantic health only when the task scope explicitly allows it.
