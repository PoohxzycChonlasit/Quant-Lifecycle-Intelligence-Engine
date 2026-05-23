# Master Governance Index

phase: 59A
scope: research_governance_only
authority: advisory_only

_Last updated: 2026-05-23_

## Purpose

Single entry point for all governance, attention, and anti-entropy systems.
All documents listed here are advisory-only. No document here authorises runtime action.

## Governance Documents

| Document | Purpose | Location |
|---|---|---|
| [[MASTER_GOVERNANCE_INDEX]] | This file — governance entry point | vault root |
| [[RESEARCH_ATTENTION_ENGINE]] | Attention model, tier policy, budget | vault root |
| [[ANTI_ENTROPY_SYSTEMS]] | Entropy prevention rules and triggers | vault root |
| [[RESEARCH_TASK_QUEUE]] | Active research tasks at vault root level | vault root |
| [[CONTRADICTION_REGISTRY]] | Open contradictions requiring operator attention | vault root |
| [[COGNITION_LAYER_POLICY]] | Per-layer growth and archival policy | vault root |

## Operator Systems

| System | Location |
|---|---|
| [[09_OPERATOR/RESEARCH_TASK_QUEUE]] | Operator task queue (full task registry) |
| [[57_DECISION_MEMORY/PROPOSAL_STATUS_MATRIX]] | Decision lifecycle matrix |
| [[57_DECISION_MEMORY/DECISION_GRAPH_INDEX]] | Decision graph with frontier/reasoning links |

## Attention Engine CLI

```
python hermes_worker.py --attention-status   # read-only: last saved status
python hermes_worker.py --attention-summary  # rebuild: scan vault, write outputs
```

## Safety

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Truth promoted: No
