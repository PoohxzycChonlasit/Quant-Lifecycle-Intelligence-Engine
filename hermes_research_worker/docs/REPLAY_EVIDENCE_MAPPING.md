# Replay Evidence Mapping

## Purpose

Define the Phase 11 Hermes Replay Evidence Mapping v1 engine.

The engine maps current weak signals to likely replay evidence sources so the operator can decide what evidence to collect next.

## Scope

- Research mapping only.
- Read-only source-project filename/index inspection only.
- No replay execution.
- No runtime behavior changes.
- No model calls.
- No source-project writes.

## Inputs

- `obsidian_quant_research_os/11_EVIDENCE_PROMOTION/weak_signals.md`
- `obsidian_quant_research_os/09_OPERATOR/RESEARCH_TASK_QUEUE.md`
- `obsidian_quant_research_os/00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md`

## Read-Only Source Scope

Hermes may inspect filenames and small index surfaces from:

- `Polymarket-Adaptive-Quant-Engine-v.1/docs`
- `Polymarket-Adaptive-Quant-Engine-v.1/research`
- `Polymarket-Adaptive-Quant-Engine-v.1/reports`
- `Polymarket-Adaptive-Quant-Engine-v.1/runtime/reports`
- `Polymarket-Adaptive-Quant-Engine-v.1/tools` names only
- `Polymarket-Adaptive-Quant-Engine-v.1/tests` names only
- root README/index/status files

Hermes must not read `.env`, raw runtime JSONL in bulk, logs, wallet files, or secret-like paths.

## Outputs

- `obsidian_quant_research_os/04_REPLAY/REPLAY_EVIDENCE_MAP.md`
- `obsidian_quant_research_os/04_REPLAY/WEAK_SIGNAL_REPLAY_REQUIREMENTS.md`
- `obsidian_quant_research_os/04_REPLAY/REPLAY_SOURCE_INDEX.md`
- `obsidian_quant_research_os/09_OPERATOR/REPLAY_COLLECTION_QUEUE.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## Mapping Fields

- weak signal id
- claim
- entity
- needed evidence type
- likely source folders/files
- relevant report names
- relevant tool/test names
- missing evidence
- next safe command suggestion
- source

## CLI

```powershell
python hermes_worker.py --map-replay-evidence
python hermes_worker.py --replay-queue
```

Both commands are advisory and deterministic. They do not run replay jobs.

## Rules

- Identify all weak signals from `weak_signals.md`.
- Map likely evidence sources by filenames and bounded source indexes.
- Do not execute replay jobs.
- Do not change replay tools.
- Do not read huge logs fully.
- Preserve uncertainty.
- Missing replay support keeps the claim at `WEAK_SIGNAL`.
- Suggestions are operator-review prompts, not execution authority.

## Failure Modes

| Failure | Result | Mitigation |
|---|---|---|
| Replay mapping treated as replay validation | Weak claims promoted too early | State missing evidence explicitly |
| Mapper runs replay jobs | Runtime/replay boundary violation | CLI writes mapping only |
| Mapper reads raw JSONL/logs in bulk | Context and safety risk | Filename-only source inventory |
| Source project edited | Runtime contamination | Write only Hermes and Obsidian outputs |

## Related Links

- [[REPLAY_EVIDENCE_MAP]]
- [[WEAK_SIGNAL_REPLAY_REQUIREMENTS]]
- [[REPLAY_SOURCE_INDEX]]
- [[REPLAY_COLLECTION_QUEUE]]
- [[RUNTIME_BOUNDARIES]]

## Next Action

Run `hermes_worker.py --map-replay-evidence` and review `04_REPLAY/REPLAY_EVIDENCE_MAP.md`.
