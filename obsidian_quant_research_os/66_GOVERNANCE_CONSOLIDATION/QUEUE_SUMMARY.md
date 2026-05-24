# Queue Summary

## Audit: Phase 60A — 2026-05-24

## Overall Queue State: CRITICAL

The external research queue is at 85.5% duplication. The operator action queue has 4 CRITICAL actions pending.

---

## External Research Queue (Phase 59F) — CRITICAL

This is the most urgent queue issue in the system.

| Metric | Value |
|--------|-------|
| Total notes scanned | 344 |
| Duplicate notes | 294 (85.5%) |
| Unique notes (est.) | ~50 |
| Total clusters | 35 |
| Largest cluster | 68 notes |
| Repeated ingestion batches | 11 |
| URL duplicates | 1 |
| Near-duplicate pairs | 50 |
| Risk state | CRITICAL |

### What 85.5% Duplication Means

Of 344 external research notes, only ~50 are likely unique. The other 294 are duplicates created by the discovery bridge pipeline repeatedly ingesting the same frontier topics. This is the primary driver of:
- Ontology pressure CRITICAL (queue_size = 364)
- Research attention CRITICAL (memory pressure = 133.8%)
- Compression CRITICAL (200+ duplicate pairs)

### Root Cause: Discovery Bridge Repeated Ingestion

The bridge synthesis pipeline ingests the same frontier topics multiple times across separate runs. Without a dedup gate, each run creates a new note even if the cluster key already exists in the vault.

Example clusters (estimated, based on 11 repeated batches + 35 total clusters):
- `BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS` — 68 notes (1 needed)
- Multiple clusters in the 30–40 note range

### Resolution

1. **Halt ingestion immediately** — do not run discovery bridge or external ingestion
2. Run `python hermes_worker.py --external-ingestion-repeat-report`
3. For each repeated batch: archive all but the first chronological note
4. Run `python hermes_worker.py --external-duplicate-report` to find remaining clusters
5. Apply dedup gate before resuming (see MISSING_SYSTEMS)
6. Re-run `--external-dedup-status` to confirm risk_state drops to WARNING or NORMAL

**Estimated note reduction**: Clearing top 11 repeated batches could remove 200+ duplicate notes, dropping queue from 294 dups to <50.

---

## Operator Action Queue (Phase 59H)

The operator action queue tracks what the operator needs to do right now.

| Priority | Channel | Action | ETA |
|----------|---------|--------|-----|
| CRITICAL | Ontology Pressure | Pause bridge generation | 30 min |
| CRITICAL | Compression | Review duplicate clusters | 1 hr |
| CRITICAL | External Queue | Halt ingestion — dedup gate required | 1 hr |
| CRITICAL | Executable Reality | Stay in SIGNAL_MODE | Until resolved |
| WARNING | Decision Memory | Operator review | 4 hr |
| WARNING | Graph Health | Repair orphan clusters | 4 hr |

**Escalation required**: 4 critical actions, escalation_required = True.

### Queue Execution Order

Following the priority order from ESCALATION_GUIDE.md:

1. **External Queue** → halt ingestion first (prevents queue growing)
2. **Compression** → archive duplicates after queue is halted
3. **Ontology Pressure** → pause bridge generation (may already be halted by step 1)
4. **Graph Health** → repair orphans after content pressure drops
5. **Decision Memory** → review 2 pending records
6. **Executable Reality** → exits SIGNAL_MODE once all CRITICAL channels resolve

---

## Governance Notification Queue (Phase 59G)

| Channel | Last Notified State | Last Notified |
|---------|--------------------|-|
| decision-memory | WARNING | 2026-05-24T05:20 |
| ontology-pressure | CRITICAL | 2026-05-24T05:20 |
| compression | CRITICAL | 2026-05-24T05:20 |
| external-queue | CRITICAL | 2026-05-24T05:20 |
| graph-health | WARNING | 2026-05-24T05:20 |

5 notifications sent on the first governance router run. Memory-decay channel was NORMAL and suppressed. Rate limits are now active: CRITICAL channels will re-notify after 300s, WARNING channels will only notify again on state change.

---

## Ingestion Dedup Gate (Missing)

The primary fix to prevent queue recurrence is an ingestion dedup gate. This system does not yet exist.

**How it would work**: Before writing a new note, check if a note with the same cluster key already exists in the target folder. If yes, skip ingestion. Cost: 1 file scan per ingestion event.

**Impact if built**: Would reduce repeated ingestion batches from 11 to 0 on subsequent runs.

See `66_GOVERNANCE_CONSOLIDATION/` → missing systems section.
