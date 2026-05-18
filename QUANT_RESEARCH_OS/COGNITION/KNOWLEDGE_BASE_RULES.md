# KNOWLEDGE_BASE_RULES — Knowledge Base Integrity Rules

**Layer:** Phase 3 Governance / Cognition
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the rules for maintaining integrity, organization, and quality of the Obsidian research vault and all knowledge assets within the QUANT_RESEARCH_OS governance layer. Prevent knowledge drift, duplication, and stale information from degrading research quality.

## Scope

The Obsidian vault at `obsidian_quant_research_os/` and all governance documents in `QUANT_RESEARCH_OS/`. Applies to all agents and the human operator.

## Rules

### Organization Rules

1. **Facts go in `01_FACTS/`.** Only VALIDATED_FACT level claims belong here. See [[EVIDENCE_PROMOTION_RULES]].
2. **Hypotheses go in `02_HYPOTHESES/`.** All Level 1 and Level 2 claims that have not yet been validated.
3. **Non-edge findings go in `03_NON_EDGE/`.** Findings that appear not to produce a trading edge, with evidence.
4. **Replay evidence goes in `04_REPLAY/`.** Notes derived from replay analysis tools.
5. **Lifecycle evidence goes in `05_LIFECYCLE/`.** Trade state, position lifecycle, and continuity evidence.
6. **Microstructure notes go in `06_MICROSTRUCTURE/`.** Orderbook, liquidity, latency, and market structure observations.
7. **Market memory goes in `07_MARKET_MEMORY/`.** Recurring conditions and market pattern notes (see [[MARKET_MEMORY_RULES]]).
8. **Contradictions go in `12_CONTRADICTIONS/`.** All unresolved conflicts between evidence items (see [[CONTRADICTION_RULES]]).

### Duplication Prevention

9. **Before creating a new note, search for an existing note covering the same topic.** Use the vault index or grep before creating.
10. **If a similar note exists, update it rather than creating a duplicate.** Two notes covering the same fact degrade navigability and create contradiction risk.
11. **Merge notes when scope converges.** If two hypotheses lead to the same conclusion, merge them with full evidence attribution.
12. **Archive superseded notes to `99_ARCHIVE/`.** Do not delete — archive with a dated header and link to the replacement.

### Currency Rules

13. **Notes must be dated.** All notes must include a `Created:` or `Updated:` date at the top.
14. **Stale notes must be flagged.** Notes not updated in more than 30 days that reference dynamic system state should be marked `STALE — verify before use`.
15. **Research state is ephemeral.** `runtime/research_state/latest_research_state.md` is a compact, frequently-overwritten summary. Do not treat it as a long-term fact record.

### Link Integrity

16. **All wikilinks must resolve.** Before publishing a note, verify all `[[wikilinks]]` point to existing notes. Non-resolving links must be marked `NEEDS_NOTE`.
17. **Backlinks must be consistent.** If note A links to note B, note B should ideally link back to note A or to a common parent.
18. **See [[SEMANTIC_LINKING_RULES]] for linking conventions.**

### Quality Rules

19. **Notes must be factual and conservative.** Do not invent behavioral claims about the trading system beyond what is documented in `PROJECT_DISCOVERY_REPORT.md` or observable in read-allowed logs.
20. **Uncertainty must be explicit.** Use `NEEDS_EVIDENCE`, `HYPOTHESIS`, or `NEEDS_VALIDATION` labels consistently.
21. **Evidence citations must be complete.** Format: `Source: <relative path from workspace root>, <date or entry ID>`.
22. **Notes must not contain secrets.** No API keys, private keys, wallet addresses, or credential fragments — even as examples.

### Knowledge Base Health Metrics

The following conditions indicate a degraded knowledge base (NEEDS_EVIDENCE — specific thresholds not yet measured):

- Notes in `01_FACTS/` without primary evidence citations
- Open contradictions in `12_CONTRADICTIONS/` older than 14 days without operator review
- Hypothesis notes in `02_HYPOTHESES/` older than 30 days without update
- Broken wikilinks not marked `NEEDS_NOTE`

## Inputs

- JSONL analysis outputs from offline tools
- Backtest results
- Operator-directed research tasks
- Contradiction records from [[CONTRADICTION_RULES]]
- Promotion records from [[EVIDENCE_PROMOTION_RULES]]

## Outputs

- Organized, navigable, evidence-grounded knowledge base
- Clean vault index via `90_MASTER_INDEX/`
- Research summaries suitable for operator review
- Escalation flags for stale, broken, or contradicted knowledge

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Duplicate notes created | Navigation degrades; contradictions multiply | Search before create; merge when overlap found |
| Stale notes treated as current | Outdated beliefs drive wrong research | Date all notes; flag notes older than 30 days |
| Unsupported claims in `01_FACTS/` | False facts propagate through research | Enforce [[EVIDENCE_PROMOTION_RULES]] before promotion |
| Secrets in notes | Credential exposure | Notes must never contain credential material |
| Broken wikilinks | Navigation dead ends; missed context | Verify links before note publication |

## Related Links

- [[EVIDENCE_PROMOTION_RULES]]
- [[SEMANTIC_LINKING_RULES]]
- [[CONTRADICTION_RULES]]
- [[RESEARCH_STATE_RULES]]
- [[MARKET_MEMORY_RULES]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Read [[SEMANTIC_LINKING_RULES]] to understand how to use Obsidian wikilinks and cross-references correctly within this knowledge base.
