# Architecture Health Report
# Quant-Lifecycle-Intelligence-Engine

**Audit Date:** 2026-05-29
**Mode:** READ_ONLY

---

## Architecture Overview

The workspace implements a **no-runtime-authority research OS** built around three coordinated layers:

```
GOVERNANCE LAYER     QUANT_RESEARCH_OS/
      |
RESEARCH WORKER      hermes_research_worker/ (Python CLI)
      |
KNOWLEDGE LAYER      obsidian_quant_research_os/ (Obsidian Vault)
```

A **startup discipline layer** (`shared_ai_bootstrap/`) ensures AI agents enter bounded context, and a **trading runtime boundary** (`Polymarket-Adaptive-Quant-Engine-v.1/`) remains protected and read-only from the research side.

---

## Layer-by-Layer Health

### 1. Governance Layer — QUANT_RESEARCH_OS/

**Health: HIGH**

| Aspect | Status |
|---|---|
| Safety governance | PRESENT and explicit |
| Runtime boundary rules | PRESENT — no research→runtime feedback allowed |
| Evidence promotion rules | PRESENT — gated, no auto-promotion |
| Contradiction rules | PRESENT |
| Agent execution rules | PRESENT |
| Retrieval limits | PRESENT |
| Operator workflow | PRESENT |
| Model policy | PRESENT |

**Verdict:** The governance layer is the strongest part of the architecture. Safety rules are comprehensive, well-layered, and consistently applied across phases.

**Gap:** The governance layer has not been updated since Phase 3. Some PH67-70 design decisions (approval gates, automation boundaries) live in `docs/` rather than in QUANT_RESEARCH_OS. Governance and phase design are slightly out of sync.

---

### 2. Research Worker — hermes_research_worker/

**Health: MEDIUM-HIGH**

| Component | Status | Quality |
|---|---|---|
| Core CLI (hermes_worker.py) | IMPLEMENTED | 200+ commands — may be too wide |
| Startup / path checking | IMPLEMENTED | Solid |
| Evidence promotion engine | IMPLEMENTED | Research-only, gated |
| Knowledge / memory / linker | IMPLEMENTED | Bounded scan |
| Research state / task queue | IMPLEMENTED | Advisory only |
| Telegram notifications | IMPLEMENTED | Anti-spam controls, confirmed SENT |
| External ingestion / watchlists | IMPLEMENTED | Governance controls present |
| Cognition runtime (Ph28-31) | IMPLEMENTED | 8 advanced pattern modules |
| Proposal generation (Ph33-35) | IMPLEMENTED | DRAFT-only, duplicate prevention |
| Decision memory (Ph57C) | IMPLEMENTED | Advisory, operator-reviewed |
| Contradiction system | IMPLEMENTED | Full CRUD + governance router |
| Executable evidence farming | IMPLEMENTED | All 4 approval gates tracked |
| Session edge tracking | IMPLEMENTED | Review plans and evidence intake |
| Compression / archive lifecycle | IMPLEMENTED | Graph repair, memory debt |
| Novel synthesis / graph intel | IMPLEMENTED | Synthesis registry, clusters |
| Research scoring / lifecycle | IMPLEMENTED | Priority distribution + calibration |
| Web dashboard (port 8484) | IMPLEMENTED | Smoke-tested |
| Test suite | 75 tests | Coverage present, passing on last run |

**Concern — Width vs Depth:**
The worker has grown to ~94 Python modules across 70+ output directories. The breadth was built rapidly across Phases 4–66. However, the research output that all of this infrastructure is meant to support — actual validated evidence — remains at zero. The implementation has significantly outpaced the research it serves.

**Concern — CLI Surface Area:**
`hermes_worker.py` imports 60+ symbols from 25+ modules. A single CLI file orchestrating this many modules is difficult to maintain, test in isolation, and reason about. Phase 47+ added many `--live` flags that implicitly start multiple sub-processes.

**Concern — Missing Requirements:**
`requirements.txt` only specifies `requests` and `pyyaml`. The actual dependency surface (argparse, pathlib, json, subprocess, datetime, etc.) is all stdlib, suggesting the worker intentionally avoids heavy external dependencies. But there is no pinned version discipline, no virtual environment specification in the repo, and no confirmation that `ollama` (used by `hermes_ollama.py`) is a documented external dependency.

---

### 3. Knowledge Layer — obsidian_quant_research_os/

**Health: MEDIUM**

| Component | Status | Quality |
|---|---|---|
| Dashboard (00_DASHBOARD/) | ACTIVE | Well-maintained, generated regularly |
| Core evidence (FACTS, HYPOTHESES, NON_EDGE) | ACTIVE | FACTS=0, no automatic promotion |
| Frontiers (5 active) | ACTIVE | Well-defined entities |
| Canonical entities (17_CANONICAL_ENTITIES/) | ACTIVE | 6 entities, clear lineage |
| Proposals (18_COGNITION_PROPOSALS/) | ACTIVE | 8 DRAFT proposals |
| Operator workflow (09_OPERATOR/) | ACTIVE | Approval queue maintained |
| Skills (13_SKILLS/) | ACTIVE | 9 skill definitions |
| External research (50_EXTERNAL_RESEARCH/) | ACTIVE / PROBLEM | Runaway bridge synthesis duplication |
| Executable stack (86-91/) | ACTIVE | All 4 gates tracked, all BLOCKED |
| Daily notes (00_DAILY/) | SPARSE | Only 1 note (2026-05-19) |
| Lifecycle/Micro/Memory (05-07/) | STUB | Index files present, minimal content |

**Structural Concern — Numbering Gaps:**
Vault folders jump from 22_CONTINUOUS_COGNITION to 50_EXTERNAL_RESEARCH to 57_DECISION_MEMORY to 86-91_EXECUTABLE. Large numbering gaps suggest future folders are planned but not created, or intermediate folders were skipped or removed.

**Structural Concern — Agent Registry:**
`13_AGENT_REGISTRY/` and `13_SKILLS/` share the same prefix number (13), creating a naming collision that could confuse navigation.

**Critical Finding — Compact State Path Mismatch:**
The compact state references `C:\quant\obsidian_quant_research_os\` (no workspace subfolder), but the actual vault path is `C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os\`. If Hermes resolves paths from the compact state reference, it may silently read from the wrong location.

---

### 4. Startup Discipline Layer — shared_ai_bootstrap/

**Health: HIGH**

| Document | Status |
|---|---|
| START_HERE_FOR_ALL_AGENTS.md | PRESENT |
| AGENT_STARTUP_PROTOCOL.md | PRESENT |
| SESSION_START_CHECKLIST.md | PRESENT |
| SESSION_HANDOFF_AND_COMPACT_STATE_RULES.md | PRESENT |
| SKILL_ROUTING_PROTOCOL.md | PRESENT |
| OBSIDIAN_RETRIEVAL_PROTOCOL.md | PRESENT |
| CONTEXT_BUDGET_RULES.md | PRESENT |
| NOTE_CREATION_RULES.md | PRESENT |
| MEMORY_POLICY.md | PRESENT |
| GBRAIN_ARCHITECTURE.md | PRESENT |
| AGENT_SCOPE_RULES.md | PRESENT |
| AI_WORKFLOW_COMPLIANCE_CHECKLIST.md | PRESENT |

**Verdict:** Solid and well-organized. All key startup discipline documents are present. The 4-file startup sequence is well-defined.

**Minor Gap:** `HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md` exists both at workspace root and inside `shared_ai_bootstrap/`. These may have diverged silently.

---

## Cross-Layer Issues

### Issue 1 — Evidence Gap (CRITICAL)

The entire infrastructure (governance, Python worker, Obsidian vault, cognition proposals, external ingestion) has been built without a single promoted fact. The architecture assumes evidence will flow upward through the promotion ladder. Without any replay-validated claims or facts, the upper layers (proposal generation, contradiction detection, scoring, executable farming) are operating on hypotheses and weak signals only. The system is **coherent in design but empty in evidence**.

### Issue 2 — Approval Chain Blocked (HIGH)

The PATH → RUNTIME → MOS → EXECUTABLE approval chain has been blocked since Phase 67. PH68 and PH69 added more planning on top of a blocked foundation. PH70 is designing the runtime schedule layer on top of a blocked approval chain. The architectural debt of the blocked chain grows each phase.

### Issue 3 — Bridge Synthesis Runaway (HIGH)

**Verified from code reading of `hermes_discovery_bridge.py`.**

`_load_candidates()` correctly reads only from `discovery_candidates/` subfolder (pattern `DISCOVERY-*.md`), so bridge notes in `bridge_syntheses/` are not directly re-ingested as candidates. The actual loop routes through the **cognition index**:

1. `--cognition-index` scans the vault including `bridge_syntheses/` and indexes bridge notes as proposal/frontier candidates.
2. `_index_records()` then pulls these bridge notes as internal "frontier" records with titles like `"Discovery Bridge - FRONTIER_CONTINUITY_GAPS"`.
3. When `_synthesis_title()` uses that record as a frontier match, it produces `"Discovery Bridge - DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS"` — one nesting level deeper.
4. This new bridge note gets indexed on the next cognition-index run, adding another prefix layer.

The filename hash (`_hash(candidate['path'])`) is derived from the original discovery candidate's path and stays constant across all levels, which is why the same hash (e.g. `22363ff9fc4f`) appears at every nesting depth — confirming the original candidate is being matched against progressively deeper internal frontier name strings.

**Fix:** Exclude `bridge_syntheses/` from cognition index frontier candidate scanning, and/or filter out any synthesis title that already contains `DISCOVERY_BRIDGE_` as a frontier name. The `_write_bridge_note()` function has no existence check and will silently overwrite or create new files each run.

### Issue 4 — Implementation Outrunning Evidence (MEDIUM)

Phases 28-66 built increasingly sophisticated cognitive infrastructure (emergent pattern detection, multi-agent coordination, long-horizon continuity, cognitive compression) while the evidence base remained at zero facts. The cognitive layers have nothing real to reason about yet. This is architectural over-engineering relative to the current evidence state.

### Issue 5 — Root File Sprawl (MEDIUM)

35 markdown files at the workspace root — primarily phase checkpoint and handoff documents — are not part of the operational architecture. They are historical records accumulated during development without a defined home. A `docs/phase_archive/` folder should absorb these.

### Issue 6 — Compact State Stale Path String (LOW)

**Verified from code reading of `hermes_paths.py`.**

`hermes_paths.py` is correct: `OBSIDIAN_VAULT = ROOT / "obsidian_quant_research_os"` where `ROOT = Path(r"C:\quant\Quant-Lifecycle-Intelligence-Engine")`. All runtime path resolution uses `hermes_paths.py` constants, not the compact state doc string. The compact state markdown contains the old path `C:\quant\obsidian_quant_research_os\` only as a historical documentation string — it has no runtime effect. This is a stale string in a markdown doc, not a silent runtime failure. Severity is LOW (documentation accuracy only).

---

---

## 24/7 Research OS Readiness

Scored on: NOT_STARTED / PLANNING / PARTIAL / IMPLEMENTED

| Layer | Score | Notes |
|---|---|---|
| **Memory** | PARTIAL | Memory health scan runs (12 files, 0 cautions). Cognition memory JSONL ledger present. Memory decay engine implemented. No autonomous memory hygiene execution — requires operator approval. |
| **Watchlists** | PARTIAL | 6 watchlist classes defined (PH69). Python watchlist status tracking implemented (`hermes_external_watchlist.py`). Live watchlist loop has smoke test. No 24/7 autonomous watchlist monitoring running — scheduler loop stops at dry-run. |
| **Notifications** | PARTIAL | 7 notification types defined (PH69). Telegram delivery confirmed working (Ph33B). Anti-spam controls present. Delivery in PH70D scope is BLOCKED — future delivery approval not yet granted. Existing Telegram notifications require explicit CLI invocation, not autonomous send. |
| **Digests** | PARTIAL | Daily and weekly digest formats defined. Telegram formatter implemented with card layout. Daily digest preview exists. Digest generation requires manual CLI trigger or research loop; no autonomous 24/7 digest scheduled yet. |
| **Governance** | IMPLEMENTED | Full governance layer present in QUANT_RESEARCH_OS/. Safety rules, runtime boundaries, evidence promotion rules, contradiction rules all active. Governance router Python module implemented and tested. Audit trail in outputs/governance/. |
| **Operator Layer** | PARTIAL | Operator review queue in Obsidian active. Escalation levels defined (LOW/MEDIUM/HIGH/CRITICAL). Operator action center implemented (`operator_action_center.py`). No automated operator escalation routing — all escalations are advisory-only proposals. |
| **Archive Layer** | PLANNING | 7 archive classes defined (PH69). Archive states defined (ACTIVE/REVIEW/STALE/FROZEN/ARCHIVED). Compression and archive lifecycle Python modules exist. No archive execution gate — PH69 explicitly states "planning only, no archive action." |
| **Runtime Layer** | PLANNING | Runtime components defined (PH70A). Live runtime smoke-tested (Ph47). PH70C defines read-only source contract. RUNTIME_JSONL reading explicitly BLOCKED. No autonomous runtime reading in production. |
| **Scheduler Layer** | PLANNING | Scheduler model defined (PH70B). `hermes_research_scheduler.py` implements research loop at configurable interval (default 900s). Live smoke tested. No deployment as 24/7 background process confirmed running. |
| **External Research Layer** | PARTIAL | External ingestion framework fully implemented (Ph36-37). Real YouTube/X/GitHub discovery providers implemented. Watchlist queries active. RSS feed discovery implemented. Bridge synthesis BROKEN (runaway loop). ~80+ duplicate bridge files present. |
| **Staleness Layer** | PARTIAL | Memory decay engine implemented. Stale memory report generated. Archive candidates identified. Staleness scan defined (PH70A). No autonomous staleness-based archiving — requires operator review for each archive decision. |
| **Review Layer** | PARTIAL | Review queue in Obsidian active (09_OPERATOR/). 13 replay plans awaiting review. 44 result files classified. Executable review queue tracked. Contradiction review queue implemented. No items have passed full operator review to promotion yet. |

**Summary:**
- IMPLEMENTED: 1/12 (Governance)
- PARTIAL: 8/12 (Memory, Watchlists, Notifications, Digests, Operator, External Research, Staleness, Review)
- PLANNING: 3/12 (Archive, Runtime, Scheduler)
- NOT_STARTED: 0/12

**24/7 readiness gap:** The system has most infrastructure components at PARTIAL state. The gap between PARTIAL and IMPLEMENTED for most layers is: (a) autonomous scheduling/triggering of already-built functions, and (b) operator approval to activate delivery and archiving behaviors.

---

## Architecture Classification Summary

| Layer | Classification | Score |
|---|---|---|
| Governance (QUANT_RESEARCH_OS) | HIGH_VALUE / IMPLEMENTED | 9/10 |
| Safety doctrine | HIGH_VALUE / IMPLEMENTED | 9/10 |
| Python research worker | IMPLEMENTED (too wide) | 6/10 |
| Startup discipline | HIGH_VALUE / IMPLEMENTED | 9/10 |
| Obsidian vault structure | HIGH_VALUE / ACTIVE | 7/10 |
| Evidence promotion chain | PARTIAL (0 facts) | 2/10 |
| Approval gate chain | PLANNING (all BLOCKED) | 1/10 |
| External research ingestion | ACTIVE / BUG | 4/10 |
| 24/7 runtime | PLANNING (PH70) | 3/10 |
| Test coverage | IMPLEMENTED | 7/10 |

**architecture_score: 58/100**

---

## Scores

| Score | Value | Notes |
|---|---|---|
| workspace_health_score | 42/100 | Strong docs + governance; zero evidence; bridge bug; root sprawl |
| architecture_score | 58/100 | Well-designed layering; implementation far ahead of evidence |
| research_os_score | 28/100 | Infrastructure built; 0 facts; all approval gates blocked; no replay validated |
| technical_debt | HIGH | Root files (23), bridge duplicates (80-100), phase-58F scripts, stale cleanup plans |
