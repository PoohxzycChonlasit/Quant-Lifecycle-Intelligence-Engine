# Obsidian Future Structure

## Goal

Propose a safe future topology for new notes and later operator-approved cleanup. This is not a migration plan and does not authorize moving existing files.

## Proposed Future Topology

```text
obsidian_quant_research_os/
  archive/
    compression/
    external_research/
    generated_proposals/
  phase_freeze/
    checkpoint/
    handoff/
  governance/
    contradiction/
    ingestion/
    executable/
    promotion/
  executables/
    review_queue/
    approval_gate/
    blockers/
    unlock/
    farming/
    dashboard/
  session_edge/
    review/
    requirements/
    collection/
    progress/
    dashboard/
  runtime_mapping/
    source_inventory/
    authority/
    gap_analysis/
  review/
    operator_queue/
    contradiction_queue/
    evidence_queue/
  memory/
    contradiction/
    decision/
    cognition/
    decay/
  frontiers/
    active/
    emergent/
    pressure/
    graph/
  dashboards/
    master/
    executable/
    contradiction/
    session_edge/
    external_research/
```

## Mapping From Current Themes

| current theme | future home | notes |
|---|---|---|
| PH62-PH63 contradiction stack | `governance/contradiction/` and `memory/contradiction/` | Split policy/governance from persistent memory. |
| PH63 SESSION_EDGE stack | `session_edge/` | Keep review, collection, progress, and dashboard together. |
| PH65-PH66 executable stack | `executables/` | Reduce phase-folder fragmentation. |
| PH64 runtime mapping and PH67 source design | `runtime_mapping/` | Keep source authority design together. |
| checkpoints/handoffs | `phase_freeze/` | Remove root-level accumulation. |
| external ingestion queues | `archive/external_research/` plus active external area | Separate active intake from archived/generated material. |
| emergent frontiers | `frontiers/` | Centralize frontier pressure, graph, and active/emergent notes. |

## Safe Future Structure Rules

- Use future topology for new notes first.
- Keep existing files in place until an operator-approved migration exists.
- Maintain old phase folder indexes even after any future normalization.
- Prefer rollup indexes before folder movement.
- Preserve absolute source links in review notes.
- Never collapse active review notes into archive.

## Folders Needing Indexes Before Any Migration

- `50_EXTERNAL_RESEARCH`
- `57_DECISION_MEMORY`
- `69_COMPRESSION_EXECUTOR`
- `76_CONTRADICTION_MEMORY`
- `82_SESSION_EDGE_REVIEW`
- `86-96 executable folders`
- `90_MASTER_INDEX`

## Folders Needing Dashboards Before Any Migration

- external research ingestion
- compression/archive isolation
- contradiction memory/review
- SESSION_EDGE review/progress
- executable cognition/farming
- frontier pressure

## Future Migration Philosophy

Do not optimize for prettiness. Optimize for auditability, operator review, and not breaking links. The future topology should reduce navigation load while preserving the phase-by-phase provenance that made the current vault trustworthy.

## Safety

This future structure is advisory only. It performs no cleanup and authorizes no mutation.
