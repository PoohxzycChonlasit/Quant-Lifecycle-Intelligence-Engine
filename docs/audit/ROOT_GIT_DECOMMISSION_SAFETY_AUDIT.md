# Root Git Decommission Safety Audit

Audit date: 2026-06-04

Workspace inspected: `C:\quant`

Mode: read-only audit. This report is the only created artifact.

## Executive Summary

`C:\quant\.git` appears to be a legacy/accidental repository boundary that now conflicts with the canonical Quant Lifecycle repository at `C:\quant\Quant-Lifecycle-Intelligence-Engine\.git`.

Both repositories point to the same GitHub remote, but they are not equivalent. The root repo has 3 local commits not in its `origin/main`, and its `HEAD` object is not present in the canonical QLIE repository object database. Most root repo content has been migrated into canonical QLIE, often under newer subdirectories, but the root git history itself should be preserved before removing `C:\quant\.git`.

Decommission verdict: `CONDITIONALLY_READY_WITH_BACKUP`

Do not delete `C:\quant\.git` until a root-history backup and operator review are complete.

## Required Outputs

| Output | Value |
|---|---|
| root_repo_status | `EXISTS / DIRTY / LEGACY_CONFLICT` |
| canonical_repo_status | `EXISTS / CLEAN_EXCEPT_AUDIT_REPORT / TRACKING_ORIGIN_MAIN` |
| root_unique_commit_count | `3` |
| root_unique_file_count | `1` |
| root_only_files | `obsidian_quant_research_os/.obsidian/graph.json` |
| preservation_required | `YES_HISTORY_BACKUP_REQUIRED` |
| decommission_readiness | `CONDITIONALLY_READY_WITH_BACKUP` |
| recommended_backup_method | `git bundle + copied root git metadata inventory + status/log snapshots` |
| recommended_fix_plan | `backup, verify, operator approve, then decommission root .git only` |

## Repository Identity

| Check | `C:\quant` root repo | Canonical QLIE repo |
|---|---|---|
| Git dir | `C:\quant\.git` | `C:\quant\Quant-Lifecycle-Intelligence-Engine\.git` |
| Branch | `main` | `main` |
| Remote | `https://github.com/PoohxzycChonlasit/Quant-Lifecycle-Intelligence-Engine.git` | `https://github.com/PoohxzycChonlasit/Quant-Lifecycle-Intelligence-Engine.git` |
| Upstream | none detected for local branch | `origin/main` |
| HEAD | `8d5de68` | `49945f7` |
| Remote-tracking state | root `origin/main = b967f52` | QLIE `origin/main = 49945f7` |
| `.gitmodules` | missing | missing |

remote_overlap: `YES`

canonical_repo: `C:\quant\Quant-Lifecycle-Intelligence-Engine`

## Root Commit History

Root git log:

| Commit | Subject | Notes |
|---|---|---|
| `8d5de68` | `Add foundational documents for AI workflow compliance and operational protocols` | Root-only local commit. Large migration/foundation payload. |
| `f2d69b0` | `feat: establish contradiction governance and research continuity foundation` | Root-only local commit. Governance/continuity docs. |
| `7b2628c` | `feat: establish cognition governance and repository boundary foundation` | Root-only local commit. Initial governance/root-boundary docs. |

Root `HEAD...origin/main` count: `3 local / 70 remote`.

Canonical QLIE `HEAD...origin/main` count: `0 local / 0 remote`.

Root `HEAD` is not present in the QLIE object database, so root history is not safely preserved inside the canonical repository.

## Root Working Tree Status

| Status class | Count | Meaning |
|---|---:|---|
| Deleted tracked files | 190 | Root repo expects old top-level files that are now absent from `C:\quant`. |
| Modified tracked entries | 1 | `Polymarket-Adaptive-Quant-Engine-v.1` gitlink changed relative to root index. |
| Untracked root entries | 5 | Current migrated workspace content is untracked by root repo. |

Untracked root entries:

- `CANONICAL_ROOT_REBINDING_REPORT.md`
- `Quant-Lifecycle-Intelligence-Engine/`
- `WORKSPACE_REBUILD_ASSESSMENT.md`
- `WORKSPACE_ROOT_NORMALIZATION_PLAN.md`
- `bin/hermes.bat`

Root repo also tracks `Polymarket-Adaptive-Quant-Engine-v.1` as gitlink mode `160000` but has no `.gitmodules`, making the root repository an unsafe superproject boundary.

## Tracked File Comparison

| Comparison | Count |
|---|---:|
| Root tracked paths | 191 |
| QLIE tracked paths | 1537 |
| Root-tracked paths not tracked by QLIE | 1 |
| QLIE-tracked paths not tracked by root | 1347 |

Root-only tracked path:

| Path | Root state | QLIE state | Preservation note |
|---|---|---|---|
| `obsidian_quant_research_os/.obsidian/graph.json` | tracked in root repo | file exists in QLIE working tree but is not tracked by QLIE | Preserve only if old Obsidian graph layout is needed. QLIE has a newer/different graph config. |

## Root Unique Commit Payload

Root `HEAD` changed 208 paths. At exact original paths, 18 are not present in the canonical QLIE working tree. Those 18 have same-name matches under QLIE subdirectories such as `reports/architecture`, `reports/contradiction`, `reports/git`, `reports/governance`, or `QUANT_RESEARCH_OS/COGNITION`.

Examples:

| Root commit path missing at original root | Canonical QLIE equivalent exists |
|---|---|
| `AI_REPO_GOVERNANCE_RULES.md` | `reports/governance/AI_REPO_GOVERNANCE_RULES.md` |
| `CANONICAL_REPO_ARCHITECTURE_OPTIONS.md` | `reports/architecture/CANONICAL_REPO_ARCHITECTURE_OPTIONS.md` |
| `CONTRADICTION_GOVERNANCE_POLICY.md` | `reports/contradiction/CONTRADICTION_GOVERNANCE_POLICY.md` |
| `GIT_COLLISION_INVENTORY.md` | `reports/git/GIT_COLLISION_INVENTORY.md` |
| `HERMES_RESEARCH_MEMORY_INDEX_LAYER.md` | `QUANT_RESEARCH_OS/COGNITION/HERMES_RESEARCH_MEMORY_INDEX_LAYER.md` |
| `OPERATOR_REVIEW_QUEUE_SPEC.md` | `QUANT_RESEARCH_OS/COGNITION/OPERATOR_REVIEW_QUEUE_SPEC.md` |

Conclusion: root commit content appears migrated or superseded, but root commit history itself is not preserved in canonical QLIE.

## Decommission Readiness

decommission_readiness: `CONDITIONALLY_READY_WITH_BACKUP`

Rationale:

- The root repo is not canonical.
- Keeping it creates high operational risk.
- Canonical QLIE and runtime nested repos resolve correctly when commands are run inside their folders.
- Root history has 3 unique commits not contained in QLIE.
- Root tracks runtime as a gitlink without `.gitmodules`.
- One root-only tracked file path exists.

This is not `READY` because history preservation has not been performed.

## Risks If Root Repo Remains

| Risk | Severity | Detail |
|---|---|---|
| Wrong git boundary | HIGH | Running git from `C:\quant` operates on stale root repo, not canonical QLIE. |
| False dirty state | HIGH | Root reports 190 deleted files and untracked canonical repo folder. |
| Accidental commit | HIGH | A commit from root could capture migration artifacts or stale state. |
| Runtime gitlink confusion | HIGH | Root tracks runtime as mode `160000` without `.gitmodules`. |
| Remote collision | HIGH | Root points to the same remote as QLIE but carries divergent local history. |
| Lost history if removed blindly | MEDIUM | Root-only 3 commits would be lost unless bundled/copied first. |

## Recommended Backup Method

Recommended but not executed:

1. Create a root git bundle:
   - `git -C C:\quant bundle create C:\quant\root_git_decommission_backup.bundle --all`
2. Save root audit snapshots:
   - `git -C C:\quant log --oneline --decorate --stat --all`
   - `git -C C:\quant status --short --branch`
   - `git -C C:\quant ls-files -s`
   - `git -C C:\quant remote -v`
3. Optionally copy `C:\quant\.git` to a dated backup location after operator approval.
4. Verify bundle readability before any decommission action:
   - `git bundle verify C:\quant\root_git_decommission_backup.bundle`

## Recommended Fix Plan

Do not execute during this audit.

1. Confirm canonical repositories:
   - QLIE: `C:\quant\Quant-Lifecycle-Intelligence-Engine`
   - Runtime: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`
2. Preserve root history with a bundle and status/log snapshots.
3. Confirm no one needs the old root-tracked Obsidian graph layout.
4. Confirm root-only untracked files are either duplicated in QLIE or intentionally independent.
5. Operator approves decommission.
6. Only then remove or quarantine `C:\quant\.git`.
7. Re-run git boundary validation from:
   - `C:\quant`
   - `C:\quant\Quant-Lifecycle-Intelligence-Engine`
   - `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

## Safety Confirmation

- No `.git` directory was deleted.
- No files were moved.
- No files were modified except this requested report.
- No commit was made.
- No push was made.
- No reset or clean was run.
- No repair was attempted.
