# Contradiction Policy

**Authority:** Research governance only.  
**Parent:** [[RESEARCH_OS_TOPOLOGY]] · [[ENTITY_GOVERNANCE]]  
**Created:** 2026-05-23

---

## Why this document exists

Hidden contradictions produce **contradiction drift**: two incompatible frames both driving research. Visible contradictions are **governance assets**—they force review before promotion.

This policy defines how conflicts enter the system, how they are scored, and how they resolve **without** deleting history or mutating runtime.

---

## Contradiction types

| Type | Parties | Example |
|------|---------|---------|
| **Session vs session** | `SESSION_A` vs `SESSION_B` | 09h10h pocket vs 16h practical rank |
| **Session vs baseline** | `SESSION_*` vs `BASELINE_OPENING_SCAN` | Opening frame vs session-conditioned lifecycle |
| **Session vs frame** | `SESSION_*` vs `ENTITY_SESSION_REGIME_FRAME` | Pocket stable but global posture `EDGE_WEAKENING` |
| **Evidence vs claim** | Replay summary vs hypothesis note | Weak signal contradicted by later audit |
| **Decision vs evidence** | `ACCEPTED` decision vs new audit | Requires `INVALIDATED` path |
| **Frontier vs frontier** | `FRONTIER_*` vs `FRONTIER_*` | Competing continuity narratives |

---

## Visibility requirements

Every material conflict must produce **one** of:

1. Contradiction record (vault contra workflow / `CONTRADICTION_REVIEW` task)
2. Disconfirmation note in `06_MICROSTRUCTURE/` with `contra_targets: [canonical_ids]`
3. Decision Memory proposal in `CAPTURED_PROPOSALS/` with explicit conflict summary

**Forbidden:** silent overwrite of earlier note; deleting the losing side.

---

## Scoring inputs (topology)

### Entity pressure

Open contradictions involving `SESSION_*` contribute to `ENTITY_PRESSURE` (see [[RESEARCH_OS_TOPOLOGY]]).

### Baseline pressure

```text
baseline_contra_count
baseline_drift_count
session_divergence_count
→ BASELINE_PRESSURE: LOW | MEDIUM | HIGH
```

| BASELINE_PRESSURE | Effect |
|-------------------|--------|
| LOW | Baseline append only |
| MEDIUM | Next matrix update must link contra note |
| HIGH | Block `CONFIRMED`→`STABLE`; bump global pressure one band |

### Canonical registry

`ENTITY_CONTRADICTION_PRESSURE` in `17_CANONICAL_ENTITIES/` — alias for systemic contra load.

---

## Resolution paths (research only)

| Path | When | Outcome |
|------|------|---------|
| **Disconfirmation** | Evidence weakens one side | Update audit; no promotion |
| **Frame shift** | Global posture changes (e.g. opening → session regime) | Retire old P0 question; baseline `BASELINE_ONLY` |
| **Entity retire** | Contra wins against pocket | `RETIRED` + lineage |
| **Operator decision** | Durable choice needed | Decision Memory `ACCEPTED` / `REJECTED` / `INVALIDATED` |
| **Coexist with uncertainty** | Both sides `NEEDS_EVIDENCE` | Label both; increase debt; no `STABLE` |

**None** of these authorize runtime, strategy, or execution changes.

---

## Workflow (operator-facing)

```text
Detect → Record → Score → PRESSURE_ACTION → Resolve path → Update RESEARCH_STATE
```

| Step | Owner |
|------|-------|
| Detect | Hermes, audit, or operator |
| Record | Research OS note + canonical ids |
| Score | Derived metrics (auto or manual update in `RESEARCH_STATE`) |
| Act | `PRESSURE_ACTION` from topology |
| Resolve | Operator for durable; AI prepares options only |

`TQ-CONTRA-001` class tasks stay **ready** when `BASELINE_PRESSURE` ≥ MEDIUM or open contra ≥ 1 on any active `SESSION_*`.

---

## Contradiction vs uncertainty

| | Contradiction | Uncertainty |
|---|---------------|-------------|
| Definition | Two supported directions conflict | Evidence insufficient |
| Action | Contra review, retire, or invalidate | `NEEDS_EVIDENCE`, attach replay |
| Promotion | Blocked until resolved or explicitly co-labeled | Blocked until evidence |

Do not label contradictions as mere uncertainty to avoid review.

---

## Hermes and AI synthesis

- Hermes may **surface** contradictions; may not **resolve** them into facts
- Synthesis loops must cite both sides with paths
- If synthesis repeats prior contra without new evidence → **entropy** (see [[ANTI_ENTROPY_SYSTEMS]])

---

## Related

- `COGNITION/CONTRADICTION_RULES.md` (vault phase rules)
- [[DECISION_MEMORY_ARCHITECTURE]]
- [[FRONTIER_TOPOLOGY]] — `FRONTIER_CONTRADICTION_PRESSURE`
