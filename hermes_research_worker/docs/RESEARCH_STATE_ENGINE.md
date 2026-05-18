# Hermes Research State Engine v1

## Purpose

Document the deterministic Hermes research-state engine.

## Scope

Research memory and dashboard only. The engine derives current state from existing knowledge, memory, semantic-link, evidence-promotion, and compact-state summaries.

It does not modify trading code, runtime behavior, replay logic, wallet/risk/strategy/execution files, or make autonomous decisions.

## Inputs

- Evidence Promotion reports.
- Semantic entity registry and semantic health.
- Knowledge files.
- Memory health.
- Compact state.

## Outputs

- `obsidian_quant_research_os/00_DASHBOARD/RESEARCH_STATE.md`
- `obsidian_quant_research_os/00_DASHBOARD/ACTIVE_BLOCKERS.md`
- `obsidian_quant_research_os/00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md`
- `obsidian_quant_research_os/00_DASHBOARD/RESEARCH_MATURITY.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## CLI

```powershell
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --research-state
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --next-research
```

## Required Sections

The generated `RESEARCH_STATE.md` includes:

1. Current research phase
2. Evidence maturity status
3. Strongest current claims
4. Weak signals
5. Claims needing replay
6. Claims needing OOS
7. Active blockers
8. Dead/non-edge paths
9. Research maturity score
10. Next best research actions
11. Safety status

## Scoring

The deterministic maturity score uses:

- fact_count
- fact_candidate_count
- replay_validated_count
- weak_signal_count
- orphan_count
- missing_input_count
- contradiction_count
- oos_needed_count
- evidence coverage

## Rules

- Derived state only.
- Preserve uncertainty.
- If FACT=0, state FACT=0 clearly.
- No claim is called FACT unless Evidence Promotion says FACT.
- Missing inputs are listed, not hidden.
- Actions are ranked by evidence value and safety relevance.

## Next Action

Use the generated state dashboard to choose a bounded replay/evidence collection task.
