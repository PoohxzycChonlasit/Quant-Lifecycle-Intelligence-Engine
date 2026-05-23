# Cognition Layer Policy

phase: 59A
scope: research_governance_only
authority: advisory_only

_Last updated: 2026-05-23_

## Purpose

Defines growth limits, archival triggers, and attention priority for each cognition layer.
Prevents unbounded expansion of any single layer without proportional operator attention.

## Layer Policies

### Frontier Layer (05_ACTIVE_FRONTIERS)

| Policy | Value |
|---|---|
| Max active frontiers | 10 |
| Archival trigger | No new evidence in 30 days |
| Promotion gate | Requires at least 1 QR or synthesis link |
| Priority | HIGH |

### Decision Memory (57_DECISION_MEMORY)

| Policy | Value |
|---|---|
| Max PROPOSED+UNDER_REVIEW | 8 (critical) |
| Archival trigger | Synthetic records archived after each test run |
| Promotion gate | Operator review required for ACCEPTED |
| Priority | HIGH |

### Novel Synthesis (52_NOVEL_SYNTHESIS, 53_EMERGENT_FRONTIERS)

| Policy | Value |
|---|---|
| Max unlinked synthesis notes | 20 |
| Archival trigger | Not linked to any frontier or decision in 60 days |
| Promotion gate | Requires frontier linkage before decision capture |
| Priority | MEDIUM |

### Quant Reasoning (56_QUANT_REASONING_LAYER, 55_QUANT_LEARNING_OS)

| Policy | Value |
|---|---|
| Max QR chains | 50 |
| Archival trigger | QR chain superseded by more accurate model |
| Promotion gate | Evidence from replay or microstructure data |
| Priority | MEDIUM |

### External Research (50_EXTERNAL_RESEARCH)

| Policy | Value |
|---|---|
| Max pending ingestion notes | 100 |
| Archival trigger | Not promoted to any synthesis/frontier in 14 days |
| Promotion gate | Requires keyword match to active frontier |
| Priority | LOW |

### Contradiction Layer (12_CONTRADICTIONS)

| Policy | Value |
|---|---|
| Max open contradictions | 15 (critical) |
| Archival trigger | Resolved by operator |
| Promotion gate | N/A — contradictions block, not promote |
| Priority | HIGH |

### Cognition Memory (23_COGNITION_MEMORY)

| Policy | Value |
|---|---|
| Max active memory entries | 100 |
| Archival trigger | Memory entry not accessed in 90 days |
| Promotion gate | Decision acceptance validates memory |
| Priority | MEDIUM |

## Expansion Rules

1. No layer may grow beyond 2x its capacity threshold without an archival pass.
2. Each new note in a HIGH-priority layer requires an attention budget check.
3. LOW-priority layers are pruned before HIGH-priority layers are expanded.

## Safety

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Truth promoted: No
