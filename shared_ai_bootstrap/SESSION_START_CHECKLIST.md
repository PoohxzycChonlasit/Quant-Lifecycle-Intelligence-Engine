# Session Start Checklist

Use this checklist at the beginning of every AI-assisted work session.

## Required Checks

- [ ] Working directory is under `C:\Users\POOHXYZ\Desktop\quant`.
- [ ] `START_HERE_FOR_ALL_AGENTS.md` was read first.
- [ ] `PROJECT_DISCOVERY_REPORT.md` was read second.
- [ ] Startup context stayed at or below 3 files.
- [ ] Task write targets are explicit.
- [ ] Protected runtime boundaries are identified.
- [ ] Secrets and wallet material are out of scope.
- [ ] Live trading is out of scope.
- [ ] Uncertainty is preserved as `NEEDS_EVIDENCE` where appropriate.
- [ ] Existing notes were checked before creating new notes.

## Before Writing Files

- [ ] Confirm the target path is allowed by the operator.
- [ ] Confirm the write does not alter runtime, strategy, replay, wallet, risk, or execution behavior.
- [ ] Confirm the write does not copy or expose secret values.
- [ ] Confirm the write will not create duplicate knowledge.

## Before Committing

- [ ] Stage only files required by the task.
- [ ] Check parent repo status.
- [ ] Check nested trading repo status if the task is near the source project.
- [ ] Confirm no runtime behavior changed.
- [ ] Confirm no live behavior changed.
