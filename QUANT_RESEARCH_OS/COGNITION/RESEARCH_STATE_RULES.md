# RESEARCH_STATE_RULES — Research State File Management

**Layer:** Phase 3 Governance / Cognition
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the rules for reading, writing, and maintaining the research state file (`runtime/research_state/latest_research_state.md`). The research state file is the compact, frequently-updated summary of current research context. It is the recommended first-read for new agents starting a research task.

## Scope

The research state file at:
`Polymarket-Adaptive-Quant-Engine-v.1/runtime/research_state/latest_research_state.md`

And the broader research state concept across the QUANT_RESEARCH_OS governance layer.

## Rules

### Reading Rules

1. **The research state file is the recommended startup read for new research tasks.** It provides compact current-state context without requiring a full vault scan.
2. **The research state file is ephemeral.** It is a snapshot, not a permanent record. Do not treat it as authoritative for historical claims.
3. **If the research state file conflicts with a VALIDATED_FACT in the vault, the vault takes precedence.** The state file is a summary layer, not the source of truth.
4. **Do not rely solely on the research state file for deep research.** For tasks requiring more than a session summary, read primary evidence from the vault.

### Writing Rules

5. **The research state file must only be written via `tools/research_state_writer.py`.** Direct editing by agents is prohibited — it is a system-generated file.
6. **Agents must not write directly to `runtime/research_state/`.** All writes must go through the designated tool.
7. **Research state updates must be operator-approved or part of an explicitly scoped task output.** Autonomous state updates without task scope are prohibited.
8. **The research state file must not contain secrets.** No API keys, wallet addresses, or credential fragments — even masked or partial.

### Content Rules

9. **Research state content must be conservative.** It should summarize what is known with confidence, flag open hypotheses, and note open contradictions.
10. **Research state must not promote hypotheses as facts.** Use clear labels: VALIDATED_FACT, HYPOTHESIS, NEEDS_EVIDENCE.
11. **Research state must reference its last update date and the session that produced it.**
12. **Open contradictions from [[CONTRADICTION_RULES]] should be noted in the research state if they affect current research direction.**
13. **Research state must note current phase and phase gate status.** Example: "Phase 1 active. Phase 2 gate: NEEDS_EVIDENCE."

### Research State vs. Vault

| Aspect | Research State File | Obsidian Vault |
|--------|---------------------|----------------|
| Purpose | Compact current context | Deep knowledge base |
| Update frequency | Per session or task | Per new evidence |
| Permanence | Ephemeral (overwritten) | Persistent |
| Evidence level | Summary only | Full evidence with citations |
| Who writes | `research_state_writer.py` | Agent (via task) |

### Research State for Agent Startup

The recommended agent startup sequence (from `shared_ai_bootstrap`):
1. Read `START_HERE_FOR_ALL_AGENTS.md`
2. Read `PROJECT_DISCOVERY_REPORT.md`
3. Read `runtime/research_state/latest_research_state.md` (if task requires it as the 3rd file)

Reading more than 3 files at startup requires operator approval.

## Inputs

- Paper session JSONL outputs (via offline tools)
- Backtest results (if relevant to current research)
- Operator task output scope
- Open contradictions from `12_CONTRADICTIONS/`
- Phase gate status from [[OPERATOR_WORKFLOW]]

## Outputs

- Updated `runtime/research_state/latest_research_state.md` (via `tools/research_state_writer.py`)
- Session-scoped research summary for operator review
- Context file for next research task startup

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Agent writes directly to `runtime/research_state/` | File format corruption; system read failures | Enforce tool-only write rule |
| Research state treated as authoritative history | Stale summaries drive wrong decisions | Always verify against vault facts for historical claims |
| Hypothesis promoted to fact in research state | False belief propagates to next agent startup | Enforce label discipline in state writer outputs |
| Research state contains secrets | Credential exposure via a frequently-read file | Audit state file content before writing |
| State file not updated after productive session | Next agent starts without current context | Include state update in task completion checklist |

## Related Links

- [[KNOWLEDGE_BASE_RULES]]
- [[EVIDENCE_PROMOTION_RULES]]
- [[CONTRADICTION_RULES]]
- [[OPERATOR_WORKFLOW]]
- [[AGENT_EXECUTION_RULES]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Review [[MARKET_MEMORY_RULES]] for rules governing how recurring market conditions and patterns are recorded and maintained separately from general research state.
