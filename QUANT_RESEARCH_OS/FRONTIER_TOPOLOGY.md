# Frontier Topology

**Authority:** Research governance only.  
**Parent:** [[ENTITY_GOVERNANCE]] · [[ANTI_ENTROPY_SYSTEMS]]  
**Created:** 2026-05-23

---

## Why this document exists

**Frontiers** are organized uncertainty zones—where research pressure concentrates without becoming canonical session pockets or facts. Ungoverned frontiers become **graph collapse nodes**: hundreds of references, no resolution path.

This document defines frontier **identity**, **caps**, and **relationship to session entities and decision memory**.

---

## What a frontier is

| Property | Frontier | Session pocket |
|----------|----------|----------------|
| Question | Cross-cutting gap (“observability”, “EV blindness”) | Hour/regime specific |
| Id pattern | `FRONTIER_*` | `SESSION_*` |
| Capacity | Capped active set | max 3 active |
| Promotion target | Decision or audit resolution | Entity lifecycle stages |
| Trading authority | None | None |

Examples (existing vault):

```text
FRONTIER_OBSERVABILITY
FRONTIER_LIFECYCLE_TIMING
FRONTIER_CONTINUITY_GAPS
FRONTIER_EV_BLINDNESS
FRONTIER_CONTRADICTION_PRESSURE
```

---

## Frontier layers

```text
EMERGENT_FRONTIER     → newly detected pressure (Hermes / bridge synthesis)
ACTIVE_FRONTIER       → under investigation; linked tasks
PRESSURED_FRONTIER    → high reference count + open decisions
RESOLVED_FRONTIER     → operator closure; archive pointers
```

Do not add extra filesystem layers—use **tags and index entries** only.

---

## Caps (anti-explosion)

| Cap | Value | Rationale |
|-----|-------|-----------|
| Max **active** frontiers under simultaneous P0/P1 | 5 | Operator attention limit |
| Max new frontiers per sprint | 1 | Prevent AI minting |
| Max emergent notes per frontier per sprint | 3 | Prevent graph bloat |

New `FRONTIER_*` requires:

1. Check existing frontier index (`53_GRAPH_INTELLIGENCE/`, bridge syntheses)
2. Link to `ENTITY_*` or evidence path
3. Operator ack if not merge into existing frontier

---

## Frontier ↔ session topology

```text
SESSION_* (where/when edge may live)
    ↓ produces evidence
FRONTIER_* (what systemic gap blocks understanding)
    ↓ surfaces proposals
57_DECISION_MEMORY (durable operator choice)
```

- Session matrix answers **pocket survivability**
- Frontier answers **why pockets still fail to promote** (observability, EV lineage, timing)

Do not duplicate session hour tables inside frontier notes—link `SESSION_*` audits.

---

## Frontier pressure (derived)

| Signal | Meaning |
|--------|---------|
| Reference count spike | `PRESSURED_FRONTIER` |
| Linked open decisions ≥ 3 | Review for merge or archive |
| Contradiction with session frame | Route to [[CONTRADICTION_POLICY]] |
| No new evidence in 2 sprints | `RESOLVED_FRONTIER` candidate |

Optional dashboard field:

```yaml
frontier_pressure:
  FRONTIER_OBSERVABILITY: MEDIUM
```

---

## Graph intelligence rules

- Graph nodes must reference `FRONTIER_*` or `canonical_id`, not prose titles alone
- Prefer **regenerate** graph summaries from canonical index over duplicating node lists in new notes
- `53_GRAPH_INTELLIGENCE/` is **derived layer**—never source-of-truth over topology docs

---

## Hermes and bridge syntheses

- Bridge syntheses (`50_EXTERNAL_RESEARCH/.../bridge_syntheses/`) may propose frontier links
- Must list `matched_internal_entities` using `FRONTIER_*` / `ENTITY_*` ids
- No autonomous frontier creation without index check

See [[COGNITION_LAYER_POLICY]].

---

## Retirement

Frontiers do not use `SESSION_*` retirement—they **resolve** or **archive**:

```text
ACTIVE → RESOLVED → ARCHIVE pointer in FRONTIER index
```

Preserve note history; mark `frontier_status: RESOLVED` in index.

---

## Scaling risks

| Risk | Control |
|------|---------|
| Reference explosion | Cap emergent notes; periodic graph health |
| Frontier duplication | Merge map in `90_MASTER_INDEX` |
| Frontier as shadow facts | Never label `FACT`; use decision memory |
| AI frontier spam | 1 new frontier / sprint max |

---

## Related

- `obsidian_quant_research_os/53_GRAPH_INTELLIGENCE/GRAPH_INTELLIGENCE_INDEX.md`
- [[DECISION_MEMORY_ARCHITECTURE]]
- [[MEMORY_GROWTH_POLICY]]
