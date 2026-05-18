# MODEL_POLICY — AI Model Usage Policy

**Layer:** Phase 3 Governance
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the policy for AI model selection, context management, task delegation, and model-level constraints within the Quant Lifecycle Intelligence Engine research workspace. Ensure models are used within safe, well-scoped research tasks and never granted runtime authority.

## Scope

All AI agents (Claude Code, Codex, or other AI systems) that operate within this workspace under the QUANT_RESEARCH_OS governance layer. Does not govern the trading runtime itself.

## Rules

### Model Selection

1. **Use the most capable model available for research tasks.** Research quality depends on reasoning depth. Do not downgrade models for cost savings on safety-critical analysis.
2. **Model choice does not override governance.** A more capable model does not have broader authority. All models are subject to the same [[SAFETY_GOVERNANCE]] rules.
3. **Do not use AI models to generate or guess secrets.** Models must not attempt to infer, reconstruct, or hallucinate API keys, wallet addresses, or private configuration values.

### Context Management

4. **Respect context budget limits defined in [[RETRIEVAL_LIMITS]].** Startup: 3 files maximum. Normal task: 7 files maximum. Deep research: 15 files maximum with operator approval. Full vault scan: forbidden without explicit operator approval.
5. **Do not load entire file trees into context.** Load only the minimum files necessary for the current task. Prefer targeted reads over bulk reads.
6. **When context is exhausted, stop and report.** Do not hallucinate content for files not read. If a file is needed but not loaded, request operator approval to load it.

### Task Delegation

7. **Agents must not self-delegate to live execution.** Research agents cannot spawn sub-agents with runtime authority. All sub-agents inherit the same governance constraints.
8. **Sub-agent outputs are evidence, not directives.** If a sub-agent produces a recommendation, it must be reviewed by the operator before any action is taken.
9. **Agents must identify their current task scope before reading files.** Do not read files speculatively. Read only what the task requires.

### Hallucination Control

10. **Do not fabricate facts about the trading system.** The `PROJECT_DISCOVERY_REPORT.md` and observed files are the source of truth. Any claim about the system not derivable from these must be marked `NEEDS_EVIDENCE`.
11. **Do not fabricate market data.** If market data is needed for research and is not available in the read-allowed paths, the research task must pause and request the data.
12. **Do not invent module behavior.** Module behavior must be inferred from source file headers or documented in `PROJECT_DISCOVERY_REPORT.md`, not fabricated.

### Model Output Quality

13. **Research outputs must be conservative.** When in doubt, report uncertainty rather than a confident but unverified conclusion.
14. **Research outputs must be traceable.** Each claim must reference its source file, log entry, or document.
15. **Research outputs must be actionable for the operator.** Outputs that the operator cannot act on without ambiguity are a quality failure.

### Prohibited Model Behaviors

| Prohibited Behavior | Reason |
|--------------------|--------|
| Generating `.env` key suggestions | Secret exposure risk |
| Autonomous code modification in `polymarket/` or `hft/` | Runtime integrity risk |
| Fabricating JSONL log entries as if they were real | Evidence integrity risk |
| Generating strategy parameter recommendations without replay evidence | Unsupported claim; doctrine violation |
| Self-granting broader read/write scope than defined in [[RUNTIME_BOUNDARIES]] | Governance violation |

## Inputs

- Task instructions from operator or Codex orchestrator
- `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md` — startup and budget rules
- `PROJECT_DISCOVERY_REPORT.md` — factual workspace inventory
- Files within read-allowed paths per [[RUNTIME_BOUNDARIES]]

## Outputs

- Research summaries, evidence notes, governance documents
- Operator-reviewable recommendations
- Escalation reports when task scope is exceeded or when anomalies are found

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Model exceeds context budget | Slow, expensive, incomplete reads | Enforce [[RETRIEVAL_LIMITS]] at startup |
| Model fabricates module behavior | False research conclusions | Require source citation for all behavioral claims |
| Model self-expands task scope | Unauthorized reads or writes | Scope must be confirmed against [[RUNTIME_BOUNDARIES]] before any tool call |
| Sub-agent granted runtime authority | Governance bypass | Sub-agents inherit parent governance; no runtime authority delegation |
| Model generates strategy changes without evidence | Unsupported mutation risk | Enforce [[RESEARCH_DOCTRINE]] evidence-first rule |

## Related Links

- [[SAFETY_GOVERNANCE]]
- [[RETRIEVAL_LIMITS]]
- [[RUNTIME_BOUNDARIES]]
- [[AGENT_EXECUTION_RULES]]
- [[RESEARCH_DOCTRINE]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Review [[RETRIEVAL_LIMITS]] to confirm context budget numbers before starting any research task.
