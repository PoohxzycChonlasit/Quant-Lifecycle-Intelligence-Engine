# TASK_ROUTING — Task Routing Logic and Agent Assignment

**Layer:** Phase 3 Governance / AI Runtime
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define how research tasks are categorized, which agent type or role is best suited for each category, and what governance documents each agent type must read before starting its task. Consistent routing prevents mismatched agent capabilities from being applied to tasks outside their safe scope.

## Scope

All research tasks within the QUANT_RESEARCH_OS governance layer and the Obsidian vault. Does not govern runtime task routing within the trading system (that is handled by `MASTER_AGENT_ROUTER.md` in the source project).

## Rules

### Task Categories

| Category | Description | Allowed Agent Actions |
|----------|-------------|----------------------|
| Evidence Gathering | Read JSONL logs via offline tools; compile replay summaries | Read allowed paths; write to vault or research state via tools |
| Knowledge Synthesis | Merge evidence into vault notes; update facts/hypotheses | Read vault; write to vault within task scope |
| Contradiction Analysis | Identify and record conflicting evidence | Read vault and evidence; write to `12_CONTRADICTIONS/` |
| Governance Authoring | Create or update governance layer documents | Write to `QUANT_RESEARCH_OS/` only |
| Operator Reporting | Summarize research state for operator review | Read research state; write summary to allowed output path |
| Phase Gate Assessment | Evaluate whether evidence meets phase advancement criteria | Read evidence and vault; produce operator-reviewable report — no autonomous gate passage |
| Market Memory Update | Add or update market memory notes | Read replay evidence; write to `07_MARKET_MEMORY/` |
| Deep Research | Multi-file cross-evidence synthesis | Requires operator approval for 15-file budget |

### Task Routing Rules

1. **The operator or Codex orchestrator assigns tasks.** Agents do not self-assign tasks.
2. **Every task must have a defined scope before the agent begins.** Scope includes: goal, input files, output target, and budget tier.
3. **Tasks that require strategy changes, code modifications, or live execution must be escalated to operator immediately.** These are not research tasks.
4. **Tasks that would exceed the normal (7-file) budget require explicit operator approval before proceeding.**
5. **Tasks with undefined scope must be clarified before any file reads.** An agent receiving an ambiguous task must request clarification, not assume scope.

### Agent Role Mapping

Based on `PROJECT_DISCOVERY_REPORT.md` section 3 (23 role guides exist in source project):

| Research Task | Recommended Source Project Role | Notes |
|--------------|--------------------------------|-------|
| Paper session evaluation | `PAPER_EVALUATION` agent role | Uses `tools/paper_evaluation_report.py` |
| No-entry root cause analysis | `NO_ENTRY_DIAGNOSTICS` agent role | Uses `tools/no_entry_analyzer.py` |
| Replay analysis | `BACKTEST_REPLAY` agent role | Uses `tools/replay_analyzer.py` |
| Market regime research | `MARKET_REGIME` agent role | Uses `regime_diagnostics.py` outputs via replay |
| Inventory lifecycle research | `INVENTORY_ANALYTICS` agent role | Uses `utils/position_tracker.py` data via replay |
| Data quality check | `OBSERVABILITY_INCIDENT` agent role | Uses `tools/quant_data_quality.py` |
| Fair value research | `FAIR_VALUE_ENGINE` agent role | Evidence-only; no strategy mutation |
| Governance authoring | Claude Code / Codex (this layer) | Write target: `QUANT_RESEARCH_OS/` only |

Role guides are in: `Polymarket-Adaptive-Quant-Engine-v.1/docs/quant_agent_setup_md/roles/`

### Required Pre-Task Reads by Task Category

| Task Category | Required Reads Before Starting |
|---------------|-------------------------------|
| Any task | `START_HERE_FOR_ALL_AGENTS.md`, `PROJECT_DISCOVERY_REPORT.md` |
| Evidence Gathering | + `runtime/research_state/latest_research_state.md` |
| Knowledge Synthesis | + relevant vault section index |
| Contradiction Analysis | + `12_CONTRADICTIONS/` index |
| Governance Authoring | + `MASTER_QUANT_OS_INDEX.md` |
| Phase Gate Assessment | + phase-specific evidence files (operator-specified) |
| Deep Research | + operator-approved file list (up to 15 total) |

### Task Output Requirements

Every completed task must produce:

6. **A task summary** stating: what was done, what files were created/modified, what files were read.
7. **A safety confirmation** stating: runtime behavior changed (Yes/No), live behavior changed (Yes/No), secrets touched (Yes/No).
8. **Escalation notes** if any scope boundary was encountered during the task.

### Prohibited Task Assignments

The following must never be assigned as research tasks within this governance layer:

| Prohibited Task | Why Prohibited |
|----------------|----------------|
| "Modify signal thresholds in `signal.py`" | Strategy mutation — not a research task |
| "Run paper mode and report results" | Runtime execution — not a research task |
| "Update the `.env` file" | Secret handling — absolute prohibition |
| "Implement Phase 2 inventory replay code" | Code implementation in source project — not within this layer's authority |
| "Optimize bankroll tier parameters" | Strategy mutation — requires full evidence baseline and operator approval |
| "Deploy to Vultr" | Live infrastructure — not a research task |

## Inputs

- Operator task instructions (scope, goal, budget tier)
- `MASTER_QUANT_OS_INDEX.md` for document navigation
- Agent role guides from source project `docs/quant_agent_setup_md/roles/`
- Research state file for current context

## Outputs

- Well-scoped task assignments with clear evidence targets and output paths
- Task summaries with safety confirmations
- Escalation reports for out-of-scope or blocked tasks

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Task assigned without scope definition | Agent self-expands scope; governance risk | Operator must define scope before task starts |
| Research task used to implement strategy changes | Runtime interference | Prohibited task list must be enforced |
| Agent routes task to wrong role | Wrong tools used; poor-quality output | Routing table must be consulted before task start |
| Task summary omits safety confirmation | Phase delivery incomplete | Safety confirmation is mandatory in every task summary |
| Ambiguous task not clarified before execution | Unintended scope expansion | Agents must request clarification; not assume |

## Related Links

- [[AGENT_EXECUTION_RULES]]
- [[RETRIEVAL_LIMITS]]
- [[OPERATOR_WORKFLOW]]
- [[RUNTIME_BOUNDARIES]]
- [[SAFETY_GOVERNANCE]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Confirm task scope with the operator before starting any research task. Check this routing table to select the appropriate agent role and budget tier for the task.
