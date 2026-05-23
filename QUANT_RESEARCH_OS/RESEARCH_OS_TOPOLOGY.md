# Research OS Topology

**Status:** Source of truth (governance topology only)  
**Created:** 2026-05-23  
**Authority:** Research governance. No runtime authority. No trading-edge promotion.

### Governance document stack

| Document | Scope |
|----------|--------|
| [[RESEARCH_OS_TOPOLOGY]] | Entities, layers, capacity, debt, pressure, lineage, baseline |
| [[SKILL]] | Cursor identity, philosophy, boundaries for governance work |
| [[GOVERNANCE_RULES]] | Non-negotiable rules and authority model |
| [[MEMORY_GROWTH_POLICY]] | Sustainable memory expansion |
| [[ENTITY_GOVERNANCE]] | Canonical entities, promotion, retirement |
| [[CONTRADICTION_POLICY]] | Conflict visibility and resolution topology |
| [[FRONTIER_TOPOLOGY]] | Frontier organization and pressure |
| [[DECISION_MEMORY_ARCHITECTURE]] | Durable decisions and graph linkage |
| [[COGNITION_LAYER_POLICY]] | Hermes / synthesis boundaries |
| [[ANTI_ENTROPY_SYSTEMS]] | Entropy enemies and control systems |

Amend **this file first** when topology changes; then align downstream surfaces.

---

## Purpose

This document defines the **Research Governance OS** topology: entities, layers, memory, capacity, pressure, actions, lineage, and baseline control. It is not an Obsidian note convention alone—it is the contract that downstream surfaces must follow.

**Downstream consumers (must align, not redefine):**

| Surface | Uses topology for |
|---------|-------------------|
| `obsidian_quant_research_os/00_DASHBOARD/RESEARCH_STATE.md` | Metrics, pressure, capacity, debt |
| `obsidian_quant_research_os/17_CANONICAL_ENTITIES/` | `SESSION_*` stubs and linked `ENTITY_*` |
| `obsidian_quant_research_os/09_OPERATOR/RESEARCH_TASK_QUEUE.md` | P0/P1 tasks, BASELINE watches |
| `obsidian_quant_research_os/06_MICROSTRUCTURE/` | Observation notes; WATCH hours in tables |
| `BASELINE_LAYER` (logical) | Opening comparators; no utility scores |
| `shared_ai_bootstrap/` | Startup anchors only; paths not redefined here |

**Protected runtime (sibling, read-only unless explicitly authorized):**

```text
C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
```

---

## Workspace anchors

```text
CANONICAL_COGNITION_ROOT = C:\quant\Quant-Lifecycle-Intelligence-Engine
PROTECTED_RUNTIME_ROOT   = C:\quant\Polymarket-Adaptive-Quant-Engine-v.1
LEGACY_CONTAINER_ROOT    = C:\quant   # audit only; not active workspace root
```

---

## Layer model (exactly three)

Do not add `HISTORICAL_LAYER`, `LEGACY_LAYER`, or other parallel layers.

| Layer | Contents | Competes for P0? |
|-------|----------|------------------|
| **ACTIVE_LAYER** | Canonical `SESSION_*` (≤3), P0/P1 queue tasks, session matrix work | Yes |
| **BASELINE_LAYER** | `BASELINE_OPENING_SCAN` and retired frames; observe-only | No |
| **ARCHIVE_LAYER** | `RETIRED` entity stubs, frozen audits, demoted lineage | No |

```text
ACTIVE_LAYER
BASELINE_LAYER    → historical comparator only
ARCHIVE_LAYER     → preserved lineage, no active governance
```

---

## Canonical session entities

### Naming rules (anti-drift)

- **Stable id:** `SESSION_<BUCKET>` — never embed lifecycle stage in the id.  
  Examples: `SESSION_09H10H`, `SESSION_16H`, `SESSION_01H`
- **Machine fields** in notes, Decision Memory, contradiction records, and replay hooks must use `canonical_id` only.
- **Prose aliases** (`09h10h`, `16h survivable`) allowed in body text only.
- **Hour buckets** in ranking tables may be unlimited at WATCH; only promoted buckets become canonical.

### Role vs stage (orthogonal)

| Field | Meaning |
|-------|---------|
| `role_class` | What question this pocket answers (stable) |
| `lifecycle_stage` | How mature the evidence is (changes over time) |

**Tri-pocket roles (current):**

| canonical_id | role_class |
|--------------|------------|
| `SESSION_09H10H` | `REGIME_LIFECYCLE` |
| `SESSION_16H` | `PRACTICAL_SURVIVABLE` |
| `SESSION_01H` | `QUALITY_TIER` |

Parent frame (optional registry entry, not a fourth pocket):

```text
ENTITY_SESSION_REGIME_FRAME
```

### Lifecycle stages

```text
WATCH → CANDIDATE → CONFIRMED → STABLE
              ↓         ↓          ↓
           RETIRED ←───┴──────────┘
              ↓
         ARCHIVE_LAYER (lineage preserved)
```

| Stage | In `17_CANONICAL_ENTITIES`? | Counts toward capacity? |
|-------|------------------------------|-------------------------|
| WATCH | No (matrix / ranking only) | No |
| CANDIDATE | Yes | Yes |
| CONFIRMED | Yes | Yes |
| STABLE | Yes | Yes |
| RETIRED | Stub or ARCHIVE pointer | **No** |

**Do not use `SURVIVABLE` as a lifecycle stage** — it collides with `role_class=PRACTICAL_SURVIVABLE`. Use `CONFIRMED` for evidence maturity of the pocket.

**RETIRED triggers (advisory):**

- `CAPACITY_DISPLACEMENT`
- `CONTRA_WIN`
- `OPERATOR`
- `FRAME_SHIFT` (e.g. `EDGE_WEAKENING` reframes the pocket)

**RETIRED record (required fields):**

```yaml
canonical_id: SESSION_01H
lifecycle_stage: RETIRED
retired_reason: CAPACITY_DISPLACEMENT | CONTRA_WIN | OPERATOR | FRAME_SHIFT
retired_at: <ISO date>
successor: SESSION_20H          # optional
predecessor: null               # set on successor
```

---

## Successor lineage

When a pocket is displaced, preserve **bidirectional** lineage—do not rely on a single `successor` field.

```text
SESSION_LINEAGE (logical graph)

SESSION_01H  --successor-->  SESSION_20H
SESSION_20H  --predecessor--> SESSION_01H
```

**Rules:**

- Retired entity keeps `successor`; active entity may list `predecessor`.
- Notes and Decision Memory links stay on **old ids**; tag `entity_status: RETIRED` where needed.
- New work for the replacement pocket uses the **new** `canonical_id` only.
- Display operator-facing chain in `RESEARCH_STATE` as `SESSION_LINEAGE` (ordered list or one-line arrow).

---

## Entity capacity

```text
ENTITY_CAPACITY = active_canonical_session_entities / max_canonical_session_entities

active_canonical_session_entities =
  count(SESSION_* where lifecycle_stage ∈ {CANDIDATE, CONFIRMED, STABLE})

max_canonical_session_entities = 3
```

| Ratio | Status | Rule |
|-------|--------|------|
| 0–66% | `HEADROOM` | Promote allowed if gates pass |
| 67–99% | `TIGHT` | Promote only with explicit displacement plan |
| 100% | `FULL` | **No new canonical promote** until retire/demote |
| >100% | `BREACH` | Topology violation—audit immediately |

**Promotion under FULL:** require `RETIRED` (or demote to WATCH and remove from `17_`) on one incumbent before another enters `CANDIDATE`.

---

## Memory debt

Two metrics per sprint window (advisory counters, not hours).

### Global

```text
GLOBAL_MEMORY_DEBT =
  count(session-tagged outputs with any SESSION_* canonical_id)
  - count(outputs with replay_hook_targets covering ≥1 SESSION_*)
```

### Per entity

```text
ENTITY_MEMORY_DEBT(<canonical_id>) =
  count(outputs tagged with that id)
  - count(outputs with replay_hook_targets containing that id)
```

**Interpretation:**

| Pattern | Read |
|---------|------|
| Global high, all entity low | General replay backlog (weak signals), not pocket-specific |
| Global ok, one entity high | Localized starvation—attach replay to that pocket first |
| Global high, many entity high | Systemic `ENTITY_REPLAY_STARVATION` risk |

### Maturity-scaled replay floor (Plane B minimum; replay is never P0)

| evidence_posture | Session : replay (minimum intake) | Global debt warn / pressure | Entity debt warn / pressure |
|------------------|-------------------------------------|-----------------------------|-----------------------------|
| `EDGE_WEAKENING` | 70 : 30 | 2 / 4 | 1 / 2 |
| `SESSION_REGIME` | 60 : 40 | 2 / 3 | 1 / 2 |
| `REPLAY_VALIDATED` ≥ 1 | 50 : 50 | 3 / 5 | 2 / 3 |

Entity pressure blocks **new ACTIVE notes for that pocket only**—not the entire session program.

---

## Entity pressure (derived)

Raw metrics stay visible for debugging. Operators default to **one signal per entity** plus **global**.

### Inputs per `SESSION_*`

| Input | Source |
|-------|--------|
| `entity_debt` | `ENTITY_MEMORY_DEBT` |
| `open_contra` | Open contradiction records involving this `canonical_id` |
| `capacity_modifier` | `+1` if `ENTITY_CAPACITY.status == FULL` and a WATCH bucket is queued to displace this entity |

### Scoring (rule-based)

| Component | Condition | Points |
|-----------|-----------|--------|
| Debt | 0 | 0 |
| Debt | 1–2 | 1 |
| Debt | ≥3 | 2 |
| Contra | 0 | 0 |
| Contra | 1 | 2 |
| Contra | ≥2 | 3 |
| Capacity modifier | FULL + displacement queue | +1 |

```text
entity_score = debt_points + contra_points + capacity_modifier

0      → LOW
1–2    → MEDIUM
3–4    → HIGH
5+     → CRITICAL
```

**Shortcut:** debt ≥3 OR open contra ≥1 → at least **HIGH**; both plus FULL → **CRITICAL**.

### Global governance pressure

```text
GLOBAL_GOVERNANCE_PRESSURE = max(ENTITY_PRESSURE over active SESSION_*)
  + 1 if ENTITY_CAPACITY.status == FULL
  + 1 if GLOBAL_MEMORY_DEBT > global_pressure_threshold for current evidence_posture
```

Map to same enum: `LOW | MEDIUM | HIGH | CRITICAL`.

Feed existing canonical terms when thresholds exceeded:

- `ENTITY_CONTRADICTION_PRESSURE` — contra-heavy
- `ENTITY_REPLAY_STARVATION` — debt-heavy
- Optional registry alias: `ENTITY_GOVERNANCE_PRESSURE` — composite CRITICAL

---

## Pressure action (operator playbook)

`ENTITY_PRESSURE` is meaningless without a mandatory **next action**. Derive `PRESSURE_ACTION` from the **higher of** entity pressure and global pressure for workflow routing.

| Pressure | PRESSURE_ACTION | Operator workflow (topology only) |
|----------|-----------------|-----------------------------------|
| `LOW` | `CONTINUE` | Proceed with current P0 session work; maintain replay floor on schedule |
| `MEDIUM` | `ATTACH_REPLAY` | Next sprint must include ≥1 replay hook for stressed entity or clear global debt by 1 |
| `HIGH` | `FREEZE_ENTITY_EXPANSION` | No new canonical promote; no new ACTIVE notes for stressed entity; run disconfirmation / matrix update |
| `CRITICAL` | `RETIRE_OR_CONTRA_REVIEW` | Open contradiction review; prepare `RETIRED` or displacement; do not expand entity set |

```text
ENTITY_PRESSURE → PRESSURE_ACTION → RESEARCH_TASK_QUEUE / operator workflow
```

**Per-entity override:** if `ENTITY_PRESSURE` is CRITICAL but global is LOW, action applies to that entity only. If global is CRITICAL, action applies OS-wide.

---

## Baseline pressure

`BASELINE_LAYER` does not compete for P0 but must report **how hard** the opening frame challenges session pockets.

### Baseline id

```text
BASELINE_OPENING_SCAN   # opening_scan_* monitors, BASELINE_ONLY mode
```

### Inputs (sprint window)

| Input | Meaning |
|-------|---------|
| `baseline_contra_count` | Open contradictions: `BASELINE_OPENING_SCAN` vs any `SESSION_*` |
| `baseline_drift_count` | Monitor rows where opening metric diverges from last session-matrix snapshot |
| `session_divergence_count` | Paired comparisons where baseline trend and session-pocket trend disagree |

### Scoring

| Component | Condition | Points |
|-----------|-----------|--------|
| Contra | 0 | 0 |
| Contra | 1–2 | 1 |
| Contra | ≥3 | 2 |
| Drift | 0 | 0 |
| Drift | 1–2 | 1 |
| Drift | ≥3 | 2 |
| Divergence | 0 | 0 |
| Divergence | 1 | 1 |
| Divergence | ≥2 | 2 |

```text
baseline_score = contra_points + drift_points + divergence_points

0–1  → LOW
2–3  → MEDIUM
4+   → HIGH
```

**Coupling:**

| BASELINE_PRESSURE | Effect |
|-------------------|--------|
| `LOW` | Baseline monitors append only |
| `MEDIUM` | Require contra note link on next session matrix update |
| `HIGH` | Block `CONFIRMED`→`STABLE` on any `SESSION_*` until contra review; elevate `GLOBAL_GOVERNANCE_PRESSURE` by one band (cap CRITICAL) |

---

## Anti-explosion rules

1. Max **3** active canonical session entities (`CANDIDATE` | `CONFIRMED` | `STABLE`).
2. New hours start as **WATCH** in matrix tables only—not in `17_`.
3. Promote through gates: WATCH → CANDIDATE → CONFIRMED → STABLE.
4. Displace via **RETIRED** + lineage—not delete ids.
5. Track `ENTITY_CAPACITY` before silent promote pressure.
6. Never duplicate topology definitions in Obsidian notes; link `[[RESEARCH_OS_TOPOLOGY]]`.

---

## Active queue vs baseline (task topology)

**ACTIVE_LAYER queue:**

- P0: session matrix, per-pocket stability, disconfirmation (tri-pocket).
- P1: replay floor tasks (never highest utility vs session P0).
- Opening **policy/design** tasks: `SUSPENDED` or no advance.

**BASELINE_LAYER (not in active utility table):**

| watch_id | mode | Allowed |
|----------|------|---------|
| `BASELINE_OPENING_SCAN` | `BASELINE_ONLY` | Append observations; drift/contra flags |
| | | Forbidden: edge promotion, policy progression |

---

## RESEARCH_STATE field contract

`RESEARCH_STATE.md` should expose at minimum:

```yaml
evidence_posture: EDGE_WEAKENING | SESSION_REGIME | ...
entity_capacity:
  active: 3
  max: 3
  ratio: 1.0
  status: FULL
global_memory_debt: 5
entity_memory_debt:
  SESSION_16H: 3
  SESSION_09H10H: 0
  SESSION_01H: 2
entity_pressure:
  SESSION_16H: CRITICAL
  SESSION_09H10H: LOW
  SESSION_01H: MEDIUM
pressure_action:
  SESSION_16H: RETIRE_OR_CONTRA_REVIEW
  global: FREEZE_ENTITY_EXPANSION
global_governance_pressure: HIGH
baseline_pressure: MEDIUM
session_lineage:
  - SESSION_01H → SESSION_20H   # example when retired
canonical_session_entities:
  - id: SESSION_09H10H
    role_class: REGIME_LIFECYCLE
    lifecycle_stage: CANDIDATE
  - id: SESSION_16H
    role_class: PRACTICAL_SURVIVABLE
    lifecycle_stage: CONFIRMED
  - id: SESSION_01H
    role_class: QUALITY_TIER
    lifecycle_stage: CANDIDATE
```

---

## Canonical edge questions (framing)

```text
RETIRED_P0_QUESTION:
  "Is Opening Scan edge intact?"

ACTIVE_P0_QUESTION:
  "Where does lifecycle edge survive when conditioned on session regime?"

WEAK_SIGNAL_REPLAY_ROLE:
  Promotion infrastructure backlog—not strategic edge discovery.
```

---

## Safety

- Topology changes do not authorize runtime, strategy, replay-code, wallet, risk, or execution changes.
- Session and baseline outputs are advisory.
- `STABLE` on an entity is not FACT promotion and not trading-edge promotion.
- Operator review required for Decision Memory `ACCEPTED` paths.

---

## Revision policy

- Amend this file first when governance topology changes.
- Then update `RESEARCH_STATE`, `17_CANONICAL_ENTITIES`, and `RESEARCH_TASK_QUEUE` to match.
- Historical audit reports at `C:\quant\WORKSPACE_*.md` are not authoritative over this document.
