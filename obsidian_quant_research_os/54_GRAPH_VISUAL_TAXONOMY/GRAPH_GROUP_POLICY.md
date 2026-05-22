# Graph Group Policy

## Purpose

Defines semantic color groupings for Obsidian Graph View. Each group has a color, path scope, and purpose. Groups are not enforced by Obsidian automatically — use the color configuration in Graph View settings, or apply the JSON color files from the graph_intelligence output.

## Group Definitions

### 🟣 PURPLE — Novel Synthesis

**Path:** `52_NOVEL_SYNTHESIS`
**Color:** `#a855f7` (purple-500)
**Purpose:** Emergent synthesis notes. Multi-source cognition convergence. High-level patterns from independent research streams.
**Show by default:** Yes

---

### 🔴 RED — Emergent Frontiers

**Path:** `53_EMERGENT_FRONTIERS`
**Color:** `#ef4444` (red-500)
**Purpose:** Future research frontiers. Weak-signal discoveries. Proposal pressure candidates.
**Show by default:** Yes

---

### 🟠 ORANGE — Proposals

**Path:** `18_COGNITION_PROPOSALS`
**Color:** `#f97316` (orange-500)
**Purpose:** Draft proposals awaiting operator review. Research direction candidates. No auto-approval.
**Show by default:** Yes

---

### 🟡 YELLOW — Lifecycle / Replay

**Path match:** `LIFECYCLE`, `REPLAY`, `CONTINUITY`, `OBSERVABILITY` (in file path or name)
**Folders:** `05_LIFECYCLE`, `04_REPLAY`, `15_REPLAY_COGNITION`, `40_LONG_HORIZON_CONTINUITY`
**Color:** `#eab308` (yellow-500)
**Purpose:** Core quant cognition. Lifecycle phase tracking. Replay quality monitoring. Observability analysis.
**Show by default:** Yes

---

### 🟢 GREEN — External Research

**Path:** `50_EXTERNAL_RESEARCH`
**Color:** `#22c55e` (green-500)
**Purpose:** External learning inputs. YouTube research. GitHub code discovery. X/Twitter signals. Market archetypes. Curated sources.
**Show by default:** Yes (but bridge artifacts filtered by preset)

---

### 🔵 CYAN — Microstructure / Inventory

**Path match:** `INVENTORY`, `GLFT`, `STOIKOV`, `QUEUE`, `MICROSTRUCTURE` (in file path or name)
**Folders:** `06_MICROSTRUCTURE`
**Color:** `#06b6d4` (cyan-500)
**Purpose:** Execution research. Inventory management. Quote pricing. Queue fill dynamics. Market-making models.
**Show by default:** Yes

---

### ⚫ GREY — Machine Artifacts

**Paths:** `bridge_syntheses`, `discovery_candidates`, `manual_intake`
**Color:** `#6b7280` (gray-500)
**Purpose:** Generated intermediate artifacts. Not original research. High volume. Noisy in global graph.
**Show by default:** No (hidden in GLOBAL_COGNITION preset)

---

## Governance

- truth_status: unverified
- advisory_only: true
- no_trading: true
- no_replay_execution: true
- This policy does not affect runtime behavior.
