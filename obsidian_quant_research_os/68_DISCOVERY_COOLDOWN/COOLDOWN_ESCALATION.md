# Cooldown Escalation

## Audit: Phase 60C — 2026-05-24

Escalation thresholds, timer management, and state lifecycle for the discovery query cooldown system.

---

## Escalation Thresholds

```python
WARNING_THRESHOLD  = 1   # repeat x1 → WARNING
COOLDOWN_THRESHOLD = 2   # repeat x2 → COOLDOWN
BLOCKED_THRESHOLD  = 3   # repeat x3+ → BLOCKED
```

Thresholds apply per **dimension key** (frontier, query, source, batch, representative). Each dimension escalates independently.

---

## Cooldown Timer Values

| State | Timer | Applied When |
|-------|-------|-------------|
| `WARNING` | None (0h) | No timer — advisory flag only |
| `COOLDOWN` | 24h | Triggered on second submission |
| `BLOCKED` | 48h | Triggered on third+ submission |

Timers are stored as epoch integers in `query_cooldown_registry.json`:
```json
{
  "BTC-MOMENTUM": {
    "state": "BLOCKED",
    "total_submissions": 5,
    "cooldown_until_epoch": 1748172800,
    "cooldown_until_iso": "2026-05-26T10:00:00+00:00",
    "cooldown_hours": 48,
    "reason": "repeat x5"
  }
}
```

---

## State Lifecycle

```
Count 0        → OPEN
Count 1        → WARNING  (no timer)
Count 2        → COOLDOWN (24h timer set)
Count 3+       → BLOCKED  (48h timer set — timer resets on each new submission)
Expiry (check) → OPEN     (check passes; registry state unchanged)
```

**Important**: Expiry is detected **at check time**, not proactively. The registry state field (`"state": "BLOCKED"`) remains unchanged after expiry. The gate check reads `cooldown_until_epoch` and compares to current time — if expired, the check returns `passed=True` with category `OPEN`.

This means:
- The audit trail in the registry is permanent (total_submissions is never decremented)
- Expiry is invisible in `frontier_saturation.json` (still shows BLOCKED state)
- Expiry is only visible when `check_discovery_query()` runs and the timer check fires

---

## Per-Dimension Priority

When multiple dimensions fail, the **worst-case** state determines the overall decision:

```
BLOCKED > COOLDOWN > WARNING > OPEN
```

Example scenario:
- Frontier `BTC-MOMENTUM` → WARNING (1 submission, no timer)
- Query `BTC-PRICE-ACTION` → COOLDOWN (2 submissions, 18h remaining)
- Source `bridge:BTC-MOMENTUM` → OPEN

Overall decision: **COOLDOWN** (query dimension wins)

---

## Action Priority Mapping

| Gate State | Action Priority | Telegram Symbol | Operator Action |
|------------|----------------|-----------------|-----------------|
| BLOCKED | CRITICAL | `[!!]` | Stop querying frontier |
| COOLDOWN | HIGH | `[!]` | Defer — wait for timer |
| WARNING | WARNING | `[~]` | Review before resubmitting |
| OPEN | (no action) | — | Proceed |

The `cooldown_actions.json` file sorts actions by priority (CRITICAL first).

---

## Gate Health Thresholds

`build_cooldown_status()` computes `gate_health` from the frontier registry:

| Condition | gate_health |
|-----------|-------------|
| 0 blocked frontiers | NORMAL |
| 1–4 blocked frontiers | HIGH |
| 5+ blocked frontiers | CRITICAL |
| 0 blocked, ≥1 cooldown or warning | WARNING |

This maps to the standard 4-tier governance channel states used across the governance stack.

---

## Operator Escalation Response

| Health | Response ETA | CLI Command |
|--------|-------------|-------------|
| CRITICAL | Immediate | `--cooldown-frontiers`, then `--blocked-frontiers` |
| HIGH | 2h | `--blocked-frontiers` |
| WARNING | 8h | `--frontier-saturation` |
| NORMAL | — | Monitor |

For CRITICAL health (5+ saturated frontiers):
1. Run `--cooldown-actions` to see the full action list
2. Stop all discovery pipeline runs for saturated frontiers
3. Run `--compression-status` to quantify vault duplication
4. Follow [[COMPRESSION_REVIEW_QUEUE]] to reduce cluster sizes
5. Re-run `--cooldown-frontiers` after compression to update states

---

## Manual Cooldown Lift

To manually lift a BLOCKED or COOLDOWN state before timer expiry:
1. Open `outputs/discovery_cooldown/query_cooldown_registry.json`
2. Remove the relevant key from the `"frontiers"` (or other dimension) dict
3. Run `--cooldown-frontiers` to regenerate all output files
4. Document the override reason in operator notes

**Never** modify the registry to reduce `total_submissions` — the historical count must remain accurate for audit purposes.

---

## Related Policies

- [[DISCOVERY_COOLDOWN_POLICY]] — Master cooldown policy
- [[FRONTIER_SATURATION_POLICY]] — Frontier saturation definition
- [[QUERY_REUSE_POLICY]] — Query dimension rules
- [[INGESTION_GATE_POLICY]] — Downstream ingestion gate
- [[QUERY_COOLDOWN_POLICY]] — Ingestion-level cooldown (Phase 60B)
