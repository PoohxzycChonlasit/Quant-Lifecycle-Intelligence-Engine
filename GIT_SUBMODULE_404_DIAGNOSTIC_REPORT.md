# Git Submodule / Gitlink 404 Diagnostic Report

Date: 2026-05-19
Workspace: `C:\quant`
Mode: Read-only diagnostics plus report generation

## Executive Summary

The parent repository contains a gitlink entry for:

```text
Polymarket-Adaptive-Quant-Engine-v.1
```

The gitlink points to runtime commit:

```text
fb88fe081d61b43a57b4410d9d1c109e703e1bb0
```

That commit exists on the runtime repository remote `refs/heads/main`.

The likely cause of the GitHub 404 click-through is not a missing runtime commit. The strongest finding is an incomplete submodule/gitlink state: the parent repository tracks the runtime path as a gitlink, but there is no `.gitmodules` file and no submodule URL mapping for that path.

GitHub needs valid submodule metadata to resolve a gitlink to the intended external repository. Without `.gitmodules`, the web UI may render the path as an unresolved or broken submodule link, producing a 404.

## 1. Parent Repo Topology

Path:

```text
C:\quant
```

Current branch:

```text
main
```

Parent remote:

```text
origin https://github.com/PoohxzycChonlasit/Quant-Lifecycle-Intelligence-Engine.git
```

Local parent HEAD:

```text
8d5de683d102e422924389d47c3c675827708f04
```

Local parent `origin/main`:

```text
d4b5780d3a05aabad919802efce88793c4210bc9
```

Remote advertised parent `refs/heads/main`:

```text
d4b5780d3a05aabad919802efce88793c4210bc9
```

Recent local parent commits:

```text
8d5de68 Add foundational documents for AI workflow compliance and operational protocols
f2d69b0 feat: establish contradiction governance and research continuity foundation
7b2628c feat: establish cognition governance and repository boundary foundation
```

Parent status summary:

```text
## main
 ? Polymarket-Adaptive-Quant-Engine-v.1
```

Interpretation:

- Parent repo is on `main`.
- Local parent branch is ahead of remote `main` by local commits.
- The protected runtime path appears as a tracked gitlink with nested-repo state shown in status.
- No fix was performed.

## 2. Runtime Repo Topology

Path:

```text
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
```

Current branch:

```text
main
```

Runtime remote:

```text
origin https://github.com/PoohxzycChonlasit/Polymarket-Adaptive-Quant-Engine-v.1.git
```

Runtime local HEAD:

```text
fb88fe081d61b43a57b4410d9d1c109e703e1bb0
```

Runtime remote advertised `refs/heads/main`:

```text
fb88fe081d61b43a57b4410d9d1c109e703e1bb0
```

Runtime branch tracking:

```text
main fb88fe0 [origin/main] feat: add overnight maturity check and stop-loss concentration diagnosis reports
```

Runtime recent commits:

```text
fb88fe0 feat: add overnight maturity check and stop-loss concentration diagnosis reports
4eac885 feat: add paired trade identity continuity instrumentation v1
0a81783 docs: Phase 6 — preserve runtime reports to git-tracked archive
a81a807 docs: organize session reports — Phase 2 + audit v1
69a8d5e Enhance orderbook diagnostics and error handling
```

Runtime working tree note:

```text
?? repo_canonical_check_2026-05-19.md
```

Interpretation:

- Runtime repo exists locally.
- Runtime repo has its own Git remote.
- Runtime HEAD is exactly the remote `main` tip advertised by GitHub.
- The gitlink SHA used by the parent exists on the runtime remote.
- Runtime tracked files were not modified by this diagnostic pass.

## 3. Gitlink / Submodule Status

Parent `.gitmodules`:

```text
NO_GITMODULES
```

Parent submodule config:

```text
NO_SUBMODULE_CONFIG
```

Parent `git submodule status` result:

```text
fatal: no submodule mapping found in .gitmodules for path 'Polymarket-Adaptive-Quant-Engine-v.1'
```

Parent `git ls-tree HEAD` entry:

```text
160000 commit fb88fe081d61b43a57b4410d9d1c109e703e1bb0 Polymarket-Adaptive-Quant-Engine-v.1
```

Parent `git ls-tree origin/main` entry:

```text
160000 commit fb88fe081d61b43a57b4410d9d1c109e703e1bb0 Polymarket-Adaptive-Quant-Engine-v.1
```

Interpretation:

- The parent repository is not tracking `Polymarket-Adaptive-Quant-Engine-v.1` as a normal folder.
- It is tracking it as a gitlink, mode `160000`.
- The gitlink points to a valid runtime commit.
- The parent lacks `.gitmodules`, so the gitlink is not a valid fully configured submodule from Git's perspective.
- This is a submodule metadata mismatch, not a runtime commit availability issue.

## 4. Remote Accessibility Findings

Parent remote advertised:

```text
d4b5780d3a05aabad919802efce88793c4210bc9 refs/heads/main
```

Runtime remote advertised:

```text
fb88fe081d61b43a57b4410d9d1c109e703e1bb0 refs/heads/main
```

Findings:

- The parent remote is accessible from this environment.
- The runtime remote is accessible from this environment.
- The runtime gitlink commit exists at the runtime remote `main`.
- If GitHub web click-through still shows 404, the likely reason is missing submodule metadata or browser/account access, not a missing runtime SHA.

Access caveat:

- `git ls-remote` succeeded locally. If GitHub browser access returns 404 for a logged-out or different account, the runtime repository may be private or inaccessible to that browser identity.

## 5. HEAD / SHA Comparison

| Item | SHA |
|---|---|
| Parent local HEAD | `8d5de683d102e422924389d47c3c675827708f04` |
| Parent remote `main` | `d4b5780d3a05aabad919802efce88793c4210bc9` |
| Parent gitlink target | `fb88fe081d61b43a57b4410d9d1c109e703e1bb0` |
| Runtime local HEAD | `fb88fe081d61b43a57b4410d9d1c109e703e1bb0` |
| Runtime remote `main` | `fb88fe081d61b43a57b4410d9d1c109e703e1bb0` |

Conclusion:

- Parent gitlink target equals runtime local HEAD.
- Parent gitlink target equals runtime remote `main`.
- Parent remote `main` is behind local parent HEAD, but its tracked gitlink still points to the same runtime SHA.
- The runtime commit is not missing from GitHub.

## 6. Root-Cause Determination

Most likely root cause:

```text
Parent repo has a gitlink for Polymarket-Adaptive-Quant-Engine-v.1 but no .gitmodules mapping.
```

Why this produces a GitHub 404:

- Git tracks submodules as gitlinks using mode `160000`.
- A gitlink stores only the target commit SHA, not the target repository URL.
- `.gitmodules` provides the path-to-URL mapping.
- The parent repo has the gitlink but not the mapping.
- GitHub cannot reliably resolve the click target, so the UI can show a broken link or 404.

Secondary possible cause:

```text
Runtime repository access may differ between local git credentials and browser GitHub account.
```

Evidence against missing-SHA hypothesis:

- Runtime remote `refs/heads/main` advertises the exact gitlink SHA.

Evidence against incorrect runtime remote URL hypothesis:

- Runtime local `origin` points to the expected repository name.
- `git ls-remote` against runtime `origin` succeeds.

## 7. Safest Recovery Options

Do not execute these until operator approval.

### Option A: Add Valid Submodule Metadata

Add `.gitmodules` in the parent repo with:

```ini
[submodule "Polymarket-Adaptive-Quant-Engine-v.1"]
	path = Polymarket-Adaptive-Quant-Engine-v.1
	url = https://github.com/PoohxzycChonlasit/Polymarket-Adaptive-Quant-Engine-v.1.git
```

Then validate with:

```text
git submodule status
git ls-tree HEAD -- Polymarket-Adaptive-Quant-Engine-v.1
```

Risk:

- Low if only `.gitmodules` is added and gitlink SHA is not changed.

### Option B: Repair Gitlink Reference Only If Needed

If future diagnostics show the parent gitlink SHA no longer matches the intended runtime commit, update the gitlink to the correct runtime commit.

Risk:

- Medium. Must avoid staging runtime repo contents.
- Requires exact-path staging only.

### Option C: Confirm Runtime Repo Visibility

Check GitHub web access to:

```text
https://github.com/PoohxzycChonlasit/Polymarket-Adaptive-Quant-Engine-v.1
```

If browser access returns 404 but `git ls-remote` works locally, confirm whether the browser account has access or whether the runtime repo is private.

Risk:

- None for read-only confirmation.

### Option D: Normalize Parent Local/Remote State Later

Parent local `main` is ahead of remote `main`. A later phase can decide whether to commit/push current governance and diagnostic docs after verifying the working tree.

Risk:

- Medium until broader parent repo changes are reviewed.
- Not needed to solve the missing `.gitmodules` mapping itself if the remote already contains the gitlink.

## Recommended Next Safe Phase

Create a fix plan only:

- Allowed target: `.gitmodules`
- Optional report: `GIT_SUBMODULE_RECOVERY_PLAN.md`
- No runtime code changes
- No gitlink SHA changes unless explicitly approved
- No push until staged diff is reviewed

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Push performed: No
- Force operations performed: No
- Files deleted: No
- Replay/trading runtime executed: No
