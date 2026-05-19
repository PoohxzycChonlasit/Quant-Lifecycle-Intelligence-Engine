# Phase 22C Root Normalization Strategy

Date: 2026-05-19
Mode: Read-only planning plus allowed report creation
Workspace: `C:\quant\Quant-Lifecycle-Intelligence-Engine`

## Purpose

Prepare a future-safe strategy for normalizing workspace root assumptions without executing cleanup, migration, git normalization, runtime changes, merge, commit, push, deletion, or move operations.

## Canonical Root Decision

Recommended canonical cognition root:

```text
C:\quant\Quant-Lifecycle-Intelligence-Engine
```

Protected runtime repo:

```text
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
```

Legacy/container root:

```text
C:\quant
```

The canonical cognition root should be the default workspace for future AI and editor sessions. The protected runtime repo should remain a sibling repo, not a child execution surface for cognition tasks. `C:\quant` should be treated as a legacy/container path and should not be opened as the active workspace for normal cognition work.

## Root / Path Assumption Inventory

### Active Startup Assumptions

Files with active startup path assumptions still pointing at `C:\quant`:

```text
shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md
shared_ai_bootstrap\SKILL.md
shared_ai_bootstrap\AGENT_STARTUP_PROTOCOL.md
shared_ai_bootstrap\SESSION_START_CHECKLIST.md
shared_ai_bootstrap\HERMES_STARTUP.md
shared_ai_bootstrap\OBSIDIAN_RETRIEVAL_PROTOCOL.md
shared_ai_bootstrap\HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md
```

Risk:

- Future agents may start from `C:\quant`, causing patch resolution ambiguity and SCM confusion.
- Startup order can still be followed, but its absolute paths do not reflect the new canonical root.

Planning action:

- Later edit phase should update active startup instructions to use `C:\quant\Quant-Lifecycle-Intelligence-Engine` as cognition root.
- Runtime references should remain `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1` and stay protected/read-only unless explicitly authorized.

### Master Index / Compact State Assumptions

Files with master state path assumptions:

```text
obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md
obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md
```

Risk:

- Compact state and master index may continue to teach agents that `C:\quant` is the workspace root.
- Historical evidence should not be silently rewritten into false history.

Planning action:

- Later edit phase should distinguish current canonical paths from historical path evidence.
- Add a short root-binding note to compact state after operator approval.

### Governance Assumptions

Files with governance/root-boundary path assumptions:

```text
QUANT_RESEARCH_OS\README.md
QUANT_RESEARCH_OS\MASTER_QUANT_OS_INDEX.md
QUANT_RESEARCH_OS\PHASE_3_REPORT.md
QUANT_RESEARCH_OS\GOVERNANCE\SAFETY_GOVERNANCE.md
reports\governance\AI_REPO_GOVERNANCE_RULES.md
reports\governance\REPOSITORY_BOUNDARY_POLICY.md
reports\governance\GOVERNANCE_HIERARCHY_MAP.md
```

Risk:

- Governance docs may still describe runtime as nested under the cognition workspace or treat `C:\quant` as the meta cognition repo.
- This can cause future agents to reason from an outdated topology.

Planning action:

- Later edit phase should update current-policy sections to use sibling-repo language.
- Historical reports should remain historical unless explicitly annotated.

### Hermes / Tooling Assumptions

Important active code/path anchor:

```text
hermes_research_worker\hermes_paths.py
```

Observed path assumption:

```text
ROOT = Path(r"C:\quant")
```

Related setup/report files:

```text
hermes_research_worker\ENVIRONMENT_SETUP_REPORT.md
hermes_research_worker\README.md
reports\setup\HERMES_LAPTOP_SETUP_REPORT.md
reports\setup\LAPTOP_SETUP_FINAL_REPORT.md
reports\setup\LAPTOP_EXISTENCE_CHECK_REPORT.md
reports\setup\OBSIDIAN_LAPTOP_SETUP_REPORT.md
reports\recovery\PATH_NORMALIZATION_REPORT.md
```

Risk:

- Hermes path checks or future dry-runs may bind to old `C:\quant` assumptions.
- Hermes reports may point agents to stale locations.

Planning action:

- Later phase should update Hermes path constants only after a dedicated Hermes path audit.
- Do not run Hermes, replay, or trading jobs as part of root normalization unless separately authorized.

### Prior Phase Reports / Historical Records

Root-level and reports directory files contain historical `C:\quant`, Desktop, `F:`, and `E:` references:

```text
PROJECT_DISCOVERY_REPORT.md
GIT_BOOTSTRAP_REPORT.md
GIT_SUBMODULE_404_DIAGNOSTIC_REPORT.md
ROOT_CLASSIFICATION_REPORT.md
ROOT_CLEANUP_REPORT.md
ROOT_FINAL_STATE.md
reports\git\GIT_TOPOLOGY_DISCOVERY_REPORT.md
reports\architecture\ROOT_DOCUMENT_INVENTORY.md
reports\recovery\PATH_NORMALIZATION_REPORT.md
```

Risk:

- Historical reports can look like current instructions if agents read them without context.

Planning action:

- Preserve historical reports.
- Add an index or front-matter note later stating which reports are historical and superseded by the canonical root decision.

## Future Prompt Convention

Future prompts should use this exact convention:

```text
Workspace:
C:\quant\Quant-Lifecycle-Intelligence-Engine

Canonical cognition root:
C:\quant\Quant-Lifecycle-Intelligence-Engine

Protected runtime repo:
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1

Legacy/container root:
C:\quant

Rule:
Treat C:\quant as a legacy/container path only. Do not use it as the active workspace root unless explicitly auditing old-root drift.
```

Future prompts should avoid:

```text
Workspace: C:\quant
Workspace: C:\Users\POOHXYZ\Desktop\quant
Workspace: F:\Projects\PPPPP_pro_trade
Workspace: E:\Projects\PPPPP_pro_trade
```

When old paths must be referenced, label them as:

```text
legacy path reference
historical report path
old-root drift candidate
container root, not active workspace
```

## Future AI Startup Convention

Recommended future startup order after an approved normalization edit:

```text
1. C:\quant\Quant-Lifecycle-Intelligence-Engine\shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md
2. C:\quant\Quant-Lifecycle-Intelligence-Engine\shared_ai_bootstrap\SKILL.md
3. C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md
4. C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md
5. One task-relevant skill only
```

Startup docs should state:

- Cognition tasks start from `C:\quant\Quant-Lifecycle-Intelligence-Engine`.
- Runtime repo is `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`.
- Runtime remains protected and read-only unless explicitly authorized.
- `C:\quant` is a container/legacy root and must not be used for normal patching.

## Future Path Discipline

Required discipline for later phases:

- Use absolute paths in reports and prompts.
- Use `git -C <exact-root>` for git verification.
- Use `apply_patch` paths rooted at the canonical cognition root or explicitly prefixed with `Quant-Lifecycle-Intelligence-Engine\` when the execution environment resolves from `C:\quant`.
- Before writing any file, verify whether it already exists.
- Do not write reports to `C:\quant` unless a future phase explicitly allows the legacy/container root as a target.
- Treat runtime paths as read-only evidence sources, not write targets.

## Future Normalization Ordering

Safest order:

1. Freeze the canonical path convention in a short operator-approved root-binding note.
2. Update active startup docs first.
3. Update compact state and master index second.
4. Update governance current-policy docs third.
5. Update Hermes path anchors in a dedicated Hermes-only phase.
6. Resolve incomplete runtime gitlink/submodule policy in a dedicated git-normalization phase.
7. Create or update a VS Code workspace file only after path text is normalized.
8. Plan legacy duplicate artifact cleanup only after the new-root reports are committed or otherwise preserved by operator decision.

## Future Cleanup Ordering

Cleanup should be a later explicit phase. Safest order:

1. Inventory duplicate report artifacts under `C:\quant` and under the canonical root.
2. Classify each as active, duplicate, historical, or unknown.
3. Preserve canonical-root copies first.
4. Produce a proposed deletion list only; require operator approval before deleting anything.
5. If approved, delete only exact duplicate artifacts, never directories.
6. Re-run git root verification after cleanup.
7. Do not touch runtime repo contents.

Known duplicate artifacts from prior phase:

```text
C:\quant\CANONICAL_ROOT_REBINDING_REPORT.md
C:\quant\WORKSPACE_ROOT_NORMALIZATION_PLAN.md
```

Required canonical copies:

```text
C:\quant\Quant-Lifecycle-Intelligence-Engine\CANONICAL_ROOT_REBINDING_REPORT.md
C:\quant\Quant-Lifecycle-Intelligence-Engine\WORKSPACE_ROOT_NORMALIZATION_PLAN.md
```

## Git Normalization Ideas For Later

Current known issue:

```text
Polymarket-Adaptive-Quant-Engine-v.1 is tracked in cognition repo as mode 160000.
.gitmodules is missing.
The nested path is empty and has no .git.
The active runtime repo is a sibling at C:\quant\Polymarket-Adaptive-Quant-Engine-v.1.
```

Recommended policy:

```text
Use sibling runtime repo model.
Do not use submodule model unless the operator explicitly wants submodule workflow.
```

Future options:

- Option A, recommended: remove the gitlink in a controlled git phase and document runtime as a sibling protected repo.
- Option B: add `.gitmodules` and make runtime a real submodule.

No gitlink repair, submodule init, merge, commit, push, or deletion was performed in this phase.

## Verification Requirements For Future Implementation

Before claiming a future normalization phase is complete, verify:

```text
git -C C:\quant\Quant-Lifecycle-Intelligence-Engine rev-parse --show-toplevel
git -C C:\quant\Quant-Lifecycle-Intelligence-Engine status --short --branch
git -C C:\quant\Polymarket-Adaptive-Quant-Engine-v.1 rev-parse --show-toplevel
git -C C:\quant\Polymarket-Adaptive-Quant-Engine-v.1 status --short --branch
```

And confirm:

- No runtime tracked files changed.
- No replay jobs ran.
- No live or paper trading paths changed.
- No secrets were read or exposed.
- No merge, commit, or push occurred unless that future phase explicitly authorizes it.

## Safety Confirmation

Runtime behavior changed: No

Live behavior changed: No

Trading runtime modified: No

Replay logic modified: No

Runtime repo modified: No

Merge performed: No

Commit performed: No

Push performed: No

Files overwritten: No

Secrets exposed: No

Replay/trading runtime executed: No

