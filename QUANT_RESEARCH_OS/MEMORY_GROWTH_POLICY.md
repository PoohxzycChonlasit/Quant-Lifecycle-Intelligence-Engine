# Memory Growth Policy

**Authority:** Research governance only.  
**Parent:** [[RESEARCH_OS_TOPOLOGY]] · [[ANTI_ENTROPY_SYSTEMS]]  
**Created:** 2026-05-23

---

## Why this document exists

Unbounded memory growth produces **cognition entropy**: duplicate notes, untraceable claims, and replay starvation. This policy defines **how memory may grow** without sacrificing semantic integrity.

Goal:

```text
maximum sustainable intelligence growth
minimum cognition entropy
```

---

## Memory planes

| Plane | Location | Growth character |
|-------|----------|------------------|
| **Observation** | `06_MICROSTRUCTURE/`, research reports | High volume; WATCH hours unlimited in tables |
| **Canonical** | `17_CANONICAL_ENTITIES/` | Low volume; hard caps |
| **Frontier** | `52_*` / `FRONTIER_*` notes | Medium; capped active frontiers |
| **Decision** | `57_DECISION_MEMORY/` | Low; state-machine controlled |
| **Graph** | `53_GRAPH_INTELLIGENCE/` | Derived; regenerate don't duplicate |
| **Dashboard** | `00_DASHBOARD/` | Small; metrics not narratives |
| **gBrain categories** | future `people/`, `concepts/`, etc. | Advisory; no autonomous ingestion |

---

## Growth rules

### 1. Write observation first, canonicalize later

New hour buckets and hypotheses live in **matrices and audit notes** until promotion gates pass (see [[ENTITY_GOVERNANCE]]).

### 2. One concept, one canonical id

Before creating a note, search `17_CANONICAL_ENTITIES/` and frontier index. **Update and link** instead of duplicate.

### 3. Memory debt is a growth brake

From [[RESEARCH_OS_TOPOLOGY]]:

```text
GLOBAL_MEMORY_DEBT
ENTITY_MEMORY_DEBT(<canonical_id>)
```

When debt exceeds pressure thresholds, **stop expanding** session-tagged outputs for stressed entities until replay hooks attach.

Maturity-scaled minimum replay intake (Plane B):

| evidence_posture | Session : replay floor |
|------------------|------------------------|
| `EDGE_WEAKENING` | 70 : 30 |
| `SESSION_REGIME` | 60 : 40 |
| `REPLAY_VALIDATED` ≥ 1 | 50 : 50 |

Replay floor is **minimum**, not optional at zero debt forever.

### 4. Synthesis bursts require debt accounting

After Hermes or multi-note sprint, increment debt counters in `RESEARCH_STATE.md` and schedule Plane B before next P0 session expansion.

### 5. No autonomous memory categories

gBrain folders (`people/`, `concepts/`, …) are **architecture placeholders**. Population requires operator-scoped task and [[COGNITION_LAYER_POLICY]] compliance.

### 6. Archive instead of delete

Retired entities, invalidated decisions, and superseded frames move to **logical `ARCHIVE_LAYER`**—files remain addressable.

---

## Allowed growth accelerators

| Accelerator | Condition |
|-------------|-----------|
| Session matrix update | Tri-pocket active; capacity not `FULL` or displacement planned |
| Disconfirmation note | Linked to `SESSION_*` or `BASELINE_OPENING_SCAN` |
| Replay hook attachment | Clears entity or global debt |
| Frontier synthesis | Under [[FRONTIER_TOPOLOGY]] cap |
| Decision capture | Hermes `DRAFT` → operator review path only |

---

## Forbidden growth patterns

- Duplicate opening vs session narratives in two repos without canonical link
- New `SESSION_*` id when capacity `FULL`
- Bulk wikilink storms without semantic health check
- AI-generated “FACT” sections without promotion gate
- Graph nodes without `canonical_id` or `FRONTIER_*` parent
- Notes that restate full topology (link `RESEARCH_OS_TOPOLOGY` instead)

---

## Scaling risks (future)

| Risk | Mitigation |
|------|------------|
| Graph reference explosion | Frontier caps; periodic graph health skill |
| Weak-signal pile-up | Batch replay floor; never P0 weak-signal unless posture shifts |
| Cross-repo doc drift | Vault canonical; runtime docs link or mirror read-only |
| Hermes loop (synthesis on synthesis) | Require evidence path per proposal; no recursive promotion |
| Year-3 unreadability | Topology source-of-truth + `RESEARCH_STATE` contract |

---

## Hygiene cadence (advisory)

| Cadence | Action |
|---------|--------|
| Per sprint | Update debt, pressure, capacity in `RESEARCH_STATE.md` |
| Per sprint | Plane B replay floor minimum |
| Monthly | Semantic link health on canonical ids |
| On `FULL` capacity | Retirement review before any promote |
| On `CRITICAL` pressure | `PRESSURE_ACTION` before new P0 scope |

---

## Related documents

- [[ENTITY_GOVERNANCE]] — what may enter canonical registry
- [[CONTRADICTION_POLICY]] — growth when evidence conflicts
- `COGNITION/MARKET_MEMORY_RULES.md` — market memory vs trading edge
