# Documentation Architecture Refactor Plan

Phase: 22C
Status: Planning and inventory only
Workspace: `C:\quant`

## Purpose

Design a safe documentation architecture refactor before moving any files.

The goal is to reduce root clutter, retrieval ambiguity, onboarding noise, governance duplication, and context drift without breaking continuity or references.

This phase does not move, rename, delete, stage, commit, push, or restructure files.

## Planning Inputs

Read and inspected:

- `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
- `shared_ai_bootstrap\SKILL.md`
- `shared_ai_bootstrap\AGENT_STARTUP_PROTOCOL.md`
- `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
- `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
- `obsidian_quant_research_os\13_SKILLS\TASK_QUEUE_SKILL.md`
- Root-only Markdown inventory from `C:\quant\*.md`
- Top-level `QUANT_RESEARCH_OS` directory listing

The existing `QUANT_RESEARCH_OS` tree currently contains uppercase directories:

- `QUANT_RESEARCH_OS\AI_RUNTIME`
- `QUANT_RESEARCH_OS\COGNITION`
- `QUANT_RESEARCH_OS\GOVERNANCE`

Because Windows paths are case-insensitive, the recommended target architecture uses uppercase canonical folder names to avoid duplicate-path ambiguity.

## Target Documentation Architecture

Recommended future structure:

```text
C:\quant
  README.md
  QUANT_RESEARCH_OS\
    MASTER_QUANT_OS_INDEX.md
    README.md
    ARCHITECTURE\
      discovery\
      repo\
    COGNITION\
      memory\
      research_state\
    CONTINUITY\
    GOVERNANCE\
      repo\
      contradictions\
      evidence\
    OPERATIONS\
      operator_review\
      hermes_obsidian\
    REPLAY_INTELLIGENCE\
    REPORTS\
      git\
      setup\
      phase_reports\
```

## Architecture Rationale

### Root

Root should remain a low-noise entry point. It should not be the permanent home for every governance, continuity, setup, and research design document.

Root should retain:

- Repository `README.md`
- `.gitignore`
- Minimal pointer docs only if approved

### `QUANT_RESEARCH_OS\GOVERNANCE`

Owns rules, policies, boundaries, contradiction governance, and repository discipline.

Suitable docs:

- Repository boundary policies
- AI repo governance rules
- Governance hierarchy and index
- Contradiction governance
- Evidence promotion governance

### `QUANT_RESEARCH_OS\CONTINUITY`

Owns compact-state retrieval discipline, continuity snapshots, session continuity architecture, and long-lived cognition support.

Suitable docs:

- Compact-state retrieval discipline
- Research continuity state architecture
- Continuity snapshot model

### `QUANT_RESEARCH_OS\REPLAY_INTELLIGENCE`

Owns passive replay knowledge linkage and replay continuity retrieval design.

Suitable docs:

- Passive replay linkage
- Replay continuity retrieval
- Replay lineage intelligence design

### `QUANT_RESEARCH_OS\OPERATIONS`

Owns human and AI operational workflows.

Suitable docs:

- Hermes to Obsidian workflow
- Session handoff rules
- Operator review queue
- Contradiction review workflow

### `QUANT_RESEARCH_OS\REPORTS`

Owns setup reports, Git topology reports, laptop setup reports, and one-time inventories.

Suitable docs:

- Git reports
- Path normalization reports
- Laptop setup reports
- Model setup reports

### `QUANT_RESEARCH_OS\ARCHITECTURE`

Owns discovery reports and structural decision records.

Suitable docs:

- Project discovery
- Canonical repository architecture options
- Future architecture decision records

## Safe Move Plan

No moves are authorized in this phase. The following is a proposed future plan only.

| Stage | Source | Target | Dependency Risk | Startup Impact Risk | Retrieval Impact Risk |
|---|---|---|---|---|---|
| 1 | `GIT_BOOTSTRAP_REPORT.md` | `QUANT_RESEARCH_OS\REPORTS\git\GIT_BOOTSTRAP_REPORT.md` | Low | Low | Low |
| 1 | `GIT_SYNC_REPORT.md` | `QUANT_RESEARCH_OS\REPORTS\git\GIT_SYNC_REPORT.md` | Low | Low | Low |
| 1 | `PATH_NORMALIZATION_REPORT.md` | `QUANT_RESEARCH_OS\REPORTS\setup\PATH_NORMALIZATION_REPORT.md` | Low | Low | Low |
| 1 | `LAPTOP_EXISTENCE_CHECK_REPORT.md` | `QUANT_RESEARCH_OS\REPORTS\setup\LAPTOP_EXISTENCE_CHECK_REPORT.md` | Low | Low | Low |
| 1 | `HERMES_LAPTOP_SETUP_REPORT.md` | `QUANT_RESEARCH_OS\REPORTS\setup\HERMES_LAPTOP_SETUP_REPORT.md` | Low | Low | Low |
| 1 | `OBSIDIAN_LAPTOP_SETUP_REPORT.md` | `QUANT_RESEARCH_OS\REPORTS\setup\OBSIDIAN_LAPTOP_SETUP_REPORT.md` | Low | Low | Low |
| 1 | `MODEL_SETUP_REPORT.md` | `QUANT_RESEARCH_OS\REPORTS\setup\MODEL_SETUP_REPORT.md` | Low | Low | Low |
| 1 | `LAPTOP_SETUP_FINAL_REPORT.md` | `QUANT_RESEARCH_OS\REPORTS\setup\LAPTOP_SETUP_FINAL_REPORT.md` | Low | Low | Low |
| 2 | `GIT_COLLISION_INVENTORY.md` | `QUANT_RESEARCH_OS\REPORTS\git\GIT_COLLISION_INVENTORY.md` | Medium | Low | Medium |
| 2 | `GIT_TOPOLOGY_DISCOVERY_REPORT.md` | `QUANT_RESEARCH_OS\REPORTS\git\GIT_TOPOLOGY_DISCOVERY_REPORT.md` | Medium | Low | Medium |
| 2 | `CANONICAL_REPO_ARCHITECTURE_OPTIONS.md` | `QUANT_RESEARCH_OS\ARCHITECTURE\repo\CANONICAL_REPO_ARCHITECTURE_OPTIONS.md` | Medium | Low | Medium |
| 2 | `PROJECT_DISCOVERY_REPORT.md` | `QUANT_RESEARCH_OS\ARCHITECTURE\discovery\PROJECT_DISCOVERY_REPORT.md` | High | Medium | High |
| 3 | `AI_REPO_GOVERNANCE_RULES.md` | `QUANT_RESEARCH_OS\GOVERNANCE\repo\AI_REPO_GOVERNANCE_RULES.md` | Medium | Low | Medium |
| 3 | `REPO_GOVERNANCE_RECOMMENDATIONS.md` | `QUANT_RESEARCH_OS\GOVERNANCE\repo\REPO_GOVERNANCE_RECOMMENDATIONS.md` | Medium | Low | Medium |
| 3 | `REPOSITORY_BOUNDARY_POLICY.md` | `QUANT_RESEARCH_OS\GOVERNANCE\repo\REPOSITORY_BOUNDARY_POLICY.md` | High | Medium | High |
| 3 | `MASTER_GOVERNANCE_INDEX.md` | `QUANT_RESEARCH_OS\GOVERNANCE\MASTER_GOVERNANCE_INDEX.md` | High | Medium | High |
| 3 | `GOVERNANCE_HIERARCHY_MAP.md` | `QUANT_RESEARCH_OS\GOVERNANCE\GOVERNANCE_HIERARCHY_MAP.md` | High | Medium | High |
| 4 | `HERMES_CONTRADICTION_REVIEW_ENGINE.md` | `QUANT_RESEARCH_OS\GOVERNANCE\contradictions\HERMES_CONTRADICTION_REVIEW_ENGINE.md` | Medium | Low | Medium |
| 4 | `CONTRADICTION_GOVERNANCE_POLICY.md` | `QUANT_RESEARCH_OS\GOVERNANCE\contradictions\CONTRADICTION_GOVERNANCE_POLICY.md` | Medium | Low | Medium |
| 4 | `PASSIVE_CONTRADICTION_SCHEMA.md` | `QUANT_RESEARCH_OS\GOVERNANCE\contradictions\PASSIVE_CONTRADICTION_SCHEMA.md` | Medium | Low | Medium |
| 4 | `CONTRADICTION_OBSERVABILITY_FLOW.md` | `QUANT_RESEARCH_OS\GOVERNANCE\contradictions\CONTRADICTION_OBSERVABILITY_FLOW.md` | Medium | Low | Medium |
| 5 | `CONTRADICTION_REVIEW_WORKFLOW.md` | `QUANT_RESEARCH_OS\OPERATIONS\operator_review\CONTRADICTION_REVIEW_WORKFLOW.md` | Medium | Low | Medium |
| 5 | `OPERATOR_REVIEW_QUEUE_SPEC.md` | `QUANT_RESEARCH_OS\OPERATIONS\operator_review\OPERATOR_REVIEW_QUEUE_SPEC.md` | Medium | Low | Medium |
| 5 | `HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md` | `QUANT_RESEARCH_OS\OPERATIONS\hermes_obsidian\HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md` | High | Medium | High |
| 5 | `SESSION_HANDOFF_AND_COMPACT_STATE_RULES.md` | `QUANT_RESEARCH_OS\OPERATIONS\hermes_obsidian\SESSION_HANDOFF_AND_COMPACT_STATE_RULES.md` | High | Medium | High |
| 6 | `COMPACT_STATE_RETRIEVAL_DISCIPLINE.md` | `QUANT_RESEARCH_OS\CONTINUITY\COMPACT_STATE_RETRIEVAL_DISCIPLINE.md` | High | High | High |
| 6 | `RESEARCH_CONTINUITY_STATE_ARCHITECTURE.md` | `QUANT_RESEARCH_OS\CONTINUITY\RESEARCH_CONTINUITY_STATE_ARCHITECTURE.md` | Medium | Low | Medium |
| 6 | `CONTINUITY_SNAPSHOT_MODEL.md` | `QUANT_RESEARCH_OS\CONTINUITY\CONTINUITY_SNAPSHOT_MODEL.md` | Medium | Low | Medium |
| 7 | `HERMES_RESEARCH_MEMORY_INDEX_LAYER.md` | `QUANT_RESEARCH_OS\COGNITION\memory\HERMES_RESEARCH_MEMORY_INDEX_LAYER.md` | Medium | Low | Medium |
| 7 | `PASSIVE_REPLAY_KNOWLEDGE_LINKAGE.md` | `QUANT_RESEARCH_OS\REPLAY_INTELLIGENCE\PASSIVE_REPLAY_KNOWLEDGE_LINKAGE.md` | Medium | Low | Medium |
| 7 | `REPLAY_CONTINUITY_RETRIEVAL_MODEL.md` | `QUANT_RESEARCH_OS\REPLAY_INTELLIGENCE\REPLAY_CONTINUITY_RETRIEVAL_MODEL.md` | Medium | Low | Medium |

## Root Cleanup Strategy

Recommended cleanup sequence:

1. Move low-risk setup reports first.
2. Create or update a single documentation index after the first move batch.
3. Move Git reports and repo architecture docs.
4. Move governance docs only after references are mapped.
5. Move continuity and compact-state-adjacent docs last.
6. Keep `README.md` at root.
7. Do not move startup bootstrap files from `shared_ai_bootstrap`.
8. Do not move Obsidian compact state during this refactor.
9. Do not move runtime repository files.

## Reference Update Requirements

Before any future move phase, create a reference map for:

- Root docs referencing other root docs
- `README.md` links
- `QUANT_RESEARCH_OS\MASTER_QUANT_OS_INDEX.md`
- `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
- `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
- Any governance document that names another root-level document

The reference map should be created before moving high-risk governance or continuity files.

## Minimal Startup Surface Goal

The future startup surface should remain deterministic:

- `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
- `shared_ai_bootstrap\SKILL.md`
- `shared_ai_bootstrap\AGENT_STARTUP_PROTOCOL.md`
- `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
- `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
- exactly one task-relevant skill

Root cleanup should not add extra mandatory startup files.

## Future Documentation Discipline

Future docs should follow these placement rules:

- Governance policy: `QUANT_RESEARCH_OS\GOVERNANCE`
- Repository boundary policy: `QUANT_RESEARCH_OS\GOVERNANCE\repo`
- Contradiction governance: `QUANT_RESEARCH_OS\GOVERNANCE\contradictions`
- Continuity and compact-state design: `QUANT_RESEARCH_OS\CONTINUITY`
- Replay intelligence design: `QUANT_RESEARCH_OS\REPLAY_INTELLIGENCE`
- Hermes and operator workflows: `QUANT_RESEARCH_OS\OPERATIONS`
- Setup and one-time reports: `QUANT_RESEARCH_OS\REPORTS`
- Architecture and discovery records: `QUANT_RESEARCH_OS\ARCHITECTURE`
- Research memory and cognition design: `QUANT_RESEARCH_OS\COGNITION`

New root-level Markdown files should require explicit operator approval unless they are:

- `README.md`
- temporary task output explicitly requested at root
- a migration pointer created during an approved refactor

## Refactor Guardrails

Any future move phase must:

- Use exact file paths
- Avoid `git add .`
- Avoid runtime repo paths
- Avoid Obsidian UI-state files
- Preserve file contents
- Update references in the same approved phase or leave clear compatibility pointers
- Verify no merge is active
- Verify no runtime repo tracked files changed
- Stop on unexpected conflicts

## Non-Goals

This plan does not:

- Move files
- Rename files
- Delete files
- Create target folders
- Update references
- Stage changes
- Commit changes
- Push changes
- Modify runtime code
- Inspect runtime logic

## Recommended Next Phase

Phase 22D should be a reference-impact map before any move operation.

Recommended allowed writes for that future phase:

- `DOCUMENTATION_REFERENCE_IMPACT_MAP.md`
- `DOCUMENTATION_REFACTOR_EXECUTION_CHECKLIST.md`

Only after that should the operator approve a low-risk Stage 1 move batch.

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Files moved: No
- Files renamed: No
- Files deleted: No
- Merge performed: No
- Secrets exposed: No
- Replay/trading runtime executed: No
