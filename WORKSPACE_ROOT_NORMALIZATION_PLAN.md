# Workspace Root Normalization Plan

Date: 2026-05-19
Mode: Planning output only; no normalization executed
Scope: Future canonical-root cleanup after Phase 22B verification

## Report Creation Caveat

Post-write verification detected duplicate report artifacts at the legacy container root:

```text
C:\quant\CANONICAL_ROOT_REBINDING_REPORT.md
C:\quant\WORKSPACE_ROOT_NORMALIZATION_PLAN.md
```

They were not moved, deleted, staged, committed, or pushed. The required report copies now exist at the allowed new-root paths.

## Goal

Normalize future cognition work around:

```text
C:\quant\Quant-Lifecycle-Intelligence-Engine
```

while preserving runtime isolation at:

```text
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
```

This plan is advisory only. No edits, moves, merges, pushes, deletes, or runtime changes were performed in Phase 22B.

## Recommended Future Convention

Use these canonical labels:

```text
CANONICAL_COGNITION_ROOT = C:\quant\Quant-Lifecycle-Intelligence-Engine
PROTECTED_RUNTIME_ROOT   = C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
LEGACY_CONTAINER_ROOT    = C:\quant
```

Never treat `C:\quant` as the active cognition workspace root in future prompts unless the task is explicitly auditing old-root drift.

## Prompt Template

Future prompts should begin with:

```text
Workspace:
C:\quant\Quant-Lifecycle-Intelligence-Engine

Canonical cognition root:
C:\quant\Quant-Lifecycle-Intelligence-Engine

Protected runtime repo:
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1

Runtime boundary:
Read-only unless explicitly authorized. Do not modify strategy, replay, wallet, risk, execution, or live/paper trading paths.
```

If old roots are relevant, prompts should say:

```text
Legacy paths to audit only:
C:\quant
C:\Users\POOHXYZ\Desktop\quant
F:\Projects\PPPPP_pro_trade
E:\Projects\PPPPP_pro_trade
```

## Recommended Later Edit Phase

Do not execute these steps without explicit operator approval.

### Step 1: Normalize Startup Files

Candidate files:

```text
shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md
shared_ai_bootstrap\SKILL.md
shared_ai_bootstrap\AGENT_STARTUP_PROTOCOL.md
shared_ai_bootstrap\SESSION_START_CHECKLIST.md
shared_ai_bootstrap\HERMES_STARTUP.md
shared_ai_bootstrap\OBSIDIAN_RETRIEVAL_PROTOCOL.md
```

Desired updates:

- Replace active workspace-root assumptions from `C:\quant` to `C:\quant\Quant-Lifecycle-Intelligence-Engine`.
- Preserve `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1` as protected runtime sibling.
- Label `C:\quant` as legacy/container root only.
- Keep startup read limits and no-runtime-authority rules unchanged.

### Step 2: Normalize Master Index / Compact State

Candidate files:

```text
obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md
obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md
```

Desired updates:

- Point startup evidence paths at the canonical cognition root.
- Keep runtime references as protected sibling repo paths.
- Preserve historical summaries where they are evidence of prior states.

### Step 3: Normalize Governance Docs

Candidate files:

```text
QUANT_RESEARCH_OS\README.md
QUANT_RESEARCH_OS\MASTER_QUANT_OS_INDEX.md
QUANT_RESEARCH_OS\GOVERNANCE\SAFETY_GOVERNANCE.md
reports\governance\AI_REPO_GOVERNANCE_RULES.md
reports\governance\REPOSITORY_BOUNDARY_POLICY.md
reports\governance\GOVERNANCE_HIERARCHY_MAP.md
```

Desired updates:

- Define cognition repo and runtime repo as sibling roots.
- Remove language that treats runtime as physically nested under the cognition workspace.
- Preserve the runtime protection boundary.

### Step 4: Normalize Hermes Path Assumptions

Candidate files:

```text
hermes_research_worker\hermes_paths.py
hermes_research_worker\README.md
hermes_research_worker\ENVIRONMENT_SETUP_REPORT.md
reports\setup\HERMES_LAPTOP_SETUP_REPORT.md
reports\setup\LAPTOP_SETUP_FINAL_REPORT.md
```

Desired updates:

- Anchor Hermes to `C:\quant\Quant-Lifecycle-Intelligence-Engine\hermes_research_worker`.
- Keep any runtime path config read-only and explicit.
- Do not run Hermes or replay jobs during path normalization unless separately authorized.

### Step 5: Decide Runtime Gitlink Policy

Current state:

```text
Polymarket-Adaptive-Quant-Engine-v.1 is tracked as mode 160000 in the cognition repo.
.gitmodules is missing.
Nested path is empty and not a runtime repo.
```

Operator should choose exactly one policy:

```text
Option A: No submodule model
Remove the gitlink in a controlled git phase and document runtime as a sibling repo.

Option B: Real submodule model
Add .gitmodules and initialize runtime as a real submodule.

Recommended: Option A, because runtime isolation is cleaner as a sibling repo.
```

Do not perform either option during a read-only audit.

### Step 6: VS Code Workspace Hygiene

Recommended future workspace behavior:

```text
Open:     C:\quant\Quant-Lifecycle-Intelligence-Engine
Do not open: C:\quant
```

Optional later artifact:

```text
C:\quant\Quant-Lifecycle-Intelligence-Engine\Quant-Lifecycle-Intelligence-Engine.code-workspace
```

If created, it should include only the cognition root by default. Runtime should be added only for explicit runtime audit sessions.

### Step 7: Old-Root Drift Tracking

Treat these as drift categories:

```text
Active startup drift: references that affect current agent startup behavior.
Operational path drift: references that affect Hermes, Obsidian, governance, or prompt behavior.
Historical report drift: references preserved as evidence and not automatically changed.
External legacy root drift: references to Desktop, F:, or E: paths.
```

Future cleanup should update active startup and operational drift first. Historical reports should be annotated only if necessary.

## Verification Gates For Later Phases

Before any future normalization is called complete, verify:

```text
git -C C:\quant\Quant-Lifecycle-Intelligence-Engine rev-parse --show-toplevel
git -C C:\quant\Polymarket-Adaptive-Quant-Engine-v.1 rev-parse --show-toplevel
git -C C:\quant\Quant-Lifecycle-Intelligence-Engine status --short --branch
git -C C:\quant\Polymarket-Adaptive-Quant-Engine-v.1 status --short --branch
```

Also verify:

```text
No runtime tracked files changed.
No replay commands were run.
No live or paper trading paths were enabled.
No secrets were read or exposed.
No merge, commit, or push occurred unless that later phase explicitly authorizes it.
```

## Phase 22B Safety Confirmation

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
