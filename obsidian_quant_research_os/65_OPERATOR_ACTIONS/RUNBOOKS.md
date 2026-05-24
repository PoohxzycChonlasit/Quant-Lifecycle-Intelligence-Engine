# Operator Runbooks

## Status: ACTIVE — Phase 59H

Each runbook is a step-by-step human procedure. No automatic execution.

---

## Ontology Pressure

### #ontology-pressure-critical

**Trigger**: Ontology Pressure CRITICAL

1. Run `python hermes_worker.py --ontology-pressure` to confirm state
2. Stop running the discovery bridge pipeline immediately
3. Review `outputs/ontology_pressure/ontology_pressure_status.json` for the top pressure hotspots
4. Identify which topic areas are driving expansion (entity_count, frontier_count)
5. Do not start new discovery or bridge synthesis runs until pressure drops to WARNING or below
6. Re-check in 30 min

**ETA**: 30 min

---

### #ontology-pressure-high

**Trigger**: Ontology Pressure HIGH

1. Run `python hermes_worker.py --ontology-pressure`
2. Review recent bridge synthesis notes for topics adding excessive nodes
3. Reduce bridge generation frequency to once per session (not continuous)
4. Re-check in 1 hr

**ETA**: 1 hr

---

### #ontology-pressure-warning

**Trigger**: Ontology Pressure WARNING

1. Monitor `outputs/ontology_pressure/` dashboard
2. No immediate action required unless trend is accelerating over 3+ checks
3. Re-check in 4 hr

**ETA**: 4 hr

---

## Compression

### #compression-critical

**Trigger**: Compression CRITICAL

1. Run `python hermes_worker.py --duplicate-report` to see top duplicate clusters
2. Open `outputs/compression/duplicate_report.json`
3. For each cluster of size >= 5: archive all but the first chronological note per COMPRESSION_SAFETY.md
4. Re-run `python hermes_worker.py --compression-status` to verify state improves
5. Check state is HIGH or below before resuming discovery runs

**ETA**: 1 hr

---

### #compression-high

**Trigger**: Compression HIGH

1. Run `python hermes_worker.py --compression-status`
2. Identify the largest clusters and schedule an archival batch within 24 hr
3. Plan: archive 5–10 notes per session until cluster count drops below WARNING threshold

**ETA**: 4 hr

---

### #compression-warning

**Trigger**: Compression WARNING

1. Run `python hermes_worker.py --compression-status`
2. Review any newly formed clusters
3. No immediate archival required; note for next maintenance session

**ETA**: 24 hr

---

## External Queue

### #external-queue-critical

**Trigger**: External Queue CRITICAL

1. Run `python hermes_worker.py --external-dedup-status`
2. Run `python hermes_worker.py --external-ingestion-repeat-report`
3. **Halt new ingestion runs** until repeated ingestion batches are resolved
4. For each cluster of size >= 3 in `external_repeated_ingestion_report.json`: archive excess notes, keep the first chronologically
5. Apply dedup gate: before next ingestion, check SOURCE_REGISTRY.md to avoid re-ingesting known sources
6. Re-run `--external-dedup-status` to confirm risk_state drops

**ETA**: 1 hr

---

### #external-queue-high

**Trigger**: External Queue HIGH

1. Run `python hermes_worker.py --external-ingestion-repeat-report`
2. Archive excess notes from the top 3 repeated ingestion clusters
3. Update SOURCE_REGISTRY.md to reflect archived sources

**ETA**: 2 hr

---

### #external-queue-warning

**Trigger**: External Queue WARNING

1. Run `python hermes_worker.py --external-duplicate-report`
2. Watch for any cluster approaching size >= 3
3. No immediate archival required

**ETA**: 8 hr

---

## Graph Health

### #graph-health-critical

**Trigger**: Graph Health CRITICAL

1. Run `python hermes_worker.py --orphan-clusters` immediately
2. Open `outputs/graph_repair/orphan_clusters.json`
3. For each orphan cluster: open in Obsidian, manually add [[wikilinks]] to the most semantically relevant existing note
4. Re-run `--graph-repair-status` to verify orphan_ratio drops
5. Check bidirectional_density is improving

**ETA**: 30 min

---

### #graph-health-high

**Trigger**: Graph Health HIGH

1. Run `python hermes_worker.py --graph-repair-status` and `--orphan-clusters`
2. Link the top 10 orphan notes to the main graph via Obsidian wikilinks
3. Focus on notes with zero outgoing links first

**ETA**: 2 hr

---

### #graph-health-warning

**Trigger**: Graph Health WARNING

1. Run `python hermes_worker.py --orphan-clusters`
2. Review the orphan list; link any clearly isolated notes to nearby semantic anchors
3. No emergency action needed

**ETA**: 4 hr

---

## Decision Memory

### #decision-memory-critical

**Trigger**: Decision Memory CRITICAL (> 5 records needing attention)

1. Open `outputs/decision_memory/decision_memory_status.json`
2. Review each record in `records_needing_operator_attention`
3. For each: decide ACCEPT, REJECT, or DEFER
4. Record decision via `python hermes_worker.py --decision-memory-capture`
5. Resolve all records before next research run

**ETA**: 15 min

---

### #decision-memory-high

**Trigger**: Decision Memory HIGH (3–5 records)

1. Open decision memory status output
2. Resolve at least 3 pending records
3. Prioritize records blocking downstream analysis

**ETA**: 1 hr

---

### #decision-memory-warning

**Trigger**: Decision Memory WARNING (1–2 records)

1. Review the 1–2 pending records
2. Resolve or defer with a written reason

**ETA**: 4 hr

---

## Memory Decay

### #memory-decay-critical

**Trigger**: Memory Decay CRITICAL

1. Run `python hermes_worker.py --memory-decay-status`
2. Review `outputs/memory_decay/archive_candidates.json`
3. Archive the top 10 highest-decay-score notes that have no active references
4. Re-run after archival to verify health improves

**ETA**: 1 hr

---

### #memory-decay-high

**Trigger**: Memory Decay HIGH

1. Run `python hermes_worker.py --memory-decay-status`
2. Schedule a consolidation pass within 48 hr
3. Target: STALE notes with decay score > threshold and no recent activity

**ETA**: 12 hr

---

### #memory-decay-warning

**Trigger**: Memory Decay WARNING

1. Review `--memory-decay-status` output
2. Note the trend direction
3. No immediate archival required

**ETA**: 48 hr

---

## Executable Reality

### #executable-reality-critical

**Trigger**: Executable Reality CRITICAL

**Stay in SIGNAL_MODE — no new research ingestion.**

1. Do not start new discovery runs, bridge synthesis, or ingestion pipelines
2. Resolve all CRITICAL governance channels first (see their individual runbooks above)
3. Re-run `python hermes_worker.py --governance-status` after each resolution
4. Only resume research ingestion when Executable Reality drops to WARNING or NORMAL

**ETA**: Resolve all CRITICAL channels first

---

### #executable-reality-high

**Trigger**: Executable Reality HIGH

1. Reduce research ingestion to highest-priority sources only (no bulk runs)
2. Resolve HIGH-state channels in parallel with reduced operations
3. Monitor `--governance-status` every 2 hr

**ETA**: Resolve all HIGH channels first

---

### #executable-reality-warning

**Trigger**: Executable Reality WARNING

1. Continue research with reduced frequency (one run per session max)
2. Check `--governance-status` before each run
3. Resolve WARNING channels opportunistically

**ETA**: Resolve WARNING channels
