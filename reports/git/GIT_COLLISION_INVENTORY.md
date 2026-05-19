# Phase 19A Git Collision Inventory

Generated: 2026-05-19
Workspace: `C:\quant`
Mode: inventory/report only

## Startup Discipline

Mandatory startup files read in order:

1. `shared_ai_bootstrap\START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap\SKILL.md`
3. `obsidian_quant_research_os\90_MASTER_INDEX\QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os\90_MASTER_INDEX\MASTER_QUANT_OS_INDEX.md`
5. `obsidian_quant_research_os\13_SKILLS\TASK_QUEUE_SKILL.md`

Selected skill: `TASK_QUEUE_SKILL.md`

Reason: no dedicated repository governance skill was present; fallback task orchestration skill applies to safe advisory task classification and next operator action.

## Commands Run

Read-only Git inspection only:

```powershell
git status --short --ignored
git fetch origin
git ls-tree -r origin/main --name-only
git status --porcelain=v1 -uall --ignored
git rev-parse -q --verify MERGE_HEAD
git check-ignore -v <sample paths>
```

No merge, pull, add, commit, push, reset, delete, runtime command, or replay command was run.

## Current Git State

- Local branch: `main`
- Local commits: none
- Remote: `origin/main` fetched successfully
- Merge state: no `MERGE_HEAD`
- Working tree state: large untracked local workspace overlapping remote-tracked files

Top-level status:

```text
?? .gitignore
?? GIT_BOOTSTRAP_REPORT.md
?? GIT_SYNC_REPORT.md
?? HERMES_LAPTOP_SETUP_REPORT.md
?? LAPTOP_EXISTENCE_CHECK_REPORT.md
?? LAPTOP_SETUP_FINAL_REPORT.md
?? MODEL_SETUP_REPORT.md
?? OBSIDIAN_LAPTOP_SETUP_REPORT.md
?? PATH_NORMALIZATION_REPORT.md
?? PROJECT_DISCOVERY_REPORT.md
?? Polymarket-Adaptive-Quant-Engine-v.1/
?? QUANT_RESEARCH_OS/
?? README.md
?? hermes_research_worker/
?? obsidian_quant_research_os/
?? shared_ai_bootstrap/
!! hermes_research_worker.venv/
!! hermes_research_worker/__pycache__/
!! obsidian_quant_research_os/.obsidian/workspace.json
```

## Remote Structure

`origin/main` top-level entries:

```text
.gitignore
GIT_BOOTSTRAP_REPORT.md
PROJECT_DISCOVERY_REPORT.md
Polymarket-Adaptive-Quant-Engine-v.1
QUANT_RESEARCH_OS
README.md
hermes_research_worker
obsidian_quant_research_os
shared_ai_bootstrap
```

Important remote object:

```text
160000 commit fb88fe081d61b43a57b4410d9d1c109e703e1bb0  Polymarket-Adaptive-Quant-Engine-v.1
```

Interpretation: remote tracks `Polymarket-Adaptive-Quant-Engine-v.1` as a gitlink/submodule-like entry, while this laptop has a local directory at that path.

## Collision Summary

- Remote entries: 155
- Local untracked, non-ignored entries: 161
- Local/remote path overlaps: 153
- Identical overlaps by blob hash: 122
- Different overlaps by blob hash: 31
- Local-only entries: 8
- Remote-only absent entries by path: 0

Safe stop condition:

- A merge or pull would collide with local untracked files.
- No auto-resolution should be attempted in Phase 19A.

## KEEP_VERSIONED

Recommended versioned path families, subject to operator approval before any commit:

- `QUANT_RESEARCH_OS/AI_RUNTIME/*.md`
- `QUANT_RESEARCH_OS/COGNITION/*.md`
- `QUANT_RESEARCH_OS/GOVERNANCE/*.md`
- `QUANT_RESEARCH_OS/MASTER_QUANT_OS_INDEX.md`
- `QUANT_RESEARCH_OS/README.md`
- `hermes_research_worker/*.py`
- `hermes_research_worker/docs/*.md`
- `hermes_research_worker/requirements.txt`
- `shared_ai_bootstrap/*.md`
- stable Obsidian research notes, indexes, dashboards, and skill docs that are not UI state

## IGNORE

Paths that should remain ignored:

- `hermes_research_worker.venv/`
- `**/.venv/`
- `**/__pycache__/`
- `**/**pycache**/`
- `**/*.pyc`
- `*.pyc`
- `logs/`
- `runtime/`
- `tmp/`
- `.env`
- `*.secret`
- `*.key`
- Obsidian workspace UI state: `.obsidian/workspace*.json`
- generated replay/runtime outputs under runtime/report/log directories

Observed ignored paths:

- `hermes_research_worker.venv/`
- `hermes_research_worker/__pycache__/`
- `obsidian_quant_research_os/.obsidian/workspace.json`

## LOCAL_ONLY

Local non-ignored paths not present in `origin/main` by exact path:

```text
GIT_SYNC_REPORT.md
HERMES_LAPTOP_SETUP_REPORT.md
LAPTOP_EXISTENCE_CHECK_REPORT.md
LAPTOP_SETUP_FINAL_REPORT.md
MODEL_SETUP_REPORT.md
OBSIDIAN_LAPTOP_SETUP_REPORT.md
PATH_NORMALIZATION_REPORT.md
Polymarket-Adaptive-Quant-Engine-v.1/
```

Classification:

- The laptop setup reports are generated setup artifacts: `REVIEW_REQUIRED` before versioning.
- `Polymarket-Adaptive-Quant-Engine-v.1/` is especially important: local directory vs remote gitlink requires operator decision before any merge.

## REMOTE_ONLY

No `origin/main` paths were absent locally by exact path in the non-submodule comparison.

Special case:

- `Polymarket-Adaptive-Quant-Engine-v.1` is remote gitlink metadata, not a normal local file tree. This is `REVIEW_REQUIRED`.

## REVIEW_REQUIRED

Overlapping paths with different local content vs `origin/main`:

```text
.gitignore
QUANT_RESEARCH_OS/GOVERNANCE/SAFETY_GOVERNANCE.md
QUANT_RESEARCH_OS/MASTER_QUANT_OS_INDEX.md
QUANT_RESEARCH_OS/PHASE_3_REPORT.md
QUANT_RESEARCH_OS/README.md
hermes_research_worker/ENVIRONMENT_SETUP_REPORT.md
hermes_research_worker/PHASE_4_REPORT.md
hermes_research_worker/PHASE_6_REPORT.md
hermes_research_worker/README.md
hermes_research_worker/hermes_paths.py
obsidian_quant_research_os/00_DASHBOARD/RESEARCH_STATE.md
obsidian_quant_research_os/01_FACTS/FACTS.md
obsidian_quant_research_os/04_REPLAY/REPLAY_COMMAND_PLAN.md
obsidian_quant_research_os/04_REPLAY/REPLAY_RESULT_INTAKE.md
obsidian_quant_research_os/09_OPERATOR/NEXT_REPLAY_ACTION.md
obsidian_quant_research_os/09_OPERATOR/REPLAY_APPROVAL_DASHBOARD.md
obsidian_quant_research_os/09_OPERATOR/REPLAY_PLAN_REVIEW_QUEUE.md
obsidian_quant_research_os/09_OPERATOR/REPLAY_PLAN_RISK_REVIEW.md
obsidian_quant_research_os/09_OPERATOR/RESEARCH_TASK_QUEUE.md
obsidian_quant_research_os/13_SKILLS/SKILL_ROUTER_STATUS.md
obsidian_quant_research_os/13_SKILLS/SKILL_USAGE_AUDIT.md
obsidian_quant_research_os/90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md
obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md
shared_ai_bootstrap/AGENT_SCOPE_RULES.md
shared_ai_bootstrap/AGENT_STARTUP_PROTOCOL.md
shared_ai_bootstrap/HERMES_STARTUP.md
shared_ai_bootstrap/OBSIDIAN_RETRIEVAL_PROTOCOL.md
shared_ai_bootstrap/PHASE_1_REPORT.md
shared_ai_bootstrap/SESSION_START_CHECKLIST.md
shared_ai_bootstrap/SKILL.md
shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md
```

Primary reason suspected from prior setup work: path normalization from old roots to `C:\quant`, Hermes state/status updates, and local ignore hardening.

Do not auto-resolve these. Operator review is required.

## GENERATED_RUNTIME

Generated/runtime artifact risk patterns:

- `.venv` / venv directories
- `__pycache__`
- `*.pyc`
- `runtime/`
- `logs/`
- `tmp/`
- replay result files under runtime/report directories
- Obsidian UI state under `.obsidian/workspace*.json`

Detected in local ignored state:

- `hermes_research_worker.venv/`
- `hermes_research_worker/__pycache__/`
- `obsidian_quant_research_os/.obsidian/workspace.json`

Detected in remote tracked state:

```text
obsidian_quant_research_os/.obsidian/workspace.json
```

No remote-tracked `.venv`, `__pycache__`, `*.pyc`, `runtime/`, `logs/`, or `tmp/` entries were detected by the danger-pattern check.

## GOVERNANCE_CRITICAL

Governance-critical path families:

- `QUANT_RESEARCH_OS/GOVERNANCE/*`
- `QUANT_RESEARCH_OS/AI_RUNTIME/*`
- `QUANT_RESEARCH_OS/COGNITION/*`
- `QUANT_RESEARCH_OS/MASTER_QUANT_OS_INDEX.md`
- `shared_ai_bootstrap/AGENT_STARTUP_PROTOCOL.md`
- `shared_ai_bootstrap/CONTEXT_BUDGET_RULES.md`
- `shared_ai_bootstrap/SKILL_ROUTING_PROTOCOL.md`
- `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`

Collision state:

- Some governance-critical files differ locally from remote and require review before merge.

## RESEARCH_MEMORY

Research-memory path families:

- `obsidian_quant_research_os/00_DASHBOARD/*`
- `obsidian_quant_research_os/01_FACTS/*`
- `obsidian_quant_research_os/02_HYPOTHESES/*`
- `obsidian_quant_research_os/03_NON_EDGE/*`
- `obsidian_quant_research_os/04_REPLAY/*`
- `obsidian_quant_research_os/09_OPERATOR/*`
- `obsidian_quant_research_os/11_EVIDENCE_PROMOTION/*`
- `obsidian_quant_research_os/12_CONTRADICTIONS/*`
- `obsidian_quant_research_os/90_MASTER_INDEX/*`

Collision state:

- Several research-memory files differ locally from remote.
- Differences must not be treated as truth promotion.
- Replay notes remain research memory only and do not authorize replay execution.

## AI_BOOTSTRAP

AI bootstrap path family:

- `shared_ai_bootstrap/*.md`

Collision state:

- Several startup/protocol files differ locally from remote.
- These are governance-critical for agent behavior and require manual review.

## Dangerous Repo Contamination Risks

Detected risks:

- Remote tracks `obsidian_quant_research_os/.obsidian/workspace.json`.
- Local venv is present but ignored: `hermes_research_worker.venv/`.
- Local Python cache is present but ignored: `hermes_research_worker/__pycache__/`.
- Local source project exists as a directory while remote records a gitlink at the same path.
- Generated laptop setup reports are local-only and need an explicit policy before versioning.

No detected remote contamination:

- No remote `.venv`.
- No remote `runtime/`.
- No remote `logs/`.
- No remote `tmp/`.
- No remote `__pycache__`.
- No remote `*.pyc`.

## .gitignore Verification

Covered in current local `.gitignore`:

```text
hermes_research_worker.venv/
**/.venv/
**/__pycache__/
**/**pycache**/
**/*.pyc
*.pyc
logs/
runtime/
tmp/
obsidian_quant_research_os/.obsidian/workspace.json
.env
*.secret
*.key
```

Sample coverage verified:

- `Polymarket-Adaptive-Quant-Engine-v.1/runtime/reports/example.json`
- `Polymarket-Adaptive-Quant-Engine-v.1/runtime/replay_results/example.jsonl`
- `Polymarket-Adaptive-Quant-Engine-v.1/logs/example.log`
- `Polymarket-Adaptive-Quant-Engine-v.1/tmp/example.tmp`
- `secret.secret`
- `key.key`
- `.env`
- `x.pyc`
- `a/.venv/pyvenv.cfg`
- `a/__pycache__/x.pyc`
- `obsidian_quant_research_os/.obsidian/workspace.json`

Gaps found:

- `obsidian_quant_research_os/.obsidian/workspace-mobile.json` was not matched by the current ignore rules.
- `obsidian_quant_research_os/.obsidian/cache/example` was not matched by the current ignore rules.
- Generic `cache/` is not explicitly covered.

No `.gitignore` change was made in Phase 19A because this phase is inventory/report only.

## Files Created

- `C:\quant\GIT_COLLISION_INVENTORY.md`
- `C:\quant\REPO_GOVERNANCE_RECOMMENDATIONS.md`

## Files Modified

- `C:\quant\GIT_COLLISION_INVENTORY.md`
- `C:\quant\REPO_GOVERNANCE_RECOMMENDATIONS.md`

No runtime, replay, trading, wallet, risk, strategy, or execution files were modified.

## Next Safe Action

Operator should review:

1. Whether `Polymarket-Adaptive-Quant-Engine-v.1` should remain a gitlink/submodule in the governance repo or be handled outside this repo.
2. Whether remote-tracked Obsidian UI state should be removed from version control in a later approved phase.
3. Which of the 31 differing overlap files should keep local version, remote version, or be manually reconciled.
4. Whether generated laptop setup reports should be versioned or kept local.

Stop here. Wait for operator approval before any merge, add, commit, push, or conflict resolution.

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Files overwritten: No
- Merge performed: No
- Secrets exposed: No
- Replay/trading runtime executed: No
