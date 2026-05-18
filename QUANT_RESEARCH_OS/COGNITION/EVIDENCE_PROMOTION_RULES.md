# EVIDENCE_PROMOTION_RULES — Promoting Evidence to Validated Facts

**Layer:** Phase 3 Governance / Cognition
**Created:** 2026-05-18
**Authority Level:** Research governance only. No runtime authority.

---

## Purpose

Define the formal rules and promotion ladder that governs how a raw observation or hypothesis advances to a validated fact within the knowledge base. Prevent premature fact promotion, preserve epistemic integrity, and ensure all validated facts are traceable to primary evidence.

## Scope

All knowledge created in the Obsidian vault (`obsidian_quant_research_os/`) and any research notes within the QUANT_RESEARCH_OS governance layer. Applies to all agents and the human operator.

## Rules

### Promotion Ladder

Evidence must advance through four levels before becoming a validated fact:

```
Level 0: RAW_OBSERVATION
  → A single data point, log entry, or observation. Not yet interpreted.
  → Label: NEEDS_VALIDATION

Level 1: HYPOTHESIS
  → A candidate explanation derived from one or more raw observations.
  → Label: HYPOTHESIS — must not be treated as fact.
  → Requires: at least one raw observation as source.

Level 2: SUPPORTED_HYPOTHESIS
  → A hypothesis corroborated by multiple independent observations or two or more evidence sources.
  → Label: SUPPORTED_HYPOTHESIS
  → Requires: ≥2 independent evidence sources; no active contradictions.

Level 3: VALIDATED_FACT
  → A claim confirmed by replay evidence, backtest evidence, or direct operational observation
    that has survived at least one contradiction check.
  → Label: VALIDATED_FACT
  → Requires: primary evidence (JSONL log or backtest result); contradiction check passed;
    operator review (or explicit research task completion).
```

### Promotion Rules

1. **No skipping levels.** A raw observation cannot become a validated fact in one step.
2. **Contradicted claims cannot advance.** If a contradiction is open against a claim (see [[CONTRADICTION_RULES]]), promotion is blocked until the contradiction is resolved or the claim is revised.
3. **Operator review required for VALIDATED_FACT.** An agent cannot self-promote a claim to VALIDATED_FACT. The operator must either approve or the research task output must explicitly reach that conclusion with full evidence citation.
4. **Evidence citations are mandatory.** Every claim at Level 1 and above must include a citation block: `Source: <file path or log channel>, <date or entry ID>`.
5. **Mark uncertainty explicitly.** Claims that cannot advance due to missing evidence must remain at their current level with `NEEDS_EVIDENCE` annotation.
6. **Do not demote without reason.** A VALIDATED_FACT may only be demoted (back to SUPPORTED_HYPOTHESIS or below) if new contradictory evidence emerges. Document the demotion in [[CONTRADICTION_RULES]] format.

### Evidence Quality Tiers

| Tier | Description | Example |
|------|-------------|---------|
| Primary | Direct observation from system logs or backtest output | JSONL trade journal entry; `backtest_summary.json` result |
| Secondary | Analysis derived from offline tools applied to primary evidence | `tools/session_runtime_evaluator.py` output |
| Tertiary | Inference from documentation or module headers | Behavioral claim derived from `PROJECT_DISCOVERY_REPORT.md` |
| Unsupported | No traceable source | Must be labeled `NEEDS_EVIDENCE` — cannot advance past Level 0 |

VALIDATED_FACT requires at minimum Tier 1 (primary) or Tier 2 (secondary) evidence.

### Promotion Checklist

Before promoting any claim:

- [ ] Is the evidence citation complete (source, date, entry)?
- [ ] Are there ≥2 independent sources for Level 2+?
- [ ] Is there an active contradiction? (Check [[CONTRADICTION_RULES]])
- [ ] Has the claim been reviewed in context of related facts?
- [ ] For VALIDATED_FACT: has operator reviewed or has the research task explicitly concluded this?

## Inputs

- Raw observations from JSONL logs (via offline tools)
- Backtest results from `backtest_results/polymarket_5m/`
- Research session notes
- Contradiction records from [[CONTRADICTION_RULES]]
- Operator review decisions

## Outputs

- Promoted facts in the Obsidian vault under `01_FACTS/`
- Hypotheses under `02_HYPOTHESES/`
- Non-edge findings under `03_NON_EDGE/`
- Contradiction records under `12_CONTRADICTIONS/`

## Failure Modes

| Failure | Consequence | Mitigation |
|---------|-------------|------------|
| Hypothesis promoted directly to fact | False belief in knowledge base drives wrong decisions | Enforce ladder; block promotion without evidence citation |
| Contradiction ignored during promotion | Contradictory claims coexist as facts | Always check [[CONTRADICTION_RULES]] before Level 3 promotion |
| Evidence citation fabricated | Untraceable fact; erodes knowledge base integrity | All citations must be verifiable against readable files |
| VALIDATED_FACT demoted without documentation | Knowledge base history lost | Document all demotions in [[CONTRADICTION_RULES]] |

## Related Links

- [[KNOWLEDGE_BASE_RULES]]
- [[CONTRADICTION_RULES]]
- [[RESEARCH_STATE_RULES]]
- [[RESEARCH_DOCTRINE]]
- [[SAFETY_GOVERNANCE]]
- [[MASTER_QUANT_OS_INDEX]]

## Next Action

Review [[KNOWLEDGE_BASE_RULES]] to understand how facts, hypotheses, and non-edge findings are organized and maintained in the knowledge base.
