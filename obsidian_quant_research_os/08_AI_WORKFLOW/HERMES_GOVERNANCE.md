# Hermes Governance

## Purpose

Define the governance model for Hermes Research Worker — the rules that govern
what Hermes may and may not do in every phase of operation.

## Evidence / Source

- `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`
- `shared_ai_bootstrap/SKILL.md`
- `hermes_research_worker/hermes_config.py`
- `hermes_research_worker/hermes_runtime_config.py`

## Confidence

High — these rules are enforced in code, not just documented.

## Uncertainty

- None for the governance rules themselves. Application in novel scenarios
  should always return to these rules before acting.

## Related Links

- [[HERMES_RUNTIME_ARCHITECTURE]]
- [[HERMES_EVOLUTION_MAP]]
- [[AI_WORKFLOW_INDEX]]
- [[QUANT_OS_COMPACT_STATE]]
- [[PLAYBOOK]]

---

## Core Governance Rules

### Absolute Prohibitions (hard-coded)

1. No live trading authority
2. No wallet handling
3. No secret handling or printing
4. No modification of `Polymarket-Adaptive-Quant-Engine-v.1`
5. No replay job execution
6. No autonomous vault mutation
7. No autonomous fact promotion
8. No self-mutating cognition loops
9. No autonomous research branching
10. No modification of strategy, risk, execution, or wallet code

### Research Authority (permitted)

1. Read-only scoped inspection of governed vault files
2. Write to `obsidian_quant_research_os/` only (governance-approved targets)
3. Write to `hermes_research_worker/` for runtime state and dashboards
4. Refresh advisory dashboards (research_state, task_queue)
5. Send Telegram notifications (notification-only, no commands)
6. Query local Ollama/Qwen for research assistance (when enabled)
7. Monitor for stale state and contradiction candidates (advisory only)

---

## Startup Discipline

Every agent must follow this startup order before any task:

1. `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`
2. `shared_ai_bootstrap/SKILL.md`
3. `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`
4. `obsidian_quant_research_os/90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md`
5. Exactly one task-relevant skill

Context budgets:

| Budget type | Limit |
|---|---|
| Startup | 4 files |
| Normal task | 7 files |
| Deep research | 15 files (operator approval required) |
| Full vault scan | Forbidden |

---

## Scoped Retrieval Policy

- Compact state first — read `QUANT_OS_COMPACT_STATE.md` before any raw file
- Broad scan forbidden — targeted reads only
- Runtime repo excluded from all retrieval
- Secrets excluded from all retrieval
- Max documents per retrieval: 5 (configurable by `HERMES_RETRIEVAL_MAX_DOCS`)

---

## Skill Selection Rules

- Use exactly ONE primary skill per task
- If task type is unclear, use `TASK_QUEUE_SKILL.md` as default
- Supporting skills: maximum 2
- Skills are guidance only — they do not authorize runtime changes

---

## Evidence Discipline

| Tier | Requirements |
|---|---|
| WEAK_SIGNAL | Present in JSONL or reports, no replay validation |
| REPLAY_VALIDATED | Confirmed in replay evidence with operator review |
| FACT_CANDIDATE | Replay + no contradictions + operator review initiated |
| FACT | Replay + OOS + low contradictions + documented operator approval |

- FACTS.md is never automatically modified
- Hypotheses never become facts without the promotion pipeline
- Uncertainty must be stated explicitly with every claim

---

## Protected Boundaries

| Boundary | Status |
|---|---|
| `Polymarket-Adaptive-Quant-Engine-v.1/` | FORBIDDEN — no reads of execution code, no writes ever |
| `.env`, keys, tokens | FORBIDDEN — never read, never print |
| `01_FACTS/FACTS.md` | READ ONLY — never auto-modified |
| Strategy / risk / execution code | FORBIDDEN |
| Replay job execution | FORBIDDEN |
| Live trading authorization | FORBIDDEN |

---

## Timestamp

Added: 2026-05-19 (Phase 25A knowledge consolidation)
