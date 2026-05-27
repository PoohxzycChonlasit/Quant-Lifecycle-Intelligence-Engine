# Obsidian Research OS Structure Audit

## Scope

Read-only structure audit of `obsidian_quant_research_os`. No files were moved, renamed, deleted, archived, compressed, rewritten, or indexed.

## Current Shape

- Total markdown notes: about `1256`
- Top-level folders: `94`
- Root-level vault notes: `10`
- Main growth zone: PH61-PH67 plus contradiction, executable, SESSION_EDGE, governance, and evidence-farming layers
- Highest density zone: generated/archive/external-ingestion folders
- Highest fragmentation zone: many small PH76-PH96 governance/executable folders

## Top Crowded Folders

| folder | rough notes | crowding read |
|---|---:|---|
| `69_COMPRESSION_EXECUTOR` | 340 | Very high density, mostly archived duplicates. |
| `50_EXTERNAL_RESEARCH` | 326 | Very high density, ingestion queues and source material. |
| `57_DECISION_MEMORY` | 104 | High density with archived and captured proposal subfolders. |
| `55_QUANT_LEARNING_OS` | 54 | Medium-high density across many subdomains. |
| `06_MICROSTRUCTURE` | 40 | Medium density, important research source area. |
| `18_COGNITION_PROPOSALS` | 21 | Medium density, generated proposal accumulation. |
| `09_OPERATOR` | 16 | Operator surface is growing. |
| `13_SKILLS` | 16 | Skill docs are compact but non-trivial. |
| `00_DASHBOARD` | 11 | Dashboard surface is manageable but central. |
| vault root | 10 | Root-level checkpoint/handoff/report notes are accumulating. |

## Folder Density Estimate

| density | criteria | observed folders |
|---|---|---|
| Very high | 100+ notes | `69_COMPRESSION_EXECUTOR`, `50_EXTERNAL_RESEARCH`, `57_DECISION_MEMORY` |
| High | 40-99 notes | `55_QUANT_LEARNING_OS`, `06_MICROSTRUCTURE` |
| Medium | 10-39 notes | `18_COGNITION_PROPOSALS`, `09_OPERATOR`, `13_SKILLS`, `00_DASHBOARD` |
| Low but fragmented | 2-9 notes per folder | PH61-PH96 system folders, contradiction/executable/session edge layers |

## Phase Growth

PH61-PH96 now acts like a phase-by-phase feature ledger. This is useful for lineage, but it creates many adjacent small folders with related governance and dashboard semantics.

Key recent groups:

- PH61-PH75: compression, archive, memory reduction, memory debt
- PH76-PH85: contradiction and SESSION_EDGE layers
- PH86-PH96: executable cognition and evidence farming layers
- PH67 docs currently live outside Obsidian under `docs/phase67_source_design`

## Master Index Structure

`90_MASTER_INDEX` has about `5` notes and already functions as a central surface. It is not overcrowded by count, but it is increasingly responsible for navigating many phase folders.

## Dashboard Folders

Dedicated dashboard folders exist for contradiction, SESSION_EDGE, executable, and farming dashboard surfaces:

- `80_CONTRADICTION_DASHBOARD`
- `85_SESSION_EDGE_DASHBOARD`
- `90_EXECUTABLE_DASHBOARD`
- `95_EXECUTABLE_FARMING_DASHBOARD`

The dashboard concept is healthy, but dashboard notes are spread by phase rather than collected into a dashboard hub.

## Review Folders

Review content is increasingly spread across:

- `78_CONTRADICTION_REVIEW_QUEUE`
- `82_SESSION_EDGE_REVIEW`
- `91_EXECUTABLE_OPERATOR_REVIEW`
- `09_OPERATOR`

The risk is that operator review state becomes fragmented across thematic folders.

## Checkpoint / Handoff Accumulation

Root-level checkpoint/handoff notes include:

- `PHASE_62_CONTRADICTION_CHECKPOINT.md`
- `PHASE_63_CHECKPOINT.md`
- `PHASE_63_HANDOFF.md`
- `PHASE_65_EXECUTABLE_COGNITION_CHECKPOINT.md`
- `PHASE_65_EXECUTABLE_HANDOFF.md`
- `PHASE_66_EVIDENCE_FARMING_CHECKPOINT.md`
- `PHASE_66_EVIDENCE_FARMING_HANDOFF.md`

These should remain untouched for now, but future cleanup should give them a dedicated planned home such as `phase_freeze/checkpoint/` and `phase_freeze/handoff/`.

## Safety

This audit is planning only. No cleanup action was performed.
