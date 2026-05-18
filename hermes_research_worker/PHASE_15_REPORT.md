# Phase 15 Report - Hermes Replay Evidence Result Intake v1

## Purpose

Create a safe replay evidence result intake layer for externally produced/manual replay outputs.

## Files Created

- `hermes_research_worker/hermes_replay_intake.py`
- `hermes_research_worker/docs/REPLAY_EVIDENCE_INTAKE.md`
- `hermes_research_worker/PHASE_15_REPORT.md`
- `obsidian_quant_research_os/04_REPLAY/manual_results/.gitkeep`
- `obsidian_quant_research_os/04_REPLAY/REPLAY_RESULT_INTAKE.md`
- `obsidian_quant_research_os/04_REPLAY/REPLAY_RESULT_INDEX.md`
- `obsidian_quant_research_os/04_REPLAY/REPLAY_EVIDENCE_CLASSIFICATION.md`
- `obsidian_quant_research_os/09_OPERATOR/REPLAY_RESULT_REVIEW_QUEUE.md`

## Files Modified

- `hermes_research_worker/hermes_worker.py`
- `hermes_research_worker/hermes_compact_state.py`
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## Implementation Summary

- Added bounded replay result intake for `.md`, `.json`, `.csv`, and `.txt`.
- Added manual result drop folder under `obsidian_quant_research_os/04_REPLAY/manual_results`.
- Added 2 MB per-file read cap.
- Added conservative classification for evidence type and support.
- Added CLI flags:
  - `--intake-replay-results`
  - `--replay-result-status`
- Added compact-state section: `Replay Result Intake Summary`.

## Verification Results

- `py_compile`: Passed for all `hermes_research_worker/*.py`.
- `hermes_worker.py --intake-replay-results`: Passed.
- `hermes_worker.py --replay-result-status`: Passed.
- `hermes_worker.py --dry-run`: Passed.
- `hermes_worker.py --dry-run --update-compact-state`: Passed.

## Intake Results

- result_files_found: 44
- classified_results: 40
- supports_count: 9
- contradicts_count: 12
- inconclusive_count: 16
- needs_review_count: 7
- next_result_review: Review RR-001: `runtime\reports\candidate_path_observability_2026-05-11_0421_to_0423_run_20260511T042128Z_41736_e8dc5f04.json`

## Size Cap Result

- File read cap: 2 MB.
- Files over cap were not read fully and were marked `TOO_LARGE_NEEDS_MANUAL_SUMMARY`.

## Safety Confirmation

- Replay commands executed: No.
- Replay jobs executed: No.
- Source project modified: No.
- Runtime behavior changed: No.
- Replay logic changed: No.
- Wallet/risk/strategy/execution changed: No.
- FACTS.md updated: No.
- Model called: No.
- Autonomous trading enabled: No.

## Next Action

Run replay result intake after externally produced result summaries are placed in `obsidian_quant_research_os/04_REPLAY/manual_results`.
