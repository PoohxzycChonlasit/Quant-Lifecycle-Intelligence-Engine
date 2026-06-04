# Root Git Legacy Backup Report

Report date: 2026-06-04

Workspace: `C:\quant`

Backup path: `C:\quant\_root_git_legacy_backup`

Mode: backup only. No decommission was performed.

## Required Outputs

| Output | Value |
|---|---|
| backup_status | `COMPLETE` |
| bundle_created | `YES` |
| bundle_verify_result | `OK_COMPLETE_HISTORY` |
| snapshot_count | `6` |
| backup_path | `C:\quant\_root_git_legacy_backup` |
| remaining_risk | `ROOT_GIT_STILL_ACTIVE_UNTIL_DECOMMISSIONED` |
| recommended_next_step | `operator approve root .git decommission` |

## Created Backup Artifacts

| File | Status | Purpose |
|---|---|---|
| `root_git_legacy.bundle` | created | Preserves root git refs and history. |
| `root_git_status.txt` | created | Captures short and full root working tree status. |
| `root_git_log.txt` | created | Captures root log with decorations and file stats. |
| `root_git_branch.txt` | created | Captures local/remote branch inventory. |
| `root_git_remote.txt` | created | Captures remote URLs. |
| `root_git_ls_files.txt` | created | Captures tracked file/index inventory. |
| `root_git_diff_stat.txt` | created | Captures root working tree diff stat. |
| `README_ROOT_GIT_BACKUP.md` | created | Documents backup purpose and verification. |

## Bundle Verification

Command:

```powershell
git -C C:\quant bundle verify C:\quant\_root_git_legacy_backup\root_git_legacy.bundle
```

Result: `OK`

Verification output summary:

- Bundle contains `4` refs.
- `refs/heads/main`: `8d5de683d102e422924389d47c3c675827708f04`
- `refs/remotes/origin/main`: `b967f52141935bc1616db2048b383866aa580604`
- `HEAD`: `8d5de683d102e422924389d47c3c675827708f04`
- Git reported: `The bundle records a complete history.`
- Git reported: `root_git_legacy.bundle is okay.`

## Remaining Risk

The legacy root git repository still exists and remains active at `C:\quant\.git`. Until decommissioned, running git commands from `C:\quant` will continue to use the legacy root repo, not the canonical QLIE repo.

Known root risks remain:

- root repo points to the same remote as QLIE.
- root repo has unique local history.
- root repo has dirty status with many deleted tracked paths.
- root repo tracks `Polymarket-Adaptive-Quant-Engine-v.1` as gitlink mode `160000` without `.gitmodules`.

## Recommended Next Step

Operator review should confirm the bundle and snapshots are sufficient. After approval, proceed to a separate root `.git` decommission task.

Do not decommission in this backup phase.

## Safety Confirmation

- No `.git` directory was deleted.
- No `.git` directory was renamed.
- No project files were moved.
- No reset was run.
- No clean was run.
- No commit was made.
- No push was made.
- Backup artifacts and this report were the only intended writes.
