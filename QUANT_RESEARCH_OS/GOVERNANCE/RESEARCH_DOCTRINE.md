# RESEARCH_DOCTRINE — Research-First, Evidence-First, Paper-First

**Layer:** Phase 3 Governance
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Codify the four core research principles that govern how all research activities are conducted in this workspace. These principles ensure that research remains rigorous, conservative, and evidence-grounded, and that no research output creates unsafe feedback into the trading runtime.

## Scope

All research activities across the QUANT_RESEARCH_OS governance layer, the Obsidian vault, and any agent that produces research outputs affecting the Quant Lifecycle Intelligence Engine project.

## Rules

### Doctrine 1: Research-First

**Understand before acting. No action without evidence.**

- Before any design change, strategy modification, or system recommendation, a research phase must precede it.
- Agents must summarize existing evidence before proposing any action.
- A research task that concludes "evidence is insufficient to act" is a valid and successful outcome.
- Jumping to implementation without a research foundation is a doctrine violation.

### Doctrine 2: Replay-First

**Historical data drives conclusions. Live signals inform, not direct.**

- Conclusions about system behavior must be grounded in replay evidence from `runtime/quant_data/` JSONL logs and offline analysis tools.
- Live runtime signals (real-time market data, live orderbook state) are not the primary evidence source for research conclusions.
- Before recommending any change to signal logic, regime detection, or EV thresholds, replay evidence must exist.
- Replay analysis tools available: `tools/replay_analyzer.py`, `tools/session_runtime_evaluator.py`, `tools/no_entry_analyzer.py`, `tools/paper_evaluation_report.py`.

### Doctrine 3: Evidence-First

**Claims require evidence. Hypotheses are not facts.**

- Every claim in a research note must cite its evidence source (JSONL log, backtest result, doc reference, or observation).
- Claims without evidence must be explicitly marked `NEEDS_EVIDENCE`.
- Evidence quality matters: primary evidence (direct observation from logs) > secondary evidence (derived from tools) > inferred evidence (pattern-matched from docs).
- See [[EVIDENCE_PROMOTION_RULES]] for the formal promotion ladder.

### Doctrine 4: Paper-First

**Paper mode is the safe default. Live mode requires explicit operator approval.**

- The trading system's paper mode (`--mode paper`) is the only production-equivalent test environment.
- No research conclusion should recommend live mode without a complete paper-mode evidence baseline.
- Paper evidence must include: entry/exit cycle evidence, risk ladder behavior, bankroll tier behavior, and session continuity evidence.
- Live readiness is `NEEDS_EVIDENCE` until paper evidence meets the threshold defined in `tools/paper_evaluation_report.py` (PASS rating).
- Current live mode status per `PROJECT_DISCOVERY_REPORT.md`: **Not Ready** — live wallet sync incomplete, live order fill/cancel/reconcile cycle unproven.

### Research Output Rules

- Research outputs are evidence summaries, not directives.
- Research outputs must not be placed in paths that the trading runtime reads automatically.
- Research outputs may be presented to the operator as recommendations, but the operator must approve any action.
- Research outputs that identify a bug must be escalated to the operator, not patched autonomously.

### Phase Ladder (Paper-First Progress Model)

Based on `PROJECT_DISCOVERY_REPORT.md` section 5:

| Phase | Status | Research Requirement |
|-------|--------|---------------------|
| Phase 1 | Active | Observability evidence; session health baselines |
| Phase 2 | Planned | Paper-only inventory replay; replay evidence before proceeding |
| Phase 3 | Planned | Bounded multi-price inventory; Phase 2 evidence required |
| Phase 4 | Future | Continuous probabilistic inventory; only after Phase 3 paper evidence |

No phase may advance without evidence from the preceding phase. This is the paper-first principle applied to the project roadmap.

## Inputs

- `PROJECT_DISCOVERY_REPORT.md` — evidence baseline and phase roadmap
- JSONL logs from `runtime/quant_data/` (via offline tools only)
- Backtest results from `backtest_results/polymarket_5m/`
- Operator-approved research tasks

## Outputs

- Research notes in the Obsidian vault (`obsidian_quant_research_os/`)
- Research state summaries (`runtime/research_state/latest_research_state.md` via tools only)
- Evidence-grounded recommendations for operator review

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Agent acts before researching | Uninformed change; potential system damage | Require research summary before any implementation task |
| Hypothesis treated as fact | False belief propagates into strategy | Enforce [[EVIDENCE_PROMOTION_RULES]] at every promotion |
| Recommendation based on live signals without replay baseline | Unvalidated change to system behavior | Require replay evidence before recommending any change |
| Research output written to runtime read path | Feedback loop into trading | Confirm write target before every research output |
| Phase 4 attempted without Phase 3 evidence | Premature live-mode exposure | Enforce phase ladder; escalate to operator |

## Related Links

- [[SAFETY_GOVERNANCE]]
- [[EVIDENCE_PROMOTION_RULES]]
- [[RUNTIME_BOUNDARIES]]
- [[OPERATOR_WORKFLOW]]
- [[RESEARCH_STATE_RULES]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Read [[EVIDENCE_PROMOTION_RULES]] to understand how evidence is graded and how hypotheses advance to validated facts.
