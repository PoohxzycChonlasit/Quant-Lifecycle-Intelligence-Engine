# Phase 19B Git Topology Discovery Report

Generated: 2026-05-19
Workspace: `C:\quant`
Mode: read-only topology discovery and reporting only

## Startup Discipline

Mandatory startup files read in order:

1. `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap\SKILL.md`
3. `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
5. `obsidian_quant_research_os\13_SKILLS\TASK_QUEUE_SKILL.md`

Selected skill: `TASK_QUEUE_SKILL.md`

Reason: no dedicated repository topology skill exists in `13_SKILLS`; this fallback skill supports advisory classification and next safe action selection.

## Commands Run

Read-only commands only:

```powershell
Get-ChildItem -Force
Get-ChildItem -Force -Recurse -Filter .git
git rev-parse --is-inside-work-tree
git rev-parse --show-toplevel
git rev-parse --git-dir
git rev-parse --git-common-dir
git remote -v
git status --short --ignored
git branch -vv
git submodule status
git ls-tree origin/main <path>
git ls-tree -r origin/main --name-only
git cat-file -t <gitlink-commit>
git merge-base --is-ancestor <gitlink-commit> HEAD
```

Git Bash comparison used:

```powershell
C:\ComfyUI\Git\bin\bash.exe -lc "cd /c/quant && pwd && git rev-parse --show-toplevel"
C:\ComfyUI\Git\bin\bash.exe -lc "cd /c/quant/Polymarket-Adaptive-Quant-Engine-v.1 && pwd && git rev-parse --show-toplevel"
```

No pull, merge, push, commit, stage, reset, force, delete, folder restructure, runtime command, or replay command was run.

## Actual Git Topology

Current filesystem root:

```text
C:\quant
|-- .git/                                      REAL GIT ROOT: cognition/meta workspace
|-- Polymarket-Adaptive-Quant-Engine-v.1/
|   `-- .git/                                  REAL GIT ROOT: trading/source project
|-- hermes_research_worker/                    child of C:\quant repo, no own .git
|-- obsidian_quant_research_os/                child of C:\quant repo, no own .git
|-- QUANT_RESEARCH_OS/                         child of C:\quant repo, no own .git
`-- shared_ai_bootstrap/                       child of C:\quant repo, no own .git
```

Detected `.git` directories:

```text
C:\quant\.git
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\.git
```

No `.git` directory or `.git` file was detected in:

```text
C:\quant\hermes_research_worker
C:\quant\obsidian_quant_research_os
C:\quant\QUANT_RESEARCH_OS
C:\quant\shared_ai_bootstrap
```

## Detected Git Roots

### Root: `C:\quant`

```text
is-inside-work-tree: true
show-toplevel: C:/quant
git-dir: .git
common-dir: .git
remote origin: https://github.com/PoohxzycChonlasit/Quant-Lifecycle-Intelligence-Engine.git
branch: main
HEAD commit: none
```

Status summary:

```text
local main has no commits
many local paths are untracked
ignored: hermes_research_worker.venv/
ignored: hermes_research_worker/__pycache__/
ignored: obsidian_quant_research_os/.obsidian/workspace.json
```

### Nested Root: `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

```text
is-inside-work-tree: true
show-toplevel: C:/quant/Polymarket-Adaptive-Quant-Engine-v.1
git-dir: .git
common-dir: .git
remote origin: https://github.com/PoohxzycChonlasit/Polymarket-Adaptive-Quant-Engine-v.1.git
branch: main
HEAD: fb88fe081d61b43a57b4410d9d1c109e703e1bb0
```

Recent source commits:

```text
fb88fe0 feat: add overnight maturity check and stop-loss concentration diagnosis reports
4eac885 feat: add paired trade identity continuity instrumentation v1
0a81783 docs: Phase 6 - preserve runtime reports to git-tracked archive
a81a807 docs: organize session reports - Phase 2 + audit v1
69a8d5e Enhance orderbook diagnostics and error handling
```

Status summary:

```text
ignored: .claude/
ignored: .env
ignored: .pytest_cache/
ignored: __pycache__/
ignored: logs/
ignored: runtime/
```

No source runtime file changes were detected through the parent repo diff check.

## Nested Repo Map

```text
C:\quant
|-- owner: Quant-Lifecycle-Intelligence-Engine
|-- role: parent cognition/meta workspace
|-- state: initialized locally, remote fetched, no local commits
|
`-- Polymarket-Adaptive-Quant-Engine-v.1
    |-- owner: Polymarket-Adaptive-Quant-Engine-v.1
    |-- role: trading/source runtime project
    |-- state: standalone nested repo
    `-- HEAD matches parent remote gitlink commit
```

Hermes, Obsidian, governance, and bootstrap are not standalone Git roots. From inside those directories, Git resolves upward to `C:\quant`.

## Submodule / Gitlink Ambiguity

`origin/main` records the source project path as a gitlink:

```text
160000 commit fb88fe081d61b43a57b4410d9d1c109e703e1bb0  Polymarket-Adaptive-Quant-Engine-v.1
```

Local source project `HEAD`:

```text
fb88fe081d61b43a57b4410d9d1c109e703e1bb0
```

Finding:

- The remote gitlink commit equals the nested source repo's current `HEAD`.
- The parent remote has gitlink/submodule-style tracking for the source project path.
- No local `.gitmodules` file exists at `C:\quant\.gitmodules`.
- `git submodule status` at both root and source exited successfully but produced no listed submodules.

Interpretation:

- The topology is gitlink-like but incomplete from a conventional submodule-management perspective because no `.gitmodules` metadata was found locally.
- This is a repository governance risk, not a runtime issue.
- Do not normalize this automatically.

## Shell / Path Ambiguity Check

### PowerShell

From `C:\quant`:

```text
git rev-parse --show-toplevel => C:/quant
```

From `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`:

```text
git rev-parse --show-toplevel => C:/quant/Polymarket-Adaptive-Quant-Engine-v.1
```

### Git Bash

Available Git Bash path:

```text
C:\ComfyUI\Git\bin\bash.exe
C:\ComfyUI\Git\usr\bin\bash.exe
```

From `/c/quant`:

```text
pwd => /c/quant
git rev-parse --show-toplevel => C:/quant
```

From `/c/quant/Polymarket-Adaptive-Quant-Engine-v.1`:

```text
pwd => /c/quant/Polymarket-Adaptive-Quant-Engine-v.1
git rev-parse --show-toplevel => C:/quant/Polymarket-Adaptive-Quant-Engine-v.1
```

### VS Code SCM Detection

Direct VS Code SCM pane state is not queryable from this shell-only phase.

Facts available:

- `code.cmd` is installed at `C:\Users\poh_2\AppData\Local\Programs\Microsoft VS Code\bin\code.cmd`.
- No `*.code-workspace` file was found under `C:\quant`.
- Actual `.git` roots exist at both `C:\quant` and `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`.

Inference:

- If VS Code opens `C:\quant`, SCM may detect both the parent repo and the nested source repo depending on repository auto-detection settings.
- If VS Code opens only `Polymarket-Adaptive-Quant-Engine-v.1`, SCM should detect the source project repo.
- Shell detection is unambiguous and should be treated as canonical for Phase 19B.

## Canonical Repo Candidates

### `C:\quant`

Candidate role:

- Parent cognition/meta workspace.

Owns well:

- `QUANT_RESEARCH_OS`
- `shared_ai_bootstrap`
- `hermes_research_worker`
- `obsidian_quant_research_os` stable research notes
- root governance reports, if approved

Risks:

- Currently has no local commits.
- Contains a nested standalone source repo.
- Remote tracks source path as gitlink.
- Remote tracks Obsidian `.obsidian/workspace.json`.

### `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1`

Candidate role:

- Runtime/source/trading project repo.

Owns well:

- Trading source code.
- Runtime/replay code.
- Project tests.
- Its own source-project governance and runtime-specific ignored artifacts.

Risks:

- Nested inside parent workspace.
- Parent remote gitlink creates potential submodule expectations.
- Must not be flattened into cognition repo without operator-approved migration.

### `C:\quant\hermes_research_worker`

Candidate role:

- Component owned by parent cognition repo.

Current Git behavior:

- No `.git`.
- Resolves to `C:\quant`.

Risks:

- Has venv beside it at `C:\quant\hermes_research_worker.venv`; venv is ignored and must stay out of repo.

### `C:\quant\obsidian_quant_research_os`

Candidate role:

- Research memory/vault content owned by parent cognition repo.

Current Git behavior:

- No `.git`.
- Resolves to `C:\quant`.

Risks:

- `.obsidian/workspace.json` is tracked in remote and ignored locally.
- UI state should be removed from version control in a later approved phase.

### `C:\quant\QUANT_RESEARCH_OS`

Candidate role:

- Governance layer owned by parent cognition repo.

Current Git behavior:

- No `.git`.
- Resolves to `C:\quant`.

Risks:

- Some governance files differ locally from remote due to path normalization and need manual review.

### `C:\quant\shared_ai_bootstrap`

Candidate role:

- AI startup/protocol layer owned by parent cognition repo.

Current Git behavior:

- No `.git`.
- Resolves to `C:\quant`.

Risks:

- Startup/protocol files differ locally from remote; changes affect agent behavior and require manual review.

## Dangerous Topology Patterns Detected

Detected:

- Parent-child Git roots: `C:\quant` contains nested repo `Polymarket-Adaptive-Quant-Engine-v.1`.
- Remote gitlink at `Polymarket-Adaptive-Quant-Engine-v.1`.
- No local `.gitmodules` metadata found for that gitlink.
- Local root repo has no commits while remote has history.
- Large local untracked collision boundary remains.
- VS Code may show multiple SCM repositories if opened at `C:\quant`.
- Remote tracks Obsidian UI-state files under `.obsidian`.

Not detected:

- No standalone Git root under Hermes.
- No standalone Git root under Obsidian.
- No standalone Git root under `QUANT_RESEARCH_OS`.
- No standalone Git root under `shared_ai_bootstrap`.
- No duplicate `.git` directories beyond the intentional/actual parent and source roots.
- No active merge state.
- No source runtime tracked diff from parent inspection.

## Actual Current Structure

```text
Option-like current state: hybrid meta repo + nested runtime repo

C:\quant                      parent Git repo initialized locally
|-- cognition/governance      parent-owned in remote
|-- Hermes                    parent-owned in remote
|-- Obsidian vault            parent-owned in remote, with UI-state contamination
`-- source project            nested standalone Git repo; parent remote has gitlink
```

## Recommended Future Structure

Recommended direction for safety:

```text
C:\quant                                  workspace folder, not necessarily the only repo
|-- Quant-Lifecycle-Intelligence-Engine   parent/meta cognition repo
|   |-- QUANT_RESEARCH_OS
|   |-- shared_ai_bootstrap
|   |-- hermes_research_worker
|   `-- obsidian_quant_research_os
|
`-- Polymarket-Adaptive-Quant-Engine-v.1  separate runtime/source repo or managed submodule
```

Because the current remote already uses a gitlink at `Polymarket-Adaptive-Quant-Engine-v.1`, the least surprising future topology is either:

- keep it as a proper submodule with `.gitmodules`, or
- keep runtime repo separate and remove/replace the gitlink in the cognition repo after operator approval.

## Unsafe Structures

Avoid:

- Flattening the trading source repo into the cognition repo.
- Removing nested `.git` directories without an approved migration plan.
- Force-pulling parent repo over local untracked files.
- Converting source project ownership implicitly during a merge.
- Tracking Obsidian workspace UI state.
- Tracking venv/runtime/log/tmp/cache artifacts.

## Safest Normalization Path

Recommended next phase should be operator-approved and non-destructive:

1. Decide whether `Polymarket-Adaptive-Quant-Engine-v.1` is a proper submodule or a separate sibling/runtime repo.
2. If submodule: add/repair `.gitmodules` in the parent repo in a controlled commit.
3. If separate runtime repo: remove parent gitlink from index in a controlled commit without deleting local files.
4. Remove Obsidian UI state from remote tracking using `git rm --cached`, not file deletion.
5. Reconcile parent repo untracked collisions by explicit path, never `git add .`.
6. Only after topology is normalized, decide merge strategy for parent cognition repo.

Do not perform any of these in Phase 19B.

## Risk Analysis

High risk:

- Parent remote gitlink vs local standalone source directory.
- No `.gitmodules` despite gitlink behavior.
- Parent local repo has no commits but remote has history and many local untracked collisions.

Medium risk:

- Obsidian UI-state tracked remotely.
- VS Code may present multiple SCM roots and make accidental staging easier.
- AI bootstrap and governance files differ locally from remote.

Low risk:

- Hermes/Obsidian/governance/bootstrap are not detached standalone repos.
- Source gitlink commit matches nested source `HEAD`.
- No active merge state.

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Files overwritten: No
- Merge performed: No
- Commit performed: No
- Push performed: No
- Secrets exposed: No
- Replay/trading runtime executed: No
