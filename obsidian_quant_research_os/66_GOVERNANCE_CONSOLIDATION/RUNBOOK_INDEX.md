# Runbook Index

## Audit: Phase 60A — 2026-05-24

Complete index of all operator runbooks across the governance stack.

---

## Primary Runbook Location

All runbooks are in: `65_OPERATOR_ACTIONS/RUNBOOKS.md`

---

## Index by Channel

### Ontology Pressure

| State | Runbook | ETA | CLI |
|-------|---------|-----|-----|
| CRITICAL | `#ontology-pressure-critical` | 30 min | `--ontology-pressure` |
| HIGH | `#ontology-pressure-high` | 1 hr | `--ontology-pressure` |
| WARNING | `#ontology-pressure-warning` | 4 hr | `--ontology-pressure` |

**Key step**: Pause bridge generation pipeline.

---

### Compression

| State | Runbook | ETA | CLI |
|-------|---------|-----|-----|
| CRITICAL | `#compression-critical` | 1 hr | `--duplicate-report` |
| HIGH | `#compression-high` | 4 hr | `--compression-status` |
| WARNING | `#compression-warning` | 24 hr | `--compression-status` |

**Key step**: Archive excess notes from top duplicate clusters. See also: `62_COGNITION_COMPRESSION/COMPRESSION_SAFETY.md`.

---

### External Queue

| State | Runbook | ETA | CLI |
|-------|---------|-----|-----|
| CRITICAL | `#external-queue-critical` | 1 hr | `--external-dedup-status`, `--external-ingestion-repeat-report` |
| HIGH | `#external-queue-high` | 2 hr | `--external-ingestion-repeat-report` |
| WARNING | `#external-queue-warning` | 8 hr | `--external-duplicate-report` |

**Key step**: Halt ingestion. Apply dedup gate per `63_EXTERNAL_RESEARCH_COMPRESSION/EXTERNAL_DEDUP_POLICY.md`.

---

### Graph Health

| State | Runbook | ETA | CLI |
|-------|---------|-----|-----|
| CRITICAL | `#graph-health-critical` | 30 min | `--orphan-clusters` |
| HIGH | `#graph-health-high` | 2 hr | `--graph-repair-status`, `--orphan-clusters` |
| WARNING | `#graph-health-warning` | 4 hr | `--orphan-clusters` |

**Key step**: Add Obsidian `[[wikilinks]]` to connect orphan notes to main graph.

---

### Decision Memory

| State | Runbook | ETA | CLI |
|-------|---------|-----|-----|
| CRITICAL | `#decision-memory-critical` | 15 min | `--decision-memory-capture` |
| HIGH | `#decision-memory-high` | 1 hr | `--decision-memory-capture` |
| WARNING | `#decision-memory-warning` | 4 hr | `--decision-memory-status` |

**Key step**: Review `records_needing_operator_attention`. Decide ACCEPT / REJECT / DEFER for each.

---

### Memory Decay

| State | Runbook | ETA | CLI |
|-------|---------|-----|-----|
| CRITICAL | `#memory-decay-critical` | 1 hr | `--memory-decay-build` |
| HIGH | `#memory-decay-high` | 12 hr | `--memory-decay-status` |
| WARNING | `#memory-decay-warning` | 48 hr | `--memory-decay-status` |

**Key step**: Archive notes from `archive_candidates.json`.

---

### Executable Reality

| State | Runbook | ETA | CLI |
|-------|---------|-----|-----|
| CRITICAL | `#executable-reality-critical` | Resolve all CRITICAL first | `--governance-status` |
| HIGH | `#executable-reality-high` | Resolve all HIGH first | `--governance-status` |
| WARNING | `#executable-reality-warning` | Resolve WARNING channels | `--governance-status` |

**Key step**: Stay in SIGNAL_MODE. See `65_OPERATOR_ACTIONS/ESCALATION_GUIDE.md`.

---

## Policy Documents

| Policy | Location | Covers |
|--------|----------|--------|
| Action Policy | `65_OPERATOR_ACTIONS/ACTION_POLICY.md` | When/how actions are generated |
| Compression Safety | `62_COGNITION_COMPRESSION/COMPRESSION_SAFETY.md` | Safe archival rules |
| Duplicate Knowledge Policy | `62_COGNITION_COMPRESSION/DUPLICATE_KNOWLEDGE_POLICY.md` | Deduplication standards |
| Graph Repair Policy | `62_COGNITION_COMPRESSION/GRAPH_REPAIR_POLICY.md` | Orphan repair rules |
| External Dedup Policy | `63_EXTERNAL_RESEARCH_COMPRESSION/EXTERNAL_DEDUP_POLICY.md` | External queue dedup |
| Repeated Ingestion Policy | `63_EXTERNAL_RESEARCH_COMPRESSION/REPEATED_INGESTION_POLICY.md` | Preventing repeated ingestion |
| Source Cluster Policy | `63_EXTERNAL_RESEARCH_COMPRESSION/SOURCE_CLUSTER_POLICY.md` | Source cluster rules |
| Compression Review Queue | `63_EXTERNAL_RESEARCH_COMPRESSION/COMPRESSION_REVIEW_QUEUE.md` | Review queue management |
| Escalation Guide | `65_OPERATOR_ACTIONS/ESCALATION_GUIDE.md` | Multi-CRITICAL escalation |

---

## CLI Quick Reference

```bash
# Governance status (read-only, no notifications)
python hermes_worker.py --governance-status

# Send governance notifications
python hermes_worker.py --governance-notify

# Operator action queue
python hermes_worker.py --operator-actions
python hermes_worker.py --operator-action-status

# Compression
python hermes_worker.py --compression-status
python hermes_worker.py --duplicate-report

# External queue
python hermes_worker.py --external-dedup-status
python hermes_worker.py --external-ingestion-repeat-report
python hermes_worker.py --external-duplicate-report

# Graph repair
python hermes_worker.py --graph-repair-status
python hermes_worker.py --orphan-clusters

# Ontology pressure
python hermes_worker.py --ontology-pressure

# Memory
python hermes_worker.py --memory-decay-status
python hermes_worker.py --decision-memory-status
```
