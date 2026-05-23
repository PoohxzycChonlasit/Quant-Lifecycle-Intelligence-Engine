# Cognition Layer Policy (Hermes)

**Authority:** Research governance only.  
**Parent:** [[GOVERNANCE_RULES]] · [[MEMORY_GROWTH_POLICY]]  
**Created:** 2026-05-23

---

## Why this document exists

**Hermes** is Layer 3: synthesis, weak-signal emergence, graph linkage, operator-facing summaries. Without policy, Hermes becomes a **truth-making chatbot** or a **runtime backdoor**.

This document bounds Hermes relative to Research OS, Decision Memory, and the protected runtime.

---

## Architecture position

```text
Layer 1  Runtime Engine          (sibling repo — forbidden mutation)
Layer 2  Research OS              (vault + QUANT_RESEARCH_OS)
Layer 3  Hermes Cognition         (hermes_research_worker — this policy)
Layer 4  Operator Review          (final durable authority)
```

```text
Runtime logs/reports → read-only evidence
        ↓
Research notes / audits
        ↓
Hermes synthesis (bounded)
        ↓
Proposals + graph links + compact state
        ↓
Operator review → Decision Memory
```

**One-way:** no Hermes output written to runtime-read paths.

---

## Hermes may

| Action | Constraint |
|--------|------------|
| Read bounded approved paths | Per task skill + retrieval limits |
| Summarize evidence | Preserve uncertainty labels |
| Emit weak-signal candidates | Not facts |
| Capture decision proposals | `DRAFT` / `CAPTURED_PROPOSALS` only |
| Enrich decision graph links | Canonical ids required |
| Update compact research state | Research-only fields |
| Route to task skills | `SKILL_ROUTING_PROTOCOL` |
| Format Telegram / operator summaries | No secrets, no trade instructions |

---

## Hermes must not

| Forbidden | Reason |
|-----------|--------|
| Execute trades (paper or live) | Runtime authority |
| Mutate strategy, replay code, wallet, risk | Runtime authority |
| Promote to `FACT` or `ACCEPTED` autonomously | Operator authority |
| Broad vault rewrite | Entropy + safety |
| Mint `SESSION_*` beyond capacity | [[ENTITY_GOVERNANCE]] |
| Resolve contradictions by deleting losers | [[CONTRADICTION_POLICY]] |
| Run replay jobs unless explicitly scoped research task | Replay ≠ authorization |
| Read `.env` or credentials | Secret exposure |

---

## Inputs (approved classes)

- `obsidian_quant_research_os/` — bounded paths per task
- `QUANT_RESEARCH_OS/` — governance docs
- `shared_ai_bootstrap/` — startup discipline
- Runtime repo — **read-only** log/report paths when operator scopes evidence mapping
- Prior Hermes runtime state — `hermes_research_worker/runtime/` (research state only)

---

## Outputs (approved classes)

| Output | Destination |
|--------|-------------|
| Research summaries | Operator channel or designated report paths |
| Decision captures | `57_DECISION_MEMORY/CAPTURED_PROPOSALS/` |
| Graph enrichment | `decision_memory_graph`, indexes |
| Compact state deltas | `QUANT_OS_COMPACT_STATE.md` sections (when tasked) |
| Task queue hints | Advisory only—operator confirms |

Every output includes: evidence basis, uncertainty, safety block, canonical ids where applicable.

---

## Weak-signal emergence

Hermes may **label** weak signals for operator and replay floor—it may not **close** them.

```text
weak signal → replay hook (Plane B) → REPLAY_VALIDATED (claim level) → operator → FACT (separate)
```

After synthesis burst: update `GLOBAL_MEMORY_DEBT` / `ENTITY_MEMORY_DEBT` in `RESEARCH_STATE.md`.

---

## Assisting Hermes safely (Cursor / operator)

1. Provide explicit file list (≤ retrieval budget)
2. Pass `canonical_id` targets, not prose aliases
3. State allowed write targets before run
4. Review captures before `UNDER_REVIEW`
5. Never instruct “promote to fact” or “change strategy based on this”

---

## Failure modes

| Failure | Detection | Response |
|---------|-----------|----------|
| Synthesis loop | Same proposal id regenerated | Block; require new evidence path |
| Hallucinated paths | Path not in workspace | Reject output |
| Runtime bleed | Writes under Polymarket repo | Revert; safety incident note |
| Entity spam | New `SESSION_*` without gate | Reject; [[ENTITY_GOVERNANCE]] |
| Truth collapse | `FACT` language without gate | Relabel `NEEDS_EVIDENCE` |

---

## Related

- `hermes_research_worker/README.md`
- `shared_ai_bootstrap/GBRAIN_ARCHITECTURE.md`
- [[DECISION_MEMORY_ARCHITECTURE]]
- `AI_RUNTIME/AGENT_EXECUTION_RULES.md`
