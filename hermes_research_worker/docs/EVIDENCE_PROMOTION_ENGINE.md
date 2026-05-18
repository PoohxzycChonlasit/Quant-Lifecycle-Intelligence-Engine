# Hermes Evidence Promotion Engine v1

## Purpose

Document the deterministic Hermes evidence-promotion engine.

## Scope

Research memory only. The engine scores candidate claims from fixed starter notes and writes promotion dashboards under `11_EVIDENCE_PROMOTION`.

It does not modify trading code, runtime behavior, replay logic, wallet/risk/strategy/execution files, or `FACTS.md`.

## Promotion Stages

- IDEA
- HYPOTHESIS
- WEAK_SIGNAL
- PARTIAL_CONFIRMATION
- REPLAY_VALIDATED
- OOS_VALIDATED
- FACT_CANDIDATE
- FACT

## Gates

- No replay support: cannot exceed WEAK_SIGNAL.
- No OOS support: cannot exceed REPLAY_VALIDATED.
- Single-source evidence remains weak.
- Contradictions reduce score.
- FACT requires replay, OOS, low contradiction, high confidence, and documented operator review.
- Hermes prefers FACT_CANDIDATE over automatic FACT promotion.

## CLI

```powershell
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --evidence
..\hermes_research_worker.venv\Scripts\python.exe hermes_worker.py --promotion
```

## Outputs

- `obsidian_quant_research_os/11_EVIDENCE_PROMOTION/evidence_promotion_dashboard.md`
- `obsidian_quant_research_os/11_EVIDENCE_PROMOTION/promotion_candidates.md`
- `obsidian_quant_research_os/11_EVIDENCE_PROMOTION/weak_signals.md`
- `obsidian_quant_research_os/11_EVIDENCE_PROMOTION/oos_needed.md`
- `obsidian_quant_research_os/11_EVIDENCE_PROMOTION/fact_candidates.md`
- `obsidian_quant_research_os/11_EVIDENCE_PROMOTION/evidence_maturity_summary.md`
- `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`

## Failure Modes

- Weak evidence promoted too far: blocked by replay/OOS gates.
- Missing evidence treated as truth: blocked by uncertainty labels.
- FACTS.md mutation without approval: forbidden in v1.
- Broad vault scan: forbidden without operator approval.

## Related Links

- `../hermes_evidence_promotion.py`
- `../../QUANT_RESEARCH_OS/COGNITION/EVIDENCE_PROMOTION_RULES.md`
- `../../obsidian_quant_research_os/11_EVIDENCE_PROMOTION/evidence_promotion_dashboard.md`

## Next Action

Review weak signals and collect replay/OOS validation before any Phase 9 decision loop.
