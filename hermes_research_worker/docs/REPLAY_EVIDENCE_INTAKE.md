# Replay Evidence Intake

## Purpose

Provide a deterministic intake layer for replay and OOS result files produced outside Hermes. The layer indexes result files, extracts bounded identifiers, classifies evidence type and support status, and writes operator review reports.

## Scope

Hermes may read only:

- `obsidian_quant_research_os/04_REPLAY/manual_results`
- bounded source report files explicitly referenced by `obsidian_quant_research_os/09_OPERATOR/REPLAY_COLLECTION_QUEUE.md`

Hermes must not scan broad runtime folders, run replay jobs, modify replay logic, or write to the source project.

## Inputs

- `obsidian_quant_research_os/09_OPERATOR/OPERATOR_APPROVAL_STATUS.md`
- `obsidian_quant_research_os/04_REPLAY/REPLAY_COMMAND_PLAN.md`
- `obsidian_quant_research_os/09_OPERATOR/REPLAY_COLLECTION_QUEUE.md`
- manually dropped `.md`, `.json`, `.csv`, and `.txt` files in `obsidian_quant_research_os/04_REPLAY/manual_results`

## Outputs

- `obsidian_quant_research_os/04_REPLAY/REPLAY_RESULT_INTAKE.md`
- `obsidian_quant_research_os/04_REPLAY/REPLAY_RESULT_INDEX.md`
- `obsidian_quant_research_os/04_REPLAY/REPLAY_EVIDENCE_CLASSIFICATION.md`
- `obsidian_quant_research_os/09_OPERATOR/REPLAY_RESULT_REVIEW_QUEUE.md`
- compact-state section: `Replay Result Intake Summary`

## Rules

- Supported result file types are `.md`, `.json`, `.csv`, and `.txt`.
- Files larger than 2 MB are not read fully and are marked `TOO_LARGE_NEEDS_MANUAL_SUMMARY`.
- Evidence types are limited to `REPLAY_RESULT`, `OOS_RESULT`, `DIAGNOSTIC`, and `UNKNOWN`.
- Support labels are limited to `SUPPORTS`, `CONTRADICTS`, `INCONCLUSIVE`, and `NEEDS_REVIEW`.
- The intake layer never promotes facts.
- The intake layer never writes to `FACTS.md`.
- Missing identifiers stay uncertain and require operator review.
- Approval status does not execute commands.

## CLI

Run from `hermes_research_worker` using the Phase 5 virtual environment:

```powershell
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --intake-replay-results
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --replay-result-status
```

## Failure Modes

- Missing manual result folder: Hermes recreates the empty drop folder.
- Large result file: index only and request manual summary.
- Ambiguous support: classify as `NEEDS_REVIEW`.
- Missing plan or weak-signal identifiers: preserve uncertainty.
- Referenced source report missing: omit from intake until available.

## Related Links

- `[[REPLAY_COMMAND_PLAN]]`
- `[[REPLAY_COLLECTION_QUEUE]]`
- `[[OPERATOR_APPROVAL_STATUS]]`
- `[[REPLAY_RESULT_INTAKE]]`
- `[[REPLAY_RESULT_REVIEW_QUEUE]]`

## Next Action

Drop externally produced replay result summaries into `obsidian_quant_research_os/04_REPLAY/manual_results`, then run `--intake-replay-results` for operator review.
