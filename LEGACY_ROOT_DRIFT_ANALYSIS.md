# Phase 22C Legacy Root Drift Analysis

Date: 2026-05-19
Mode: Read-only planning plus allowed report creation
Workspace: `C:\quant\Quant-Lifecycle-Intelligence-Engine`

## Purpose

Document known old-root drift risks and propose future-safe cleanup ordering without mutating the workspace.

## Inspection Scope

Targeted inspection only. No broad vault scan and no runtime trading-code inspection.

Inspected path/reference areas:

```text
shared_ai_bootstrap
QUANT_RESEARCH_OS
reports
hermes_research_worker
obsidian_quant_research_os\90_MASTER_INDEX
CANONICAL_ROOT_REBINDING_REPORT.md
WORKSPACE_ROOT_NORMALIZATION_PLAN.md
GIT_SUBMODULE_404_DIAGNOSTIC_REPORT.md
ROOT_CLASSIFICATION_REPORT.md
ROOT_CLEANUP_REPORT.md
ROOT_FINAL_STATE.md
PROJECT_DISCOVERY_REPORT.md
GIT_BOOTSTRAP_REPORT.md
```

Safe git/workspace checks:

```text
git rev-parse --show-toplevel
git rev-parse --git-dir
git status --short --branch
git remote -v
git ls-files --stage -- Polymarket-Adaptive-Quant-Engine-v.1
Test-Path for report artifacts and workspace settings
Get-ChildItem for safe folder/workspace inspection
```

## Current Git / Workspace Drift Signals

Canonical cognition repo:

```text
Path: C:\quant\Quant-Lifecycle-Intelligence-Engine
Git root: C:/quant/Quant-Lifecycle-Intelligence-Engine
Git dir: .git
Branch/status header: ## main...origin/main
Remote: https://github.com/PoohxzycChonlasit/Quant-Lifecycle-Intelligence-Engine.git
```

Observed state:

- Existing modified and untracked cognition files are present.
- New report files from Phase 22B are untracked.
- No git mutation was performed.

Protected runtime repo:

```text
Path: C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
Git root: C:/quant/Polymarket-Adaptive-Quant-Engine-v.1
Git dir: .git
Branch/status header: ## main...origin/main
Remote: https://github.com/PoohxzycChonlasit/Polymarket-Adaptive-Quant-Engine-v.1.git
```

Observed runtime state:

```text
?? repo_canonical_check_2026-05-19.md
```

Runtime tracked files were not modified.

Legacy/container root:

```text
Path: C:\quant
Git root: C:/quant
Git dir: .git
Branch/status header: ## main
Remote: https://github.com/PoohxzycChonlasit/Quant-Lifecycle-Intelligence-Engine.git
```

Observed state:

- Many files appear deleted from the old root view.
- `Quant-Lifecycle-Intelligence-Engine/` appears as untracked from the old root view.
- This is a major SCM ambiguity source.

## Root / Path Reference Counts

Targeted search counts:

```text
C:\quant\Quant-Lifecycle-Intelligence-Engine        2 files
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1      17 files
C:\Users\POOHXYZ\Desktop\quant                      7 files
F:\Projects\PPPPP_pro_trade                         4 files
E:\Projects\PPPPP_pro_trade                         4 files
C:\quant (all matches)                             43 files
```

Interpretation:

- Canonical-root references are present mostly in new Phase 22B planning/report files.
- Old `C:\quant` assumptions dominate active startup, governance, setup, and historical reports.
- Desktop, `F:`, and `E:` references appear mainly as older setup/recovery evidence and should be treated as historical unless an active instruction depends on them.

## Drift Risk Categories

### Risk 1: Active Startup Drift

Examples:

```text
shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md
shared_ai_bootstrap\SKILL.md
shared_ai_bootstrap\AGENT_STARTUP_PROTOCOL.md
shared_ai_bootstrap\SESSION_START_CHECKLIST.md
shared_ai_bootstrap\HERMES_STARTUP.md
shared_ai_bootstrap\OBSIDIAN_RETRIEVAL_PROTOCOL.md
```

Risk:

- Agents may keep treating `C:\quant` as the workspace root.
- Patches and reports can land in the wrong directory.
- Startup guidance conflicts with the canonical root decision.

Future cleanup priority: highest.

### Risk 2: Governance Boundary Drift

Examples:

```text
QUANT_RESEARCH_OS\GOVERNANCE\SAFETY_GOVERNANCE.md
reports\governance\AI_REPO_GOVERNANCE_RULES.md
reports\governance\REPOSITORY_BOUNDARY_POLICY.md
reports\governance\GOVERNANCE_HIERARCHY_MAP.md
```

Risk:

- Governance docs may preserve a model where `C:\quant` is the meta cognition repo.
- Runtime may be described as nested rather than a protected sibling.

Future cleanup priority: high.

### Risk 3: Hermes Path Anchor Drift

Active code anchor:

```text
hermes_research_worker\hermes_paths.py
```

Observed old assumption:

```text
ROOT = Path(r"C:\quant")
```

Risk:

- Hermes path checks may bind to old container-root assumptions.
- Future dry-runs could report misleading path health.

Future cleanup priority: high, but should be isolated to a Hermes path phase.

### Risk 4: Duplicate Report Artifacts Under Old Root

Known duplicates:

```text
C:\quant\CANONICAL_ROOT_REBINDING_REPORT.md
C:\quant\WORKSPACE_ROOT_NORMALIZATION_PLAN.md
```

Canonical copies:

```text
C:\quant\Quant-Lifecycle-Intelligence-Engine\CANONICAL_ROOT_REBINDING_REPORT.md
C:\quant\Quant-Lifecycle-Intelligence-Engine\WORKSPACE_ROOT_NORMALIZATION_PLAN.md
```

Risk:

- Future agents may read stale/duplicate reports from the old root.
- Duplicate files can hide whether a report was created in the correct workspace.

Future cleanup priority: medium-high, after canonical copies are preserved.

### Risk 5: Patch Resolution Ambiguity

Cause:

- `apply_patch` previously resolved relative paths from `C:\quant`, creating duplicate artifacts outside the intended new root.

Risk:

- Future allowed-write phases may accidentally create files under the legacy container.

Future cleanup priority: high.

Prevention:

- Use explicit path prefixes such as `Quant-Lifecycle-Intelligence-Engine\FILE.md` when tool path resolution is anchored at `C:\quant`.
- Verify target existence immediately before and after writing.

### Risk 6: VS Code / SCM Ambiguity

Observed:

```text
C:\quant\.git exists.
C:\quant\Quant-Lifecycle-Intelligence-Engine\.git exists.
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\.git exists.
No .vscode directory found at C:\quant or canonical root.
No *.code-workspace file found under canonical root.
```

Risk:

- Opening `C:\quant` exposes multiple git roots and a disturbed old-root status.
- Opening the canonical root is cleaner but does not yet have a workspace file to enforce it.

Future cleanup priority: medium.

### Risk 7: Incomplete Runtime Gitlink / Submodule State

Observed:

```text
160000 fb88fe081d61b43a57b4410d9d1c109e703e1bb0 0 Polymarket-Adaptive-Quant-Engine-v.1
NO_GITMODULES
NESTED_GITLINK_PATH_ITEM_COUNT=0
NESTED_GITLINK_NO_DOTGIT
```

Risk:

- Git/submodule tools may report errors or broken submodule state.
- The empty nested gitlink path can be confused with the active runtime repo.

Future cleanup priority: high, but only in a dedicated git-normalization phase.

## Future Cleanup Plan

Do not execute this plan without explicit approval.

### Cleanup Phase A: Stabilize Instructions

Purpose:

- Stop new drift before touching historical artifacts.

Targets:

```text
shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md
shared_ai_bootstrap\SKILL.md
shared_ai_bootstrap\AGENT_STARTUP_PROTOCOL.md
shared_ai_bootstrap\SESSION_START_CHECKLIST.md
```

Actions:

- Update active root instructions to `C:\quant\Quant-Lifecycle-Intelligence-Engine`.
- Keep runtime sibling path protected.
- Add `C:\quant` as legacy/container warning.

### Cleanup Phase B: Normalize Current State Documents

Targets:

```text
obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md
obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md
QUANT_RESEARCH_OS\README.md
QUANT_RESEARCH_OS\GOVERNANCE\SAFETY_GOVERNANCE.md
```

Actions:

- Add current canonical root state.
- Keep historical source/evidence paths explicitly historical.
- Avoid changing replay, trading, or runtime claims.

### Cleanup Phase C: Hermes Path Rebinding Plan

Targets:

```text
hermes_research_worker\hermes_paths.py
hermes_research_worker\README.md
hermes_research_worker\ENVIRONMENT_SETUP_REPORT.md
```

Actions:

- Plan a Hermes-only path update.
- Verify path checks in dry-run only if later authorized.
- Do not run replay or trading jobs.

### Cleanup Phase D: Duplicate Artifact Cleanup Proposal

Targets:

```text
C:\quant\CANONICAL_ROOT_REBINDING_REPORT.md
C:\quant\WORKSPACE_ROOT_NORMALIZATION_PLAN.md
```

Actions:

- Compare with canonical copies.
- Produce an exact deletion proposal.
- Delete only after explicit operator approval.

### Cleanup Phase E: Gitlink Policy Decision

Options:

```text
Recommended: sibling runtime repo model, remove cognition gitlink in a controlled git phase.
Alternative: real submodule model, add .gitmodules and initialize intentionally.
```

Actions:

- Choose one policy.
- Create a narrow implementation plan.
- Avoid runtime code changes.

### Cleanup Phase F: VS Code Workspace Hygiene

Actions:

- Optional later creation of a canonical `.code-workspace` file.
- Include cognition root by default.
- Add runtime root only for explicit runtime audit sessions.
- Do not open `C:\quant` for normal cognition work.

## Future Implementation Ordering

Safest future order:

1. Approve canonical root language.
2. Update startup docs.
3. Update compact state/master index.
4. Update current governance docs.
5. Add path discipline note for future patches.
6. Create a Hermes path rebinding plan.
7. Resolve runtime gitlink policy.
8. Create duplicate artifact deletion proposal.
9. Optionally add VS Code workspace hygiene.
10. Verify both cognition and runtime git roots after every phase.

## Stop Conditions For Future Phases

Stop immediately if:

- Any command would touch runtime tracked files.
- Any command would run replay, live trading, paper trading, wallet, risk, or execution logic.
- A cleanup list includes directories instead of exact files.
- A git command would merge, reset, clean, commit, or push without explicit phase approval.
- A path cannot be proven to be under the intended root.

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

