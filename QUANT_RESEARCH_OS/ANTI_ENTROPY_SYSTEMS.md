# Anti-Entropy Systems

**Authority:** Research governance only.  
**Parent:** [[RESEARCH_OS_TOPOLOGY]] · [[MEMORY_GROWTH_POLICY]]  
**Created:** 2026-05-23

---

## Why this document exists

**Cognition entropy** is the gradual loss of semantic integrity in AI-assisted research: duplicates, drift, silent promotion, and ungoverned growth. This document names enemies, maps controls, and defines **when entropy is winning**.

Success metric:

> Can the system evolve safely and remain understandable after years of continuous AI-assisted growth?

---

## Primary enemies

| Enemy | Symptom | Primary control |
|-------|---------|-----------------|
| Cognition entropy | Unreadable vault; no one knows source of truth | `QUANT_RESEARCH_OS/` stack |
| Duplicate entities | Two ids, one concept | [[ENTITY_GOVERNANCE]] |
| Semantic duplication | Same rule in 20 notes | Link topology; amend one doc |
| Contradiction drift | Both frames active, neither recorded | [[CONTRADICTION_POLICY]] |
| Ontology explosion | `SESSION_06H`…`SESSION_23H` in `17_` | Capacity cap + WATCH-only hours |
| Memory debt | Many session notes, zero replay hooks | Debt metrics + Plane B floor |
| Baseline pollution | Opening frame competes as P0 | `BASELINE_LAYER` + `BASELINE_PRESSURE` |
| Ungoverned graph growth | 100+ refs per frontier | [[FRONTIER_TOPOLOGY]] caps |
| Recursive AI hallucination loops | Synthesis on synthesis | Hermes path requirement |
| Invalid truth promotion | `FACT` without gate | [[GOVERNANCE_RULES]] |
| Weak-signal contamination | Weak signals drive strategy narrative | Replay floor; never P0 weak-signal |

---

## Control systems (stack)

```text
Layer 0  GOVERNANCE_RULES          — prohibitions + authority
Layer 1  RESEARCH_OS_TOPOLOGY     — entities, capacity, debt, pressure, lineage
Layer 2  ENTITY_GOVERNANCE         — promote / retire gates
Layer 3  MEMORY_GROWTH_POLICY      — growth brakes
Layer 4  CONTRADICTION_POLICY       — visible conflict
Layer 5  FRONTIER_TOPOLOGY          — capped pressure zones
Layer 6  DECISION_MEMORY_ARCHITECTURE — durable operator choices
Layer 7  COGNITION_LAYER_POLICY     — Hermes bounds
Layer 8  ANTI_ENTROPY_SYSTEMS       — this map
```

**Downstream instrumentation:** `RESEARCH_STATE.md` field contract.

---

## Metric dashboard (entropy thermometers)

| Metric | Entropy signal |
|--------|----------------|
| `ENTITY_CAPACITY` | `FULL` / `BREACH` |
| `GLOBAL_MEMORY_DEBT` | Rising 2+ sprints |
| `ENTITY_MEMORY_DEBT` | Localized spike |
| `ENTITY_PRESSURE` | `HIGH` / `CRITICAL` |
| `PRESSURE_ACTION` | Not `CONTINUE` |
| `BASELINE_PRESSURE` | `HIGH` |
| `GLOBAL_GOVERNANCE_PRESSURE` | `HIGH` / `CRITICAL` |
| Open contra count | ↑ without resolution |
| Active frontier count | > 5 |
| Duplicate note rate | Semantic health failures |

---

## Automatic responses (topology)

| Condition | Response |
|-----------|----------|
| `ENTITY_CAPACITY = FULL` | Demote/retire before promote |
| `ENTITY_PRESSURE = CRITICAL` | `RETIRE_OR_CONTRA_REVIEW` |
| `GLOBAL_MEMORY_DEBT` > pressure | Enforce Plane B ratio upper bound |
| `BASELINE_PRESSURE = HIGH` | Block entity `STABLE`; contra review |
| Frontier cap exceeded | Merge or resolve oldest pressured frontier |
| Synthesis loop detected | Stop Hermes; require evidence path |

---

## Cognition bottlenecks (future)

| Bottleneck | Early sign | Mitigation |
|------------|------------|------------|
| Operator review queue | `CAPTURED_PROPOSALS/` depth | Batch review; reject fast |
| Replay attach latency | Entity debt | Targeted Plane B |
| Index drift | Compact state wrong | Regenerate from `RESEARCH_STATE` |
| Graph recompute cost | Slow health checks | Derived layer regeneration policy |
| Cross-repo mirror | Polymarket docs ≠ vault | Vault canonical |

---

## Graph collapse risks

**Graph collapse:** few nodes absorb all references; navigation becomes meaningless.

Controls:

- Frontier caps
- Regenerate summaries from index
- No new `FRONTIER_*` without merge check
- Decision graph links only on state transitions

---

## Ontology explosion risks

**Ontology explosion:** canonical registry grows without retirement.

Controls:

- `max_canonical_session_entities = 3`
- WATCH in tables only
- `RETIRED` + `SESSION_LINEAGE`
- `ENTITY_CAPACITY` visible before promote

---

## What not to do under entropy pressure

- Add more layers (`HISTORICAL_LAYER`, …)
- Create “temporary” duplicate topology in Obsidian
- Speed up by skipping replay floor
- Let AI mint entities to “organize faster”
- Promote to `STABLE` to “close out” contra

---

## Hygiene rituals

| Ritual | Frequency |
|--------|-----------|
| Update `RESEARCH_STATE` metrics | Each sprint |
| Plane B replay floor | Each sprint |
| Topology amend before vault rule scatter | Each structural change |
| Semantic health on canonical ids | Monthly |
| Frontier merge review | On cap pressure |
| Retirement audit | On `FULL` capacity |

---

## Related

- [[SKILL]] — how Cursor should think
- [[RESEARCH_OS_TOPOLOGY]]
- `obsidian_quant_research_os/17_CANONICAL_ENTITIES/ENTITY_REPLAY_STARVATION.md`
- `obsidian_quant_research_os/17_CANONICAL_ENTITIES/ENTITY_CONTINUITY_DRIFT.md`
