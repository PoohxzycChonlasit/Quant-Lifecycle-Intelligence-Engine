# Graph Filter Presets

## Overview

Four named presets for different research contexts. Apply manually in Obsidian's Graph View filters panel, or reference the `graph_filter_presets.json` output file.

---

## Preset 1: GLOBAL_COGNITION

**Purpose:** Full research graph with machine artifacts hidden. Default view for daily research.

**Show:**
- All research folders (01 through 53)
- Canonical entities (17_CANONICAL_ENTITIES)
- Proposals (18_COGNITION_PROPOSALS)
- Novel synthesis (52_NOVEL_SYNTHESIS)
- Emergent frontiers (53_EMERGENT_FRONTIERS)

**Hide (filter out):**
- `bridge_syntheses` — high-volume generated artifacts
- `discovery_candidates` — high-volume generated artifacts
- `manual_intake` — unprocessed intake queue

**Depth:** 4
**Filters:** `-path:bridge_syntheses -path:discovery_candidates -path:manual_intake`

---

## Preset 2: REPLAY_INTELLIGENCE

**Purpose:** Focus on lifecycle, replay continuity, and observability research.

**Show:**
- `04_REPLAY`
- `05_LIFECYCLE`
- `15_REPLAY_COGNITION`
- `40_LONG_HORIZON_CONTINUITY`
- Entities: `ENTITY_REPLAY_STARVATION`, `ENTITY_LIFECYCLE_FRACTURE`, `ENTITY_OBSERVABILITY_GAP`
- Frontiers: `FRONTIER_CONTINUITY_GAPS`, `FRONTIER_LIFECYCLE_TIMING`, `FRONTIER_OBSERVABILITY`
- `12_CONTRADICTIONS` (replay-related contradictions)

**Hide:**
- External research
- Machine artifacts
- Microstructure

**Depth:** 3
**Filters:** `path:04_REPLAY OR path:05_LIFECYCLE OR path:15_REPLAY_COGNITION OR path:40_LONG_HORIZON_CONTINUITY OR path:ENTITY_REPLAY OR path:FRONTIER_CONTINUITY OR path:FRONTIER_LIFECYCLE`

---

## Preset 3: MARKET_MICROSTRUCTURE

**Purpose:** Focus on inventory, queue dynamics, execution, and market-making research.

**Show:**
- `06_MICROSTRUCTURE`
- `06_PROPOSALS` (microstructure proposals)
- Entities: `ENTITY_EV_BLINDNESS`
- Frontiers: `FRONTIER_OBSERVABILITY`, `FRONTIER_EV_BLINDNESS`
- External: `50_EXTERNAL_RESEARCH/GITHUB` (code references)
- External: `50_EXTERNAL_RESEARCH/PAPERS` (academic)

**Keywords targeted:** Inventory, GLFT, Stoikov, Queue, Microstructure, Avellaneda

**Hide:**
- Lifecycle/replay specific notes
- Machine artifacts

**Depth:** 3

---

## Preset 4: EXTERNAL_RESEARCH

**Purpose:** View external knowledge ingestion pipeline.

**Show:**
- `50_EXTERNAL_RESEARCH/YOUTUBE`
- `50_EXTERNAL_RESEARCH/GITHUB`
- `50_EXTERNAL_RESEARCH/X_THREADS`
- `50_EXTERNAL_RESEARCH/BLOGS`
- `50_EXTERNAL_RESEARCH/PAPERS`
- `50_EXTERNAL_RESEARCH/INGESTION_QUEUE/discovery_candidates` (specifically)
- `50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses` (specifically)
- `52_NOVEL_SYNTHESIS` (synthesis outputs)

**Hide:**
- Internal lifecycle/replay folders
- Proposals
- Facts/hypotheses

**Depth:** 2

---

## Local Graph Guide

For local graph view (centered on a single note):

**Recommended roots:**
- `[[ENTITY_REPLAY_STARVATION]]` → shows all replay-connected notes
- `[[ENTITY_LIFECYCLE_FRACTURE]]` → shows all lifecycle-connected notes
- `[[FRONTIER_CONTINUITY_GAPS]]` → shows continuity research cluster
- Any novel synthesis note → shows full source cluster

**Local graph depth:** 2–3 for entity/frontier roots; 1–2 for individual notes.

---

## Governance

- truth_status: unverified
- advisory_only: true
- No runtime behavior changes from presets.
