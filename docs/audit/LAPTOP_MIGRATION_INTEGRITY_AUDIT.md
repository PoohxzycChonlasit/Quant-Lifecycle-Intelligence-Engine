# Laptop Migration Integrity Audit

Audit date: 2026-06-04

Mode: read-only audit. This report is the only created artifact.

Workspace inspected: `C:\quant`

## Executive Summary

The laptop migration is mostly usable for the two active project repos, but the workspace root has serious topology drift. `C:\quant` itself is a git repository pointing at the Quant Lifecycle remote, while `C:\quant\Quant-Lifecycle-Intelligence-Engine` is also a git repository for the same remote. This creates a nested/duplicate git boundary risk and makes root-level `git status` look severely broken even though the active QLIE repo is clean.

The active Hermes and Obsidian assets are not top-level folders at `C:\quant`; they exist inside `C:\quant\Quant-Lifecycle-Intelligence-Engine`. Runtime source exists at the expected top-level path. Python and active venv interpreters are healthy, but stale path references and an old broken runtime venv backup remain.

Overall migration status: `USABLE_WITH_BLOCKERS`

MIGRATION_SCORE: `78 / 100`

## Blockers

1. `C:\quant` is a git repo with the same remote as QLIE and a very dirty status.
2. Expected top-level paths `C:\quant\obsidian_quant_research_os` and `C:\quant\hermes_research_worker` are missing; active copies are nested inside QLIE.
3. Runtime repo contains untracked `.venv_broken_POOHXYZ_migration_backup/`.
4. Historical path references remain for `C:\Users\POOHXYZ`, `C:\quant\obsidian_quant_research_os`, `E:\`, and `F:\`.

## Warnings

- `C:\quant\Quant-Lifecycle-Intelligence-Engine\Polymarket-Adaptive-Quant-Engine-v.1` exists as an empty nested runtime-named folder. It is not a git repo, but it is a stale-copy candidate.
- `C:\quant\Quant-Lifecycle-Intelligence-Engine\hermes_research_worker.venv\pyvenv.cfg` launches correctly, but its creation command still records `C:\quant\hermes_research_worker.venv`.
- `E:\` and `F:\` are referenced in docs, but neither drive is currently mounted.
- Several old setup/recovery docs reference old roots. Current code path constants appear correct.

## Workspace Topology

| Path | Status | Notes |
|---|---|---|
| `C:\quant` | EXISTS | Also a git repo; likely legacy/stale root boundary. |
| `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1` | EXISTS | Active runtime repo. |
| `C:\quant\Quant-Lifecycle-Intelligence-Engine` | EXISTS | Active QLIE repo. |
| `C:\quant\obsidian_quant_research_os` | MISSING | Active vault is nested under QLIE. |
| `C:\quant\hermes_research_worker` | MISSING | Active Hermes worker is nested under QLIE. |
| `C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os` | EXISTS | Active Obsidian vault. |
| `C:\quant\Quant-Lifecycle-Intelligence-Engine\hermes_research_worker` | EXISTS | Active Hermes worker. |
| `C:\quant\Quant-Lifecycle-Intelligence-Engine\Polymarket-Adaptive-Quant-Engine-v.1` | EXISTS_EMPTY | Empty nested runtime-named folder. |

workspace_status: `USABLE_WITH_TOPOLOGY_DRIFT`

duplicate_repo_count: `1`

nested_repo_count: `2`

stale_copy_candidates: `1`

## Git Integrity

| Repo | Branch | Remote | Upstream | Status |
|---|---|---|---|---|
| `C:\quant` | `main` | `origin -> Quant-Lifecycle-Intelligence-Engine.git` | none detected | Dirty: many deleted tracked files, modified `Polymarket-Adaptive-Quant-Engine-v.1`, untracked `Quant-Lifecycle-Intelligence-Engine/`, `bin/`, and root reports. |
| `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1` | `main` | `origin -> Polymarket-Adaptive-Quant-Engine-v.1.git` | `origin/main` | Clean except untracked `.venv_broken_POOHXYZ_migration_backup/`. |
| `C:\quant\Quant-Lifecycle-Intelligence-Engine` | `main` | `origin -> Quant-Lifecycle-Intelligence-Engine.git` | `origin/main` | Clean before this report was created. |

git_health: `DEGRADED_BY_ROOT_REPO_DRIFT`

repo_status_table: see table above.

## Python Environment Audit

| Item | Result |
|---|---|
| System Python path | `C:\Users\poh_2\AppData\Local\Programs\Python\Python312\python.exe` |
| System Python version | `Python 3.12.10` |
| Runtime venv | `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\.venv` |
| Hermes venv | `C:\quant\Quant-Lifecycle-Intelligence-Engine\hermes_research_worker.venv` |
| Broken backup venv | `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\.venv_broken_POOHXYZ_migration_backup` |
| Runtime venv interpreter | `Python 3.12.10` |
| Hermes venv interpreter | `Python 3.12.10` |
| Runtime `pip check` | `No broken requirements found.` |
| Hermes `pip check` | `No broken requirements found.` |

python_health: `GOOD`

venv_health: `GOOD_WITH_STALE_BACKUP_WARNING`

requirements_mismatch: `NONE_DETECTED_BY_PIP_CHECK`

## Hermes Audit

| Check | Result |
|---|---|
| `hermes_research_worker` exists | YES, under QLIE |
| `hermes_research_worker.venv` exists | YES |
| Runtime config folder exists | YES, `hermes_research_worker\runtime` |
| Stop files exist | YES, `HERMES_STOP`, `RESEARCH_LOOP_STOP` |
| Config files exist | YES, `hermes_config.py`, `hermes_runtime_config.py`, `hermes_paths.py` |
| Worker entry exists | YES, `hermes_worker.py` |
| Python files | 180 |
| Test files | 78 |
| Canonical vault path | `ROOT / "obsidian_quant_research_os"` |
| Runtime source path | `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1` |

hermes_status: `HEALTHY_WITH_PATH_METADATA_WARNINGS`

hermes_blockers:

- Top-level `C:\quant\hermes_research_worker` missing relative to checklist expectation.
- Venv metadata command references old top-level venv creation path.
- Runtime stop files indicate research loops may be intentionally stopped.

## Obsidian Audit

| Check | Result |
|---|---|
| Active vault | `C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os` |
| Top-level expected vault | `C:\quant\obsidian_quant_research_os` missing |
| Markdown note estimate | 1300 |
| Top-level folder count | 106 |
| `.obsidian` config | present |
| `00_DASHBOARD` | present |
| `90_MASTER_INDEX` | present |
| contradiction memory | present |
| session edge stack | present |
| executable cognition stack | present |
| future topology folders | present: `memory`, `governance`, `review`, `executables`, `session_edge`, `runtime_mapping`, `frontiers`, `external_research`, `archive`, `phase_freeze`, `dashboards` |

vault_status: `PRESENT_ACTIVE`

note_count_estimate: `1300`

topology_health: `GOOD_BUT_CROWDED`

## Runtime Repo Audit

| Check | Result |
|---|---|
| Runtime repo present | YES |
| `docs` | YES, 315 files |
| `tests` | YES, 395 files |
| `runtime` | YES, 555 files |
| `runtime\quant_data` | YES, 192 files |
| `logs` | YES, 695 files |
| `docs\research` | YES, 254 files |
| `data` | MISSING |
| Python files | 226 |
| Test files | 100 |

runtime_repo_health: `GOOD_WITH_DATA_PATH_NOTE`

The missing `data` folder is likely not fatal because `runtime\quant_data` is present and populated.

## Storage And Path Migration Issues

Mounted filesystem drives:

| Drive | Status |
|---|---|
| `C:\` | mounted |
| `D:\` | mounted |
| `E:\` | missing |
| `F:\` | missing |

Path reference counts, excluding `.git`, venvs, caches, logs, and runtime quant data:

| Pattern | Match count | Risk |
|---|---:|---|
| `C:\quant\obsidian_quant_research_os` | 35 | stale vault-root references |
| `C:\Users\POOHXYZ` | 23 | stale old-user references |
| `C:\Users\poh_2` | 21 | expected current-user references |
| `E:\` | 15 | missing drive references |
| `F:\` | 14 | missing drive references |
| `/home/` | 0 | none |
| `/mnt/` | 0 | none |

path_migration_issues: `STALE_REFERENCES_PRESENT`

## Missing Items

- `C:\quant\obsidian_quant_research_os`
- `C:\quant\hermes_research_worker`
- `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\data`
- `E:\`
- `F:\`
- `C:\Users\POOHXYZ`

## Recommended Fixes

Do not apply automatically. Operator review required.

1. Decide whether `C:\quant` should remain a git repo. If not, plan a safe decommission of the root `.git` boundary after backup and review.
2. Decide whether checklist expectations should be updated to nested Hermes/Obsidian paths or whether top-level wrappers/symlinks are desired.
3. Review and eventually remove or archive `.venv_broken_POOHXYZ_migration_backup/` after confirming no needed state exists there.
4. Review stale docs pointing to `C:\quant\obsidian_quant_research_os`, `C:\Users\POOHXYZ`, `E:\`, and `F:\`.
5. Confirm whether runtime `data/` is obsolete because `runtime\quant_data` is canonical.
6. Remove the empty nested `Quant-Lifecycle-Intelligence-Engine\Polymarket-Adaptive-Quant-Engine-v.1` folder only after explicit operator approval.

## Readiness Scorecard

| Area | Score | Status | Rationale |
|---|---:|---|---|
| workspace_readiness | 70 | degraded | Active repos exist, but root git duplication and missing expected top-level Hermes/Obsidian paths remain. |
| git_readiness | 62 | degraded | Active repos are mostly healthy, but `C:\quant` root git is dirty and points to the QLIE remote. |
| python_readiness | 88 | good | Python 3.12.10 and both active venvs work; `pip check` passes. |
| hermes_readiness | 82 | good with warnings | Hermes exists, configs resolve correctly, but venv metadata and stop files require awareness. |
| obsidian_readiness | 84 | good with crowding | Vault exists with indexes/dashboards/cognition folders, but topology is crowded and top-level expected vault is missing. |
| runtime_readiness | 86 | good with warnings | Runtime repo has docs/tests/runtime/logs/research; untracked broken backup venv and missing `data/` noted. |

Overall: `78 / 100`

## Command Log

Commands used, including failed read-only commands:

1. `Get-ChildItem -LiteralPath C:\quant -Force | Select-Object Mode,Length,LastWriteTime,Name,FullName`
2. `Get-ChildItem -LiteralPath C:\quant -Recurse -Force -Directory -Filter .git -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName`
3. `Get-Location; git status --short`
4. `$repos = @('C:\quant','C:\quant\Polymarket-Adaptive-Quant-Engine-v.1','C:\quant\Quant-Lifecycle-Intelligence-Engine'); foreach ($r in $repos) { Write-Output "=== $r ==="; if (Test-Path (Join-Path $r '.git')) { git -C $r rev-parse --show-toplevel; git -C $r branch --show-current; git -C $r remote -v; git -C $r status --short --branch } else { Write-Output 'NO_GIT' } }`
5. `$paths = @(...); foreach ($p in $paths) { ... } | Format-Table -AutoSize` - failed due PowerShell empty pipe syntax.
6. `Get-ChildItem -LiteralPath C:\quant -Directory -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'obsidian_quant_research_os|hermes_research_worker|Quant-Lifecycle|Polymarket-Adaptive|Adaptive-Quant|Lifecycle-Intelligence' } | Select-Object FullName`
7. `$paths = @(...); $rows = foreach ($p in $paths) { ... }; $rows | Format-Table -AutoSize`
8. `Get-ChildItem -LiteralPath C:\quant\Quant-Lifecycle-Intelligence-Engine -Force | Select-Object Mode,LastWriteTime,Name,FullName`
9. `Get-ChildItem -LiteralPath C:\quant\Quant-Lifecycle-Intelligence-Engine -Recurse -Force -Directory -Filter .git -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName`
10. `where.exe python; python --version; if (Get-Command py -ErrorAction SilentlyContinue) { py --version }`
11. `Get-ChildItem -LiteralPath C:\quant -Recurse -Force -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^\.venv$|venv|\.venv' } | Select-Object FullName,LastWriteTime`
12. `Get-ChildItem -LiteralPath C:\quant -Recurse -Force -File -Filter pyvenv.cfg -ErrorAction SilentlyContinue | ForEach-Object { Write-Output "=== $($_.FullName) ==="; Get-Content -LiteralPath $_.FullName }`
13. `Get-ChildItem ...; rg -n "obsidian_quant_research_os|OBSIDIAN|VAULT|C:\\quant|POOHXYZ|poh_2|Polymarket-Adaptive|hermes_research_worker" ...` - produced large output and invalid glob argument warnings for `*.ps1` / `*.bat`.
14. `$vault='C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os'; ...`
15. `$rt='C:\quant\Polymarket-Adaptive-Quant-Engine-v.1'; ... | Format-Table -AutoSize` - failed due PowerShell empty pipe syntax.
16. `Get-Content hermes_research_worker\hermes_paths.py; ...`
17. `$rt='C:\quant\Polymarket-Adaptive-Quant-Engine-v.1'; $checks=@(...); $rows = foreach($c in $checks){...}; $rows | Format-Table -AutoSize`
18. `$nested='C:\quant\Quant-Lifecycle-Intelligence-Engine\Polymarket-Adaptive-Quant-Engine-v.1'; ...`
19. `$patterns = @(...); foreach($pat in $patterns){ ... } | Format-Table -AutoSize` - failed due PowerShell empty pipe syntax.
20. `rg -F -n 'C:\quant\obsidian_quant_research_os' C:\quant\Quant-Lifecycle-Intelligence-Engine ... | Select-Object -First 20`
21. `rg -F -n 'C:\Users\POOHXYZ' C:\quant ... | Select-Object -First 20`
22. `$patterns = @(...); $rows = foreach($pat in $patterns){ ... }; $rows | Format-Table -AutoSize`
23. `rg -n 'E:\\|F:\\' C:\quant ... | Select-Object -First 30`
24. `Get-ChildItem -LiteralPath C:\quant\Quant-Lifecycle-Intelligence-Engine -Recurse -File -Filter requirements*.txt ...; Get-ChildItem -LiteralPath C:\quant\Polymarket-Adaptive-Quant-Engine-v.1 -Recurse -File -Filter requirements*.txt ...`
25. `& C:\quant\Quant-Lifecycle-Intelligence-Engine\hermes_research_worker.venv\Scripts\python.exe --version; & C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\.venv\Scripts\python.exe --version`
26. `Get-Content C:\quant\Quant-Lifecycle-Intelligence-Engine\hermes_research_worker\requirements.txt; Get-Content C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\requirements.txt`
27. `& C:\quant\Quant-Lifecycle-Intelligence-Engine\hermes_research_worker.venv\Scripts\python.exe -m pip list --format=freeze | Select-Object -First 40`
28. `& C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\.venv\Scripts\python.exe -m pip list --format=freeze | Select-Object -First 80`
29. `& C:\quant\Quant-Lifecycle-Intelligence-Engine\hermes_research_worker.venv\Scripts\python.exe -m pip check`
30. `& C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\.venv\Scripts\python.exe -m pip check`
31. `$ql='C:\quant\Quant-Lifecycle-Intelligence-Engine'; $rt='C:\quant\Polymarket-Adaptive-Quant-Engine-v.1'; [pscustomobject]@{...} | Format-List`
32. `Get-PSDrive -PSProvider FileSystem | Select-Object Name,Root,Used,Free`
33. `$targets=@(...); foreach($t in $targets){...} | Format-Table -AutoSize` - failed due PowerShell empty pipe syntax.
34. `Get-ChildItem -LiteralPath C:\quant\Quant-Lifecycle-Intelligence-Engine\docs -Force | Select-Object ...; if(Test-Path ...){...}`
35. `$targets=@(...); $rows = foreach($t in $targets){...}; $rows | Format-Table -AutoSize`
36. `git -C C:\quant status --short --branch; git -C C:\quant\Polymarket-Adaptive-Quant-Engine-v.1 status --short --branch; git -C C:\quant\Quant-Lifecycle-Intelligence-Engine status --short --branch`
37. `git -C C:\quant rev-parse --abbrev-ref --symbolic-full-name @{u} ...` - failed due unquoted PowerShell `@{u}` parsing.
38. `if(Test-Path docs\audit\LAPTOP_MIGRATION_INTEGRITY_AUDIT.md){...}else{'REPORT_NOT_PRESENT'}`
39. `foreach($r in @(...)){ Write-Output "=== $r ==="; git -C $r rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>$null; if($LASTEXITCODE -ne 0){'NO_UPSTREAM_OR_UNAVAILABLE'} }`

## Safety Confirmation

- No files were moved.
- No files were deleted.
- No packages were installed.
- No repairs were performed.
- No runtime commands, replay, bot, or live actions were run.
- No git reset, clean, commit, or push was run.
- Only this audit report was created.
