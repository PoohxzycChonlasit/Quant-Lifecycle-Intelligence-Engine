# Root Document Inventory

Phase: 22C
Status: Planning and inventory only
Workspace: `C:\quant`

## Purpose

Inventory the current root-level Markdown documentation before any documentation refactor.

This inventory is root-only. It does not move, rename, delete, stage, commit, or push files.

## Inventory Method

Command scope:

- Root path only: `C:\quant`
- File type: `*.md`
- Metadata used: file name, file size, first heading line

Excluded from inventory:

- Runtime repository contents
- Obsidian vault deep scan
- Hermes source scan
- Secret-like files
- Non-Markdown files

## Root-Level Markdown Inventory

| File | Classification | Current Role | Suggested Future Location | Refactor Risk |
|---|---|---|---|---|
| `AI_REPO_GOVERNANCE_RULES.md` | governance | AI repository rules | `QUANT_RESEARCH_OS\GOVERNANCE\repo\AI_REPO_GOVERNANCE_RULES.md` | Medium: likely referenced by future agents |
| `CANONICAL_REPO_ARCHITECTURE_OPTIONS.md` | architecture | Repo architecture decision record | `QUANT_RESEARCH_OS\ARCHITECTURE\repo\CANONICAL_REPO_ARCHITECTURE_OPTIONS.md` | Medium: governance baseline reference |
| `COMPACT_STATE_RETRIEVAL_DISCIPLINE.md` | continuity | Retrieval discipline | `QUANT_RESEARCH_OS\CONTINUITY\COMPACT_STATE_RETRIEVAL_DISCIPLINE.md` | High: startup-adjacent retrieval guidance |
| `CONTINUITY_SNAPSHOT_MODEL.md` | continuity | Continuity snapshot model | `QUANT_RESEARCH_OS\CONTINUITY\CONTINUITY_SNAPSHOT_MODEL.md` | Medium |
| `CONTRADICTION_GOVERNANCE_POLICY.md` | governance | Contradiction policy | `QUANT_RESEARCH_OS\GOVERNANCE\contradictions\CONTRADICTION_GOVERNANCE_POLICY.md` | Medium |
| `CONTRADICTION_OBSERVABILITY_FLOW.md` | governance | Passive contradiction observability flow | `QUANT_RESEARCH_OS\GOVERNANCE\contradictions\CONTRADICTION_OBSERVABILITY_FLOW.md` | Medium |
| `CONTRADICTION_REVIEW_WORKFLOW.md` | operational workflow | Operator contradiction workflow | `QUANT_RESEARCH_OS\OPERATIONS\operator_review\CONTRADICTION_REVIEW_WORKFLOW.md` | Medium |
| `GIT_BOOTSTRAP_REPORT.md` | setup reports | Git bootstrap report | `QUANT_RESEARCH_OS\REPORTS\setup\GIT_BOOTSTRAP_REPORT.md` | Low |
| `GIT_COLLISION_INVENTORY.md` | setup reports | Phase 19A collision inventory | `QUANT_RESEARCH_OS\REPORTS\git\GIT_COLLISION_INVENTORY.md` | Medium: committed governance baseline |
| `GIT_SYNC_REPORT.md` | setup reports | Git sync report | `QUANT_RESEARCH_OS\REPORTS\git\GIT_SYNC_REPORT.md` | Low |
| `GIT_TOPOLOGY_DISCOVERY_REPORT.md` | setup reports | Phase 19B topology report | `QUANT_RESEARCH_OS\REPORTS\git\GIT_TOPOLOGY_DISCOVERY_REPORT.md` | Medium: committed governance baseline |
| `GOVERNANCE_HIERARCHY_MAP.md` | governance | Governance hierarchy | `QUANT_RESEARCH_OS\GOVERNANCE\GOVERNANCE_HIERARCHY_MAP.md` | High: master navigation |
| `HERMES_CONTRADICTION_REVIEW_ENGINE.md` | governance | Contradiction engine design | `QUANT_RESEARCH_OS\GOVERNANCE\contradictions\HERMES_CONTRADICTION_REVIEW_ENGINE.md` | Medium |
| `HERMES_LAPTOP_SETUP_REPORT.md` | setup reports | Hermes setup report | `QUANT_RESEARCH_OS\REPORTS\setup\HERMES_LAPTOP_SETUP_REPORT.md` | Low |
| `HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md` | operational workflow | Hermes to Obsidian workflow | `QUANT_RESEARCH_OS\OPERATIONS\HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md` | High: recent operational baseline |
| `HERMES_RESEARCH_MEMORY_INDEX_LAYER.md` | cognition docs | Research memory index design | `QUANT_RESEARCH_OS\COGNITION\memory\HERMES_RESEARCH_MEMORY_INDEX_LAYER.md` | Medium |
| `LAPTOP_EXISTENCE_CHECK_REPORT.md` | setup reports | Laptop existence check | `QUANT_RESEARCH_OS\REPORTS\setup\LAPTOP_EXISTENCE_CHECK_REPORT.md` | Low |
| `LAPTOP_SETUP_FINAL_REPORT.md` | setup reports | Laptop setup final report | `QUANT_RESEARCH_OS\REPORTS\setup\LAPTOP_SETUP_FINAL_REPORT.md` | Low |
| `MASTER_GOVERNANCE_INDEX.md` | governance | Master governance navigation | `QUANT_RESEARCH_OS\GOVERNANCE\MASTER_GOVERNANCE_INDEX.md` | High: should remain easy to find |
| `MODEL_SETUP_REPORT.md` | setup reports | Model setup report | `QUANT_RESEARCH_OS\REPORTS\setup\MODEL_SETUP_REPORT.md` | Low |
| `OBSIDIAN_LAPTOP_SETUP_REPORT.md` | setup reports | Obsidian setup report | `QUANT_RESEARCH_OS\REPORTS\setup\OBSIDIAN_LAPTOP_SETUP_REPORT.md` | Low |
| `OPERATOR_REVIEW_QUEUE_SPEC.md` | operational workflow | Operator review queue spec | `QUANT_RESEARCH_OS\OPERATIONS\operator_review\OPERATOR_REVIEW_QUEUE_SPEC.md` | Medium |
| `PASSIVE_CONTRADICTION_SCHEMA.md` | governance | Passive contradiction schema | `QUANT_RESEARCH_OS\GOVERNANCE\contradictions\PASSIVE_CONTRADICTION_SCHEMA.md` | Medium |
| `PASSIVE_REPLAY_KNOWLEDGE_LINKAGE.md` | replay intelligence | Replay knowledge linkage | `QUANT_RESEARCH_OS\REPLAY_INTELLIGENCE\PASSIVE_REPLAY_KNOWLEDGE_LINKAGE.md` | Medium: new baseline |
| `PATH_NORMALIZATION_REPORT.md` | setup reports | Path normalization report | `QUANT_RESEARCH_OS\REPORTS\setup\PATH_NORMALIZATION_REPORT.md` | Low |
| `PROJECT_DISCOVERY_REPORT.md` | architecture | Project discovery report | `QUANT_RESEARCH_OS\ARCHITECTURE\discovery\PROJECT_DISCOVERY_REPORT.md` | High: referenced by compact state and master index |
| `README.md` | onboarding | Repository entry point | `README.md` | High: should remain at root |
| `REPLAY_CONTINUITY_RETRIEVAL_MODEL.md` | replay intelligence | Replay retrieval model | `QUANT_RESEARCH_OS\REPLAY_INTELLIGENCE\REPLAY_CONTINUITY_RETRIEVAL_MODEL.md` | Medium: new baseline |
| `REPO_GOVERNANCE_RECOMMENDATIONS.md` | governance | Repo governance recommendations | `QUANT_RESEARCH_OS\GOVERNANCE\repo\REPO_GOVERNANCE_RECOMMENDATIONS.md` | Medium: committed governance baseline |
| `REPOSITORY_BOUNDARY_POLICY.md` | governance | Runtime/cognition boundary policy | `QUANT_RESEARCH_OS\GOVERNANCE\repo\REPOSITORY_BOUNDARY_POLICY.md` | High: runtime isolation policy |
| `RESEARCH_CONTINUITY_STATE_ARCHITECTURE.md` | continuity | Continuity architecture | `QUANT_RESEARCH_OS\CONTINUITY\RESEARCH_CONTINUITY_STATE_ARCHITECTURE.md` | Medium |
| `SESSION_HANDOFF_AND_COMPACT_STATE_RULES.md` | operational workflow | Session handoff and compact-state rules | `QUANT_RESEARCH_OS\OPERATIONS\SESSION_HANDOFF_AND_COMPACT_STATE_RULES.md` | High: recent operational baseline |

## Category Summary

| Category | Count | Files |
|---|---:|---|
| governance | 10 | `AI_REPO_GOVERNANCE_RULES.md`, `CONTRADICTION_GOVERNANCE_POLICY.md`, `CONTRADICTION_OBSERVABILITY_FLOW.md`, `GOVERNANCE_HIERARCHY_MAP.md`, `HERMES_CONTRADICTION_REVIEW_ENGINE.md`, `MASTER_GOVERNANCE_INDEX.md`, `PASSIVE_CONTRADICTION_SCHEMA.md`, `REPO_GOVERNANCE_RECOMMENDATIONS.md`, `REPOSITORY_BOUNDARY_POLICY.md`, plus repo governance crossover docs |
| continuity | 3 | `COMPACT_STATE_RETRIEVAL_DISCIPLINE.md`, `CONTINUITY_SNAPSHOT_MODEL.md`, `RESEARCH_CONTINUITY_STATE_ARCHITECTURE.md` |
| replay intelligence | 2 | `PASSIVE_REPLAY_KNOWLEDGE_LINKAGE.md`, `REPLAY_CONTINUITY_RETRIEVAL_MODEL.md` |
| setup reports | 9 | Git, laptop, path, model, Hermes, Obsidian setup reports |
| cognition docs | 1 | `HERMES_RESEARCH_MEMORY_INDEX_LAYER.md` |
| architecture docs | 2 | `CANONICAL_REPO_ARCHITECTURE_OPTIONS.md`, `PROJECT_DISCOVERY_REPORT.md` |
| operational workflow docs | 4 | `CONTRADICTION_REVIEW_WORKFLOW.md`, `HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md`, `OPERATOR_REVIEW_QUEUE_SPEC.md`, `SESSION_HANDOFF_AND_COMPACT_STATE_RULES.md` |
| onboarding root docs | 1 | `README.md` |

## Current Root-Clutter Risks

- Root now mixes onboarding, governance baselines, setup reports, continuity designs, replay intelligence, and operational workflow docs.
- Future agents may over-read root files instead of using compact-state-first navigation.
- Setup reports have lower day-to-day retrieval value but occupy the same visual priority as governance-critical docs.
- Several governance and contradiction documents are related but not colocated in a stable folder hierarchy.
- Recent replay and Hermes workflow docs are likely to grow, making root ambiguity worse.

## High-Risk Reference Dependencies

The following should not be moved until a reference update plan exists:

- `PROJECT_DISCOVERY_REPORT.md`: referenced by compact state and master index.
- `MASTER_GOVERNANCE_INDEX.md`: likely intended as governance entry point.
- `GOVERNANCE_HIERARCHY_MAP.md`: navigation and precedence map.
- `REPOSITORY_BOUNDARY_POLICY.md`: runtime isolation policy.
- `COMPACT_STATE_RETRIEVAL_DISCIPLINE.md`: startup-adjacent retrieval discipline.
- `HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md`: operational workflow baseline.
- `SESSION_HANDOFF_AND_COMPACT_STATE_RULES.md`: compact-state maintenance baseline.

## Recommended Root Keepers

Root should eventually retain only:

- `README.md`
- `.gitignore`
- Minimal repo bootstrap or pointer docs, if approved later
- Possibly a single `QUANT_RESEARCH_OS_INDEX.md` pointer, if the operator wants one

No files were moved in this phase.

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
