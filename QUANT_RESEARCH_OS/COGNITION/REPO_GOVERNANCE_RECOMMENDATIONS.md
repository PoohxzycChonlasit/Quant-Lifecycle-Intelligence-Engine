# Repository Governance Recommendations

Generated: 2026-05-19
Scope: recommendations only
Workspace: `C:\quant`

## Purpose

Prepare repository governance for the collision boundary between the local Quant Cognition OS workspace and `origin/main` without merging, overwriting, staging, committing, or pushing.

## Current Boundary Finding

The repository is in a safe stopped state:

- `origin/main` exists and was fetched.
- Local `main` has no commits.
- Local workspace files are untracked.
- 153 local paths overlap remote-tracked paths.
- 31 overlapping paths differ by content.
- Git previously refused pull because untracked local files would be overwritten.
- No merge is active.

This means the next phase must be an operator-approved reconciliation phase, not an automatic merge.

## Canonical Repo Boundaries

Recommended governance repo contents:

- `QUANT_RESEARCH_OS/` as governance, doctrine, AI-runtime, cognition, and safety policy.
- `shared_ai_bootstrap/` as startup protocol and bounded agent workflow.
- `hermes_research_worker/` source code, docs, and requirements only.
- `obsidian_quant_research_os/` stable research notes, indexes, dashboards, skills, and operator notes.
- Root-level durable reports only when operator-approved.

Recommended non-governance or special-boundary contents:

- `Polymarket-Adaptive-Quant-Engine-v.1` should remain a separately governed source/runtime project boundary. The remote currently represents it as gitlink metadata, while the laptop has it as a local directory. Do not convert this automatically.
- `hermes_research_worker.venv/` must remain local only.
- `runtime/`, `logs/`, `tmp/`, caches, and replay/runtime outputs must remain local/generated unless a specific evidence artifact is approved and sanitized.

## Cognition vs Runtime Separation

Recommended rule:

- Cognition OS may store research memory, governance, skills, Hermes source, and evidence summaries.
- Cognition OS must not directly modify trading runtime, wallet, risk, strategy, execution, or replay logic.
- Runtime outputs may be referenced in research notes, but raw/generated runtime artifacts should not be committed by default.
- Any runtime-adjacent evidence promotion must remain manual, cited, and operator-approved.

Repository implication:

- Keep `Polymarket-Adaptive-Quant-Engine-v.1` as a separate project boundary or explicitly managed submodule/gitlink.
- Do not flatten the trading source tree into the governance repo without a separate operator-approved migration plan.

## Generated Artifact Policy

Recommended default policy:

- Do not version venvs, caches, pycache, pyc, logs, tmp, runtime reports, replay outputs, or UI workspace state.
- Do not version generated laptop setup reports unless the operator explicitly wants setup history in the repo.
- Version durable governance reports only when they document an approved phase and do not include secrets or volatile local state.

Review required for these local-only generated reports:

- `GIT_SYNC_REPORT.md`
- `HERMES_LAPTOP_SETUP_REPORT.md`
- `LAPTOP_EXISTENCE_CHECK_REPORT.md`
- `LAPTOP_SETUP_FINAL_REPORT.md`
- `MODEL_SETUP_REPORT.md`
- `OBSIDIAN_LAPTOP_SETUP_REPORT.md`
- `PATH_NORMALIZATION_REPORT.md`

Recommendation:

- Keep `GIT_COLLISION_INVENTORY.md` and `REPO_GOVERNANCE_RECOMMENDATIONS.md` local until the operator approves whether governance phase reports should be committed.

## AI Commit Policy

Recommended rules for AI-assisted commits:

- Never use `git add .`.
- Stage explicit file paths only.
- Do not commit `.venv`, pycache, pyc, logs, runtime, tmp, secrets, tokens, or Obsidian workspace UI state.
- Do not commit source runtime changes unless the task explicitly authorizes source changes and tests/checks are defined.
- Require a pre-commit inventory for files touching:
  - runtime
  - replay
  - wallet
  - risk
  - strategy
  - execution
  - `.env` or secret-like paths
- Include safety confirmation in every governance commit message or report.
- If a pull/merge reports collisions, stop and produce an inventory instead of resolving automatically.

Recommended next approved commit shape, only after operator review:

```powershell
git add GIT_COLLISION_INVENTORY.md REPO_GOVERNANCE_RECOMMENDATIONS.md
git commit -m "chore: document git collision inventory and repo governance"
```

Do not run this in Phase 19A.

## Obsidian Inclusion Policy

Recommended include:

- Stable Markdown notes under:
  - `00_DASHBOARD`
  - `01_FACTS`
  - `02_HYPOTHESES`
  - `03_NON_EDGE`
  - `04_REPLAY`
  - `08_AI_WORKFLOW`
  - `09_OPERATOR`
  - `11_EVIDENCE_PROMOTION`
  - `12_CONTRADICTIONS`
  - `13_SKILLS`
  - `90_MASTER_INDEX`
- `.gitkeep` files for intentionally empty folders.

Recommended exclude:

- `.obsidian/workspace*.json`
- `.obsidian/cache/`
- other personal UI state
- local plugin state unless explicitly approved

Current issue:

- `origin/main` tracks `obsidian_quant_research_os/.obsidian/workspace.json`.

Recommendation:

- In a later approved cleanup phase, remove tracked Obsidian workspace UI state from the repository index without deleting the local file:

```powershell
git rm --cached obsidian_quant_research_os/.obsidian/workspace.json
```

Do not run this in Phase 19A.

## .gitignore Recommendations

Current coverage is mostly good for:

- venv
- `.venv`
- pycache
- pyc
- logs
- runtime
- tmp
- root `.env`
- `*.secret`
- `*.key`
- current Obsidian `workspace.json`

Recommended future additions after operator approval:

```gitignore
cache/
**/cache/
obsidian_quant_research_os/.obsidian/cache/
obsidian_quant_research_os/.obsidian/workspace*.json
**/.obsidian/workspace*.json
```

Reason:

- `obsidian_quant_research_os/.obsidian/workspace-mobile.json` was not matched by current ignore rules.
- `obsidian_quant_research_os/.obsidian/cache/example` was not matched by current ignore rules.
- Generic `cache/` is not explicitly covered.

Do not modify `.gitignore` in Phase 19A unless the operator explicitly approves a follow-up.

## Collision Resolution Strategy For Later Phase

Recommended operator-approved sequence:

1. Decide source project boundary: gitlink/submodule vs local directory.
2. Decide whether generated setup reports are versioned or local-only.
3. Remove Obsidian workspace UI state from remote tracking in a safe approved commit.
4. Reconcile the 31 differing overlap files manually by category:
   - path normalization files
   - Hermes state/status files
   - governance docs
   - AI bootstrap startup docs
   - Obsidian research-memory notes
5. Only then perform a controlled merge or reset strategy selected by the operator.

## Stop Condition

Stop after inventory/report generation.

No merge, no force pull, no auto-resolution, no staging, no commit, and no push should occur before operator approval.

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Files overwritten: No
- Merge performed: No
- Secrets exposed: No
- Replay/trading runtime executed: No
