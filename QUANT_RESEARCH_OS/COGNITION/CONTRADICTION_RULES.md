# CONTRADICTION_RULES — Handling Conflicting Evidence

**Layer:** Phase 3 Governance / Cognition
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the rules for identifying, recording, and resolving contradictions between evidence items in the knowledge base. Unresolved contradictions are a normal state in research; the goal is not to force resolution but to make conflicts explicit, trackable, and available for operator review.

## Scope

All notes in `obsidian_quant_research_os/` and all research outputs in `QUANT_RESEARCH_OS/`. Applies to all agents and the human operator.

## Rules

### Contradiction Detection

1. **An agent that identifies a contradiction must not silently discard either claim.** Both sides must be preserved.
2. **A contradiction exists when two evidence items make mutually inconsistent claims about the same system behavior, market condition, or metric.**
   - Example: Note A claims "EV threshold blocks all entries below 0.03" while Note B's replay log shows entries with EV of 0.025.
3. **A contradiction also exists when a new observation invalidates a previously VALIDATED_FACT.**
4. **Surface-level disagreements that can be explained by different time windows, conditions, or regimes are not contradictions — they are context-scoped claims.** Document the scope difference clearly.

### Contradiction Recording Format

Every contradiction must be recorded in `obsidian_quant_research_os/12_CONTRADICTIONS/` with the following structure:

```markdown
# CONTRADICTION: <short title>

**Opened:** YYYY-MM-DD
**Status:** OPEN | RESOLVED | SCOPE_SCOPED
**Opened by:** <agent name or operator>

## Claim A
Source: [[NOTE_A]]
Claim: <exact claim>
Evidence tier: Primary | Secondary | Tertiary

## Claim B
Source: [[NOTE_B]]
Claim: <exact claim>
Evidence tier: Primary | Secondary | Tertiary

## Analysis
<What is actually in conflict. What would need to be true for both to be correct.>

## Resolution (fill when resolved)
Resolution: <how it was resolved>
Surviving claim: [[NOTE_WITH_SURVIVING_CLAIM]]
Demoted note: [[NOTE_BEING_DEMOTED]]
```

5. **All contradiction records must be dated when opened.**
6. **All contradiction records must be assigned a status: OPEN, RESOLVED, or SCOPE_SCOPED.**
   - `OPEN`: contradiction identified but not yet resolved.
   - `RESOLVED`: one claim has been determined correct; the other is demoted.
   - `SCOPE_SCOPED`: both claims are correct but under different conditions (document the scope boundary).

### Contradiction Escalation

7. **Contradictions involving VALIDATED_FACTs must be escalated to the operator.** An agent cannot autonomously demote a validated fact.
8. **Contradictions open for more than 14 days without operator review should be flagged in the operator dashboard (NEEDS_EVIDENCE for dashboard mechanism).**
9. **Contradictions that affect an approval gate decision (e.g., paper-to-live advancement) block that gate until resolved.**

### Resolution Rules

10. **Resolution must be evidence-driven, not opinion-driven.** The surviving claim must have higher-tier evidence (see [[EVIDENCE_PROMOTION_RULES]] tier definitions).
11. **When evidence tiers are equal, prefer more recent primary evidence** (more recent JSONL session > older backtest).
12. **Do not resolve contradictions by deleting either note.** Demote the losing note to `99_ARCHIVE/` with a link to the contradiction record and the resolution date.
13. **Resolution must update all notes that cited the demoted claim.** Check backlinks before closing a contradiction.

### Non-Contradiction Patterns

The following are NOT contradictions and should not be filed as such:

| Pattern | How to Handle |
|---------|--------------|
| Two observations from different market regimes | Scope-tag both claims with regime context |
| Paper mode behavior vs. expected live behavior | Note both; live behavior is NEEDS_EVIDENCE until live evidence exists |
| Config threshold change between sessions | Document the config version; both observations are correct for their session |
| Tool output differs from log raw data | Investigate tool logic; likely a tool-level bug, not a contradiction |

## Inputs

- Research notes from `obsidian_quant_research_os/01_FACTS/`, `02_HYPOTHESES/`, `04_REPLAY/`
- JSONL analysis outputs
- Backtest result data
- Operator review decisions

## Outputs

- Contradiction records in `12_CONTRADICTIONS/`
- Demoted notes in `99_ARCHIVE/`
- Resolution records with surviving claim citations
- Operator escalation flags for gated contradictions

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Contradiction silently discarded | Both conflicting beliefs persist; one drives wrong decisions | Every contradiction must be recorded |
| Agent autonomously demotes VALIDATED_FACT | Knowledge base integrity lost without operator oversight | Escalate all VALIDATED_FACT contradictions to operator |
| Contradiction resolved by opinion | Weaker claim survives; evidence integrity lost | Evidence tier must govern resolution |
| Contradiction not propagated to citing notes | Demoted claim still cited as valid in other notes | Check backlinks before closing contradiction |
| Stale open contradictions | Unresolved conflicts accumulate; knowledge base navigability degrades | Flag contradictions >14 days old in operator dashboard |

## Related Links

- [[EVIDENCE_PROMOTION_RULES]]
- [[KNOWLEDGE_BASE_RULES]]
- [[SEMANTIC_LINKING_RULES]]
- [[RESEARCH_STATE_RULES]]
- [[OPERATOR_WORKFLOW]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Review [[RESEARCH_STATE_RULES]] to understand how contradictions affect the research state summary file and when state should be updated to reflect open contradictions.
