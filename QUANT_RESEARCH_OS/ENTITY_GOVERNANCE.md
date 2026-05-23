# Entity Governance

**Authority:** Research governance only.  
**Parent:** [[RESEARCH_OS_TOPOLOGY]]  
**Created:** 2026-05-23

---

## Why this document exists

Ontology explosion is the fastest path to an unreadable Research OS. This document governs **when an hour bucket becomes a canonical entity**, how it lives, and how it exits without destroying lineage.

Numeric topology (capacity, debt, pressure) lives in [[RESEARCH_OS_TOPOLOGY]]. This document governs **process and gates**.

---

## Entity classes

| Class | Id pattern | Registry | Capacity |
|-------|------------|----------|----------|
| Session pocket | `SESSION_<BUCKET>` | `17_CANONICAL_ENTITIES/` | max 3 active |
| Pressure / continuity | `ENTITY_*` | `17_CANONICAL_ENTITIES/` | small stable set |
| Frontier | `FRONTIER_*` | vault frontier folders | see [[FRONTIER_TOPOLOGY]] |
| Baseline | `BASELINE_OPENING_SCAN` | logical `BASELINE_LAYER` | 1 primary comparator |
| Frame | `ENTITY_SESSION_REGIME_FRAME` | optional parent | not a fourth pocket |

**Never** embed `lifecycle_stage` in `SESSION_*` ids.

---

## Role vs lifecycle (orthogonal)

```yaml
canonical_id: SESSION_16H
role_class: PRACTICAL_SURVIVABLE    # what question (stable)
lifecycle_stage: CONFIRMED          # evidence maturity (changes)
```

### role_class (tri-pocket current)

| canonical_id | role_class |
|--------------|------------|
| `SESSION_09H10H` | `REGIME_LIFECYCLE` |
| `SESSION_16H` | `PRACTICAL_SURVIVABLE` |
| `SESSION_01H` | `QUALITY_TIER` |

### lifecycle_stage

```text
WATCH → CANDIDATE → CONFIRMED → STABLE → RETIRED
```

| Stage | In `17_`? | Counts toward capacity? |
|-------|-----------|-------------------------|
| WATCH | No | No |
| CANDIDATE | Yes | Yes |
| CONFIRMED | Yes | Yes |
| STABLE | Yes | Yes |
| RETIRED | Stub / archive pointer | No |

**Forbidden stage name:** `SURVIVABLE` (collides with `PRACTICAL_SURVIVABLE` role).

---

## Promotion gates

| Transition | Gate (all required unless noted) |
|------------|----------------------------------|
| → WATCH | Appears in session matrix / ranking table |
| WATCH → CANDIDATE | Operator ack; `ENTITY_CAPACITY` not `FULL` (or displacement plan); matrix row complete; `role_class` assigned |
| CANDIDATE → CONFIRMED | Pocket-specific evidence floor (dates, sample); `ENTITY_MEMORY_DEBT` ≤ warn; no open contra blocking |
| CONFIRMED → STABLE | Cross-date stability; debt = 0 for entity; `BASELINE_PRESSURE` not `HIGH` |
| Any → RETIRED | See retirement |

Promotion does **not** promote trading edge or vault `FACT`.

---

## ENTITY_CAPACITY

```text
ENTITY_CAPACITY = active / max   # max = 3 for SESSION_*
status: HEADROOM | TIGHT | FULL | BREACH
```

| Status | Rule |
|--------|------|
| `FULL` | No new `CANDIDATE` without `RETIRED` incumbent |
| `TIGHT` | Promote only with documented displacement |
| `BREACH` | Audit; fix registry before new work |

Track `ENTITY_CAPACITY` in `RESEARCH_STATE.md` to prevent **silent entity pressure**.

---

## Retirement

**RETIRED** is not WATCH. It ends active governance while preserving lineage.

```yaml
lifecycle_stage: RETIRED
retired_reason: CAPACITY_DISPLACEMENT | CONTRA_WIN | OPERATOR | FRAME_SHIFT
retired_at: <ISO date>
successor: SESSION_20H      # optional
```

**Successor lineage (bidirectional):**

```text
SESSION_01H --successor--> SESSION_20H
SESSION_20H --predecessor--> SESSION_01H
```

Rules:

- Do not delete old ids from historical notes
- Tag `entity_status: RETIRED` on new references to old work
- New active work uses successor id only

---

## ENTITY_PRESSURE and PRESSURE_ACTION

Derived per [[RESEARCH_OS_TOPOLOGY]]. Operator follows:

| Pressure | Action |
|----------|--------|
| LOW | `CONTINUE` |
| MEDIUM | `ATTACH_REPLAY` |
| HIGH | `FREEZE_ENTITY_EXPANSION` |
| CRITICAL | `RETIRE_OR_CONTRA_REVIEW` |

---

## Machine-field contract

All new notes with session governance impact should include:

```yaml
canonical_id: SESSION_16H
role_class: PRACTICAL_SURVIVABLE
lifecycle_stage: CONFIRMED
entity_status: active | RETIRED
replay_hook_targets: []
```

Prose may say “16h survivable”; machine fields use ids only.

---

## Anti-patterns

- Minting `SESSION_06H` in `17_` because ranking improved one day
- Renaming ids on stage change
- Two canonical ids for same hour bucket
- Promoting to `STABLE` under open `BASELINE_PRESSURE: HIGH`
- Using entity `STABLE` as operator trading approval

---

## Related

- [[MEMORY_GROWTH_POLICY]]
- [[CONTRADICTION_POLICY]]
- `obsidian_quant_research_os/17_CANONICAL_ENTITIES/`
