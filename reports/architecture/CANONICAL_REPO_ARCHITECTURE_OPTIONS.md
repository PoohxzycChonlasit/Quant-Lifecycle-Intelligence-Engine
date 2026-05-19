# Canonical Repo Architecture Options

Generated: 2026-05-19
Scope: repository normalization planning only
Workspace: `C:\quant`

## Decision Context

Phase 19B found two real Git roots:

```text
C:\quant
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
```

The parent remote `origin/main` records:

```text
160000 commit fb88fe081d61b43a57b4410d9d1c109e703e1bb0  Polymarket-Adaptive-Quant-Engine-v.1
```

The nested source repo is also at:

```text
HEAD fb88fe081d61b43a57b4410d9d1c109e703e1bb0
origin https://github.com/PoohxzycChonlasit/Polymarket-Adaptive-Quant-Engine-v.1.git
```

This means the source project is a real standalone repo locally, and parent remote tracks that path as a gitlink/submodule-style entry.

## Option A: Monorepo Cognition OS

Description:

- Make `C:\quant` the single repository.
- Bring all cognition, Hermes, Obsidian, governance, bootstrap, and runtime source under one parent Git history.

Benefits:

- One repo to clone.
- One issue/PR/commit history.
- Simple top-level workspace for AI orchestration.

Risks:

- Blurs cognition/runtime boundaries.
- High risk of accidentally staging runtime, replay, wallet, risk, strategy, or execution changes.
- Conflicts with the current remote gitlink.
- Would require intentionally flattening or absorbing the nested source repo.
- Harder to keep generated runtime artifacts out.

Safety rating:

- Not recommended now.

Reason:

- The project has explicit safety boundaries separating cognition OS from trading runtime. Monorepo absorption would increase accidental runtime modification risk.

## Option B: Meta Repo + Subrepos

Description:

- Keep `C:\quant` as the parent/meta cognition repository.
- Keep `Polymarket-Adaptive-Quant-Engine-v.1` as a managed submodule/subrepo.
- Add or repair `.gitmodules` so the gitlink is explicit and reproducible.

Benefits:

- Preserves existing parent gitlink direction.
- Preserves runtime source as its own repository.
- Parent repo can point to an exact source commit without owning runtime files directly.
- Clearer clone/update model after `.gitmodules` is repaired.

Risks:

- Submodules require disciplined operator workflow.
- AI tools and VS Code may show multiple SCM roots.
- Incorrect submodule operations can confuse users.
- Current parent local repo has no commits and many untracked collisions, so normalization must be staged carefully.

Safety rating:

- Viable, but requires operator discipline.

Best fit when:

- The cognition repo should remember exactly which runtime source commit was observed or governed.
- The operator is comfortable with submodule workflows.

Required future actions, after approval:

1. Confirm source remote URL.
2. Add/repair `.gitmodules` for `Polymarket-Adaptive-Quant-Engine-v.1`.
3. Preserve local source repo at commit `fb88fe081d61b43a57b4410d9d1c109e703e1bb0`.
4. Do not stage source tree contents in parent.

Do not perform these in Phase 19B.

## Option C: Runtime Repo Separate From Cognition Repo

Description:

- Treat `Polymarket-Adaptive-Quant-Engine-v.1` as a separate standalone runtime/source repo.
- Treat `C:\quant` parent repo as the cognition OS repo only.
- Remove the source gitlink from the parent repo index in an approved future phase, or replace it with documentation pointing to the source repo.

Benefits:

- Strongest cognition/runtime separation.
- Reduces chance of parent repo commits touching runtime source.
- Matches explicit safety boundaries: no runtime, replay, wallet, risk, strategy, or execution modification from cognition workflow.
- Easier mental model for AI governance work.

Risks:

- Parent repo loses exact gitlink pin unless documented elsewhere.
- Requires a careful remote cleanup commit to remove existing gitlink without deleting local source files.
- Requires operator habit to open the correct repo for runtime work.

Safety rating:

- Recommended default.

Reason:

- The operator's workflow repeatedly distinguishes cognition/research governance from trading runtime authority. Separate runtime repo ownership supports that boundary.

Recommended future shape:

```text
C:\quant
|-- .git                         Quant-Lifecycle-Intelligence-Engine
|-- QUANT_RESEARCH_OS            parent repo
|-- shared_ai_bootstrap          parent repo
|-- hermes_research_worker       parent repo
|-- obsidian_quant_research_os   parent repo, minus UI state
`-- Polymarket-Adaptive-Quant-Engine-v.1
    `-- .git                     separate runtime/source repo
```

In this option, the parent repo should not track the source project as regular files. It may either:

- not track the path at all, or
- track a documentation pointer to the runtime repo and expected commit.

## Recommended Canonical Architecture

Recommendation:

- Prefer Option C unless the operator explicitly wants submodule discipline.

Why:

- It has the strongest safety boundary.
- It avoids flattening runtime code into the cognition repo.
- It matches the non-negotiable rules: no runtime authority, no replay logic changes, no wallet/risk/strategy/execution changes from cognition workflows.
- It still allows the parent cognition repo to document source commit references in governance reports.

Second-best:

- Option B if exact parent-pinned source revisions are more important than simplicity.

Avoid:

- Option A for now.

## Normalization Plan If Option C Is Approved Later

Do not run in Phase 19B. Future approved phase only:

1. Confirm parent and source remotes.
2. Confirm source repo is clean enough and backed up.
3. In parent repo, remove only the gitlink from the index without deleting local source files.
4. Add source repo pointer documentation if desired.
5. Remove tracked Obsidian UI state from parent index without deleting local UI files.
6. Reconcile parent untracked collisions by explicit path.
7. Commit only governance-approved parent files.

Important future command examples, not for Phase 19B:

```powershell
git rm --cached Polymarket-Adaptive-Quant-Engine-v.1
git rm --cached obsidian_quant_research_os/.obsidian/workspace.json
```

These commands must not be run without operator approval.

## Normalization Plan If Option B Is Approved Later

Do not run in Phase 19B. Future approved phase only:

1. Add or repair `.gitmodules`.
2. Ensure submodule URL is:
   `https://github.com/PoohxzycChonlasit/Polymarket-Adaptive-Quant-Engine-v.1.git`
3. Ensure gitlink commit remains:
   `fb88fe081d61b43a57b4410d9d1c109e703e1bb0`
4. Commit `.gitmodules` and gitlink metadata only.
5. Document submodule update workflow for operators and AI agents.

## Obsidian Policy Recommendation

Version:

- stable Markdown research notes
- governance indexes
- skill docs
- operator dashboards if they are intended as shared research memory

Do not version:

- `.obsidian/workspace*.json`
- `.obsidian/cache/`
- personal UI state
- generated local state unless explicitly approved

Current issue:

- Parent remote tracks `obsidian_quant_research_os/.obsidian/workspace.json`.

Recommended future cleanup:

- Remove it from tracking with `git rm --cached`, preserving the local file.

## AI Workflow Policy Recommendation

AI agents should:

- Treat `C:\quant` as cognition/meta workspace.
- Treat `Polymarket-Adaptive-Quant-Engine-v.1` as runtime/source boundary.
- Never use `git add .`.
- Stage explicit files only after operator approval.
- Run `git rev-parse --show-toplevel` before any Git operation.
- Stop if the Git top-level is not the intended repo.
- Never resolve parent/source topology automatically.

## Risk Analysis By Option

| Option | Runtime Safety | Git Simplicity | Current Topology Fit | Recommendation |
|---|---:|---:|---:|---|
| A: Monorepo cognition OS | Low | Medium | Poor | Avoid |
| B: Meta repo + subrepos | Medium | Low | Good | Viable with discipline |
| C: Runtime separate from cognition repo | High | Medium | Good after cleanup | Recommended |

## Operator Decision Needed

Before any merge or normalization, operator must choose:

1. Should the source project remain a parent-tracked submodule/gitlink?
2. Should the source project be separate from the cognition repo?
3. Should generated laptop setup reports be versioned or local-only?
4. Should Obsidian UI state be removed from parent tracking?

## Stop Condition

Stop after this report. Wait for operator approval before normalization, merge, pull, commit, push, staging, gitlink removal, `.gitmodules` repair, or repo restructuring.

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
