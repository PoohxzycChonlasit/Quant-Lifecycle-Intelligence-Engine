# Discovery Cooldown Policy

## Audit: Phase 60C — 2026-05-24

Pre-discovery advisory gate to prevent repeated frontier ingestion before it enters the vault.

---

## Purpose

The discovery cooldown integrates with the ingestion dedup gate ([[INGESTION_GATE_POLICY]]) to form a two-layer defence:

1. **Layer 1 (upstream)** — `discovery_query_cooldown.py`: runs **before** a query is submitted to the discovery pipeline. Prevents the same frontier topic from being re-queried when already saturated.
2. **Layer 2 (downstream)** — `ingestion_dedup_gate.py`: runs **before** a result note is ingested into the vault. Blocks duplicate cluster keys from entering.

Root cause context: 294/344 external notes (85.5% redundancy) in the Phase 60A audit resulted from the discovery bridge pipeline re-querying the same frontier topics with no upstream gate. This module closes that gap.

---

## States

| State | Count Threshold | Meaning | Operator Action |
|-------|----------------|---------|-----------------|
| `OPEN` | 0 submissions | Never queried — safe to discover | Proceed with discovery |
| `WARNING` | repeat x1 | Topic queried once before | Review before resubmitting |
| `COOLDOWN` | repeat x2 | Active cooldown window (24h) | Defer query |
| `BLOCKED` | repeat x3+ | Frontier saturated (48h cooldown) | Do not submit |

---

## Escalation Path

```
First query → OPEN
Submit      → WARNING (repeat x1)
Submit again → COOLDOWN (repeat x2, 24h cooldown applied)
Submit again → BLOCKED  (repeat x3+, 48h cooldown applied)
```

Escalation is **monotonic within a cooldown window** — the state only decreases after expiry. After a cooldown expires, the check passes (OPEN) for that window, but the registry preserves the total submission count for audit purposes.

---

## Cooldown Dimensions

Each discovery query is checked across 5 dimensions. A BLOCKED or COOLDOWN result on **any dimension** escalates the overall decision.

| Dimension | Key Format | Description |
|-----------|-----------|-------------|
| `frontier` | `FRONTIER-KEY` | The frontier topic being queried |
| `query` | `QUERY-KEY` | The specific query string |
| `source` | `source_type:FRONTIER-KEY` | Source type × frontier pair |
| `batch` | `BATCH-ID` | Batch submission identifier |
| `representative` | `REPRESENTATIVE-KEY` | Cluster representative key |

**Decision priority**: `BLOCKED > COOLDOWN > WARNING > OPEN`

---

## Output Files

| File | Contents |
|------|----------|
| `query_cooldown_registry.json` | Per-dimension escalation states and submission history |
| `frontier_saturation.json` | Saturation levels per frontier (BLOCKED / COOLDOWN / WARNING / OPEN) |
| `blocked_frontiers.json` | Currently BLOCKED and COOLDOWN frontiers with recommended actions |
| `cooldown_actions.json` | Prioritized action list (CRITICAL / HIGH / WARNING) |

---

## Advisory-Only Enforcement

The discovery cooldown is **advisory only**:
- Does not prevent the discovery pipeline from running
- Does not halt the bridge generator
- Does not delete or archive notes
- Does not mutate vault content

Gate decisions are **recommendations** to the operator or pipeline controller. The operator retains final authority to override any BLOCKED or COOLDOWN decision.

---

## Integration with Ingestion Gate

`build_cooldown_status()` reads `outputs/ingestion_gate/dedup_gate_report.json` to bootstrap frontier escalation states from existing vault data. This means:
- On first run, the discovery cooldown immediately reflects the 85.5% duplication problem identified in Phase 60A
- Frontiers with ≥3 vault notes are seeded as BLOCKED
- Frontiers with 2 vault notes are seeded as COOLDOWN
- Frontiers with 1 vault note are seeded as WARNING

**Bootstrap is one-time per key** — already-recorded frontiers are not overwritten by subsequent bootstrap runs.

---

## CLI

```bash
# Build full cooldown status (bootstraps from gate, writes 4 files)
python hermes_worker.py --cooldown-frontiers

# Read-only status views
python hermes_worker.py --frontier-saturation
python hermes_worker.py --blocked-frontiers
python hermes_worker.py --cooldown-actions
```

---

## Related Policies

- [[FRONTIER_SATURATION_POLICY]] — When a frontier is considered saturated
- [[QUERY_REUSE_POLICY]] — Query string deduplication rules
- [[COOLDOWN_ESCALATION]] — Escalation thresholds and timer management
- [[INGESTION_GATE_POLICY]] — Downstream gate (post-discovery, pre-vault)
- [[REPEATED_BATCH_POLICY]] — Batch-level repeated ingestion rules
