# Full Workspace Audit
# Quant-Lifecycle-Intelligence-Engine

**Audit Date:** 2026-05-29
**Auditor:** Claude (read-only, no changes made)
**Mode:** READ_ONLY

---

## Executive Scorecard

```
workspace_health_score:    42 / 100
architecture_score:        58 / 100
research_os_score:         28 / 100
technical_debt:            HIGH

top_duplicates:
  1. bridge_syntheses/ — ~80+ recursive DISCOVERY_BRIDGE_* files (runaway cognition-index loop)
  2. HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md — root/ and shared_ai_bootstrap/ copies
  3. cognition_status.json — outputs/cognition/ and outputs/cognition_dashboard/
  4. DISCOVERY-GITHUB-P0-INVENTORY_PRESSURE/SKEW/GLFT_MODEL — 2 hashes each in discovery_candidates/
  5. startup scripts — hermes_start.bat, start_hermes.ps1, daily_hermes_startup.ps1

top_cleanup_targets:
  1. Workspace root — 23 ARCHIVED_CANDIDATE markdown files (PHASE_*, SAFE_COMMIT_*, ROOT_*, GIT_*)
  2. bridge_syntheses/ — ~80 runaway recursive bridge notes (operator-approved deletion)
  3. phase_58f_cleanup.py / phase_58f_verify.py — one-off scripts, no longer needed
  4. docs/cleanup/ — 28 Obsidian migration plans never executed, now partially stale
  5. docs/cognition_audit/ — superseded by PH69 audit

top_missing_components:
  1. PATH_JOIN_0_77 resolution — root blocker for entire approval chain
  2. Replay evidence approval (0 of 44 existing results reviewed through promotion ladder)
  3. FACTS.md population — 0 facts promoted despite 13 weak signals and 44 replay results
  4. PH70E runtime JSONL policy — next phase step identified, not started
  5. Bridge synthesis deduplication fix — code change in hermes_discovery_bridge.py + cognition index scope
  6. 24/7 scheduler deployment — designed in PH70B, no live deployment
  7. Ph28-47 cognition implementation vs PH69 loop design reconciliation

recommended_next_phase:
  PH70E (Runtime JSONL Policy) — but only after PATH_JOIN_0_77 investigation and
  at least 1 replay evidence collection. See NEXT_30_DAYS_ROADMAP.md.
```

---

## 1. Folder Inventory

### Top-Level Directories

| Folder | Purpose | Status | Classification |
|---|---|---|---|
| `Polymarket-Adaptive-Quant-Engine-v.1/` | Trading runtime source project — protected boundary | EXISTS (minimal content visible) | HIGH_VALUE |
| `QUANT_RESEARCH_OS/` | Governance and doctrine layer — agent rules, cognition rules, safety boundaries | COMPLETE | HIGH_VALUE / IMPLEMENTED |
| `hermes_research_worker/` | Python research worker — CLI, runtime, outputs, tests | ACTIVE / LARGE | HIGH_VALUE / IMPLEMENTED |
| `obsidian_quant_research_os/` | Obsidian research vault — facts, hypotheses, frontiers, proposals, external research | ACTIVE / VERY LARGE | HIGH_VALUE / ACTIVE |
| `docs/` | Phase design docs, cleanup plans, cognition audits | LARGE / MIXED | PLANNING / PARTIAL |
| `shared_ai_bootstrap/` | Agent startup protocols, startup rules, context budget | COMPLETE | HIGH_VALUE / IMPLEMENTED |
| `reports/` | Architecture, contradiction, git, governance, setup reports | STATIC | PLANNING / ARCHIVED_CANDIDATE |
| `.claude/` | Claude Code settings | PRESENT | ACTIVE |

### docs/ Subdirectories

| Folder | Purpose | Status | Classification |
|---|---|---|---|
| `docs/phase64_runtime_mapping/` | Phase 64 runtime source inventory and probe plans | COMPLETE / FROZEN | PLANNING |
| `docs/phase67_source_design/` | Phase 67 executable source design (30 files) | COMPLETE / FROZEN | PLANNING |
| `docs/phase68_evidence_approval/` | Phase 68 evidence approval model (20 files) | COMPLETE / FROZEN | PLANNING |
| `docs/phase69_cognition_loop/` | Phase 69 cognition loop architecture (20 files) | COMPLETE / FROZEN | PLANNING |
| `docs/phase70_runtime/` | Phase 70 runtime planning (16 files, PH70A-D complete) | IN PROGRESS / PLANNING | PLANNING |
| `docs/cleanup/` | Obsidian cleanup and migration plans (28 files) | PLANNED BUT NOT EXECUTED | ARCHIVED_CANDIDATE |
| `docs/cognition_audit/` | Cognition architecture audit docs (3 files) | COMPLETE | ARCHIVED_CANDIDATE |
| `docs/audit/` | This audit output | NEW | ACTIVE |

### hermes_research_worker/ Subdirectories

| Folder | Purpose | Status | Classification |
|---|---|---|---|
| `hermes_research_worker/outputs/` | Runtime JSON/MD output state files | ACTIVE / LARGE | ACTIVE |
| `hermes_research_worker/tests/` | Test suite (75 test files) | ACTIVE | IMPLEMENTED |
| `hermes_research_worker/docs/` | Module-level documentation (14 files) | PRESENT | HIGH_VALUE |
| `hermes_research_worker/runtime/` | Runtime configuration | PRESENT | ACTIVE |

### obsidian_quant_research_os/ Subdirectories

| Folder | Purpose | Status | Classification |
|---|---|---|---|
| `00_DASHBOARD/` | Operator dashboard, research state, memory health, blocker status | ACTIVE | HIGH_VALUE |
| `00_DAILY/` | Daily session notes (1 note: 2026-05-19) | SPARSE | ACTIVE |
| `01_EXECUTABLE_TRUTH/` | Executable truth frontier (7 files) | ACTIVE | HIGH_VALUE |
| `01_FACTS/` | Promoted facts (FACTS.md) | EMPTY (0 facts) | HIGH_VALUE |
| `02_HYPOTHESES/` | Research hypotheses | ACTIVE | HIGH_VALUE |
| `03_NON_EDGE/` | Non-edge findings | ACTIVE | HIGH_VALUE |
| `04_REPLAY/` | Replay plans, requirements, intake | ACTIVE | HIGH_VALUE |
| `05_ACTIVE_FRONTIERS/` | 5 active research frontiers | ACTIVE | HIGH_VALUE |
| `05_LIFECYCLE/` | Lifecycle intelligence index | PRESENT | ACTIVE |
| `06_MICROSTRUCTURE/` | Market microstructure index | PRESENT | PLANNING |
| `06_PROPOSALS/` | Research proposal templates and examples | ACTIVE | ACTIVE |
| `07_LINEAGE_AND_CONFIDENCE/` | Evidence lineage schema and examples | ACTIVE | HIGH_VALUE |
| `07_MARKET_MEMORY/` | Market memory index | PRESENT | PLANNING |
| `08_AI_WORKFLOW/` | Hermes runtime architecture, governance docs | ACTIVE | HIGH_VALUE |
| `09_OPERATOR/` | Operator approval queue, replay plans, reviews | ACTIVE | HIGH_VALUE |
| `10_REPORTS/` | Project status snapshots, replay intelligence summary | PRESENT | ARCHIVED_CANDIDATE |
| `11_EVIDENCE_PROMOTION/` | Evidence promotion dashboard, fact candidates | ACTIVE | HIGH_VALUE |
| `12_CONTRADICTIONS/` | Contradiction index | ACTIVE | HIGH_VALUE |
| `13_AGENT_REGISTRY/` | Agent specs (5 agents) | PLANNING | PLANNING |
| `13_SKILLS/` | Skill definitions and router (9 skills) | ACTIVE | HIGH_VALUE |
| `14_OPERATIONAL_INTELLIGENCE/` | Runtime learnings, dashboard usefulness, Telegram quality | PRESENT | ACTIVE |
| `15_REPLAY_COGNITION/` | No-entry patterns, EV blindness archetypes | PRESENT | ACTIVE |
| `16_OPERATOR_WORKFLOWS/` | Workflow guides for operator review | ACTIVE | HIGH_VALUE |
| `17_CANONICAL_ENTITIES/` | 6 canonical entities (EV blindness, contradiction pressure, etc.) | ACTIVE | HIGH_VALUE |
| `18_COGNITION_PROPOSALS/` | Proposal engine architecture and generated proposals | ACTIVE | ACTIVE |
| `19_FRONTIER_PRESSURE/` | Frontier pressure architecture and examples | ACTIVE | ACTIVE |
| `20_SESSION_INTELLIGENCE/` | Session start/end guidance models | ACTIVE | HIGH_VALUE |
| `21_COGNITIVE_TIMELINES/` | Cognitive timeline architecture | ACTIVE | ACTIVE |
| `22_CONTINUOUS_COGNITION/` | Bounded observation-to-proposal flows | ACTIVE | ACTIVE |
| `50_EXTERNAL_RESEARCH/` | External research ingestion, watchlists, bridge syntheses | ACTIVE / PROBLEM | ACTIVE / DUPLICATE |
| `57_DECISION_MEMORY/` | Decision memory (Phase 57C) | PRESENT | ACTIVE |
| `86_EXECUTABLE_REVIEW_QUEUE/` | Executable review queue | PRESENT | ACTIVE |
| `87_EXECUTABLE_APPROVAL_GATE/` | Executable approval gate | PRESENT | ACTIVE |
| `88_EXECUTABLE_BLOCKERS/` | Executable blocker tracking | PRESENT | ACTIVE |
| `89_EXECUTABLE_UNLOCK/` | Executable unlock tracking | PRESENT | ACTIVE |
| `90_EXECUTABLE_DASHBOARD/` | Executable state dashboard | PRESENT | ACTIVE |
| `90_MASTER_INDEX/` | Master index, compact state, models | ACTIVE | HIGH_VALUE |
| `91_EXECUTABLE_OPERATOR_REVIEW/` | Executable operator review | PRESENT | ACTIVE |

---

## 2. File Inventory

### Root-Level Files (35 markdown + 4 scripts)

**CRITICAL FINDING: The workspace root contains 35 phase checkpoint and handoff documents that belong in `docs/` or an archive layer. These represent significant housekeeping debt.**

| File | Type | Status | Classification |
|---|---|---|---|
| `README.md` | Project overview | VALID | HIGH_VALUE |
| `PROJECT_DISCOVERY_REPORT.md` | Phase 0 discovery | VALID | HIGH_VALUE |
| `GIT_BOOTSTRAP_REPORT.md` | Git setup report | HISTORICAL | ARCHIVED_CANDIDATE |
| `CANONICAL_ROOT_REBINDING_REPORT.md` | Root rebinding | HISTORICAL | ARCHIVED_CANDIDATE |
| `CONTINUITY_HANDOFF_TEMPLATE.md` | Handoff template | VALID | HIGH_VALUE |
| `DAILY_CONTINUITY_HANDOFF_DISCIPLINE.md` | Daily discipline | VALID | HIGH_VALUE |
| `DAILY_RESEARCH_OPERATING_CYCLE.md` | Operating cycle | VALID | HIGH_VALUE |
| `HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md` | Workflow doc | DUPLICATE (also in shared_ai_bootstrap/) | DUPLICATE |
| `LEGACY_ROOT_DRIFT_ANALYSIS.md` | Root drift | HISTORICAL | ARCHIVED_CANDIDATE |
| `PRACTICAL_HERMES_WORKFLOW_EXAMPLES.md` | Workflow examples | VALID | HIGH_VALUE |
| `RESEARCH_SESSION_HANDOFF_MODEL.md` | Handoff model | VALID | HIGH_VALUE |
| `ROOT_CLASSIFICATION_REPORT.md` | Root cleanup | HISTORICAL | ARCHIVED_CANDIDATE |
| `ROOT_CLEANUP_REPORT.md` | Root cleanup | HISTORICAL | ARCHIVED_CANDIDATE |
| `ROOT_FINAL_STATE.md` | Root state | HISTORICAL | ARCHIVED_CANDIDATE |
| `ROOT_NORMALIZATION_STRATEGY.md` | Root normalization | HISTORICAL | ARCHIVED_CANDIDATE |
| `WORKSPACE_ROOT_NORMALIZATION_PLAN.md` | Normalization plan | HISTORICAL | ARCHIVED_CANDIDATE |
| `GIT_SUBMODULE_404_DIAGNOSTIC_REPORT.md` | Git diagnostic | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_57C_MEMORY_REPORT.md` | Phase 57C | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_62_CONTRADICTION_CHECKPOINT.md` | PH62 checkpoint | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_63_CHECKPOINT.md` | PH63 checkpoint | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_63_HANDOFF.md` | PH63 handoff | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_65_EXECUTABLE_COGNITION_CHECKPOINT.md` | PH65 checkpoint | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_65_EXECUTABLE_HANDOFF.md` | PH65 handoff | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_66_EVIDENCE_FARMING_CHECKPOINT.md` | PH66 checkpoint | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_66_EVIDENCE_FARMING_HANDOFF.md` | PH66 handoff | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_67_SOURCE_DESIGN_CHECKPOINT.md` | PH67 checkpoint | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_67_SOURCE_DESIGN_HANDOFF.md` | PH67 handoff | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_68_EVIDENCE_APPROVAL_CHECKPOINT.md` | PH68 checkpoint | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_68_EVIDENCE_APPROVAL_HANDOFF.md` | PH68 handoff | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_69_COGNITION_LOOP_CHECKPOINT.md` | PH69 checkpoint | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_69_COGNITION_LOOP_HANDOFF.md` | PH69 handoff | HISTORICAL | ARCHIVED_CANDIDATE |
| `PHASE_69_COGNITION_SYSTEM_AUDIT.md` | PH69 audit | HISTORICAL | ARCHIVED_CANDIDATE |
| `SAFE_COMMIT_PHASE_53_56.md` | Safe commit log | HISTORICAL | ARCHIVED_CANDIDATE |
| `SAFE_COMMIT_PHASE_53_56_COMPLETE.md` | Safe commit log | HISTORICAL | ARCHIVED_CANDIDATE |
| `SAFE_COMMIT_PHASE_57C_COMPLETE.md` | Safe commit log | HISTORICAL | ARCHIVED_CANDIDATE |
| `daily_hermes_startup.ps1` | Startup script | UNKNOWN if active | REVIEW |
| `hermes_start.bat` | Startup batch | UNKNOWN if active | REVIEW |
| `install_hermes_cli.ps1` | CLI installer | HISTORICAL | ARCHIVED_CANDIDATE |
| `start_hermes.ps1` | Startup script | UNKNOWN if active | REVIEW |

**Summary:** 23 of 35 root markdown files are ARCHIVED_CANDIDATE. Only ~12 are operationally relevant.

### Python Module Summary (hermes_research_worker/)

| Category | Count | Status |
|---|---|---|
| Core worker/config | 9 | IMPLEMENTED |
| Cognition/memory/linker | 6 | IMPLEMENTED |
| Evidence/research state | 6 | IMPLEMENTED |
| Governance/operator | 4 | IMPLEMENTED |
| Skill router/audit | 2 | IMPLEMENTED |
| External data/watchlists | 8 | IMPLEMENTED |
| Notifications/Telegram | 5 | IMPLEMENTED |
| Advanced cognition (synthesis, graph, reasoning) | 6 | IMPLEMENTED |
| Decision memory | 3 | IMPLEMENTED |
| Compression/archive lifecycle | 4 | IMPLEMENTED |
| Contradiction system | 6 | IMPLEMENTED |
| Executable evidence farming | 10 | IMPLEMENTED |
| Session edge tracking | 4 | IMPLEMENTED |
| Research scoring/lifecycle | 3 | IMPLEMENTED |
| Governance router/consolidation | 3 | IMPLEMENTED |
| Dashboard/web | 3 | IMPLEMENTED |
| One-off cleanup/phase scripts | 2 | OBSOLETE |
| **TOTAL** | **~94** | |

**Test files:** 75 test files covering all major modules.

---

## 3. Runtime Inventory

### Hermes Runtime Components

| Component | File | Status |
|---|---|---|
| Main CLI entry | hermes_worker.py | ACTIVE — 200+ CLI commands |
| Background loop | hermes_background_runtime.py | IMPLEMENTED |
| Cognition runtime | hermes_cognition_runtime.py | IMPLEMENTED |
| Live runtime | hermes_live_runtime.py | IMPLEMENTED (smoke tested Ph47) |
| Startup runtime | hermes_startup_runtime.py | IMPLEMENTED |
| Web dashboard | hermes_web_dashboard.py | IMPLEMENTED (port 8484) |
| Research scheduler | hermes_research_scheduler.py | IMPLEMENTED |
| Telegram | hermes_telegram.py | IMPLEMENTED (confirmed SENT in Ph33B) |

### Runtime State Summary (from outputs/)

| Output | Status |
|---|---|
| `outputs/startup_reports/` | 1 startup report (2026-05-19) |
| `outputs/cognition/` | 25+ cognition JSON+MD summaries |
| `outputs/cognition_memory/` | JSONL memory ledger, latest snapshot |
| `outputs/proposals/` | Sent alerts JSON + preview MD |
| `outputs/external_ingestion/` | Digest + queue status JSONs |
| `outputs/research_scoring/` | 8 scoring and calibration JSONs |
| `outputs/research_lifecycle/` | 4 lifecycle JSONs |
| `outputs/research_loop/` | Smoke test log files (Ph47, Ph51G) |
| `outputs/curated_learning/` | Proposals + status JSONs |
| `outputs/external_watchlist/` | 8 watchlist + RSS discovery JSONs |
| `outputs/novel_synthesis/` | Synthesis registry, graph, emergent frontiers |
| `outputs/novel_synthesis_observatory/` | Explanation + lineage |
| `outputs/graph_intelligence/` | Entity index, clusters, links |
| `outputs/quant_learning/` | Curriculum + topic registry |
| `outputs/quant_reasoning/` | Reasoning map + graph |
| `outputs/memory_decay/` | Stale memory report, archive candidates |
| `outputs/governance/` | Governance router state + notification log |
| `outputs/operator_actions/` | Action queue, escalation actions |
| `outputs/governance_consolidation/` | Health, inventory, risks |
| `outputs/telegram/` | Delivery audit + 4 preview MD files |
| `outputs/real_ingestion/` | Approved channels/handles/repos |
| `outputs/cognition_dashboard/` | index.html + cognition_status.json |
| `outputs/contradiction_*/` | Multiple contradiction output directories |
| `outputs/executable_*/` | Multiple executable farming output directories |
| `outputs/session_edge_*/` | Session edge output directories |
| `outputs/decision_memory/` | Decision memory outputs |

**Runtime was last run:** 2026-05-19 (startup report timestamp). Research state last updated 2026-05-29.

### Startup Scripts (root)

| Script | Status | Notes |
|---|---|---|
| `hermes_start.bat` | PRESENT | Likely calls `python hermes_worker.py --live` |
| `start_hermes.ps1` | PRESENT | PowerShell equivalent |
| `daily_hermes_startup.ps1` | PRESENT | Daily startup discipline wrapper |
| `install_hermes_cli.ps1` | PRESENT | CLI installer — likely outdated |

---

## 4. Obsidian Inventory

### Vault Structure Summary

| Section | Folder Range | Status | Note |
|---|---|---|---|
| Dashboard | 00_DASHBOARD | ACTIVE | Core operator entry point |
| Daily notes | 00_DAILY | SPARSE (1 note) | Underused |
| Evidence | 01_FACTS, 01_EXECUTABLE_TRUTH | ACTIVE | FACTS=0, locked |
| Research | 02_HYPOTHESES, 03_NON_EDGE | ACTIVE | 13 weak signals |
| Replay | 04_REPLAY | ACTIVE | 0 approved plans |
| Lifecycle/Micro/Memory | 05-07 | PARTIAL | Stubs, low content |
| AI Workflow | 08_AI_WORKFLOW | ACTIVE | Architecture docs present |
| Operator | 09_OPERATOR | ACTIVE | Queue active |
| Reports | 10_REPORTS | PRESENT | 2 reports |
| Evidence Promotion | 11_EVIDENCE_PROMOTION | ACTIVE | 0 fact candidates |
| Contradictions | 12_CONTRADICTIONS | ACTIVE | Index present |
| Agent Registry | 13_AGENT_REGISTRY | PLANNING | 5 agent specs |
| Skills | 13_SKILLS | ACTIVE | 9 skill files |
| Operational Intelligence | 14 | PRESENT | 4 files |
| Replay Cognition | 15 | PRESENT | 4 files |
| Operator Workflows | 16 | ACTIVE | 4 workflow guides |
| Canonical Entities | 17 | ACTIVE | 6 entities |
| Cognition Proposals | 18 | ACTIVE | 8 proposals (DRAFT only) |
| Frontier Pressure | 19 | ACTIVE | 7 pressure docs |
| Session Intelligence | 20 | ACTIVE | 6 docs |
| Cognitive Timelines | 21 | ACTIVE | 3 docs |
| Continuous Cognition | 22 | ACTIVE | 1+ docs |
| External Research | 50 | ACTIVE / PROBLEM | Runaway bridge_syntheses |
| Decision Memory | 57 | ACTIVE | Ph57C |
| Executable Stack | 86-91 | ACTIVE | 6 executable folders |
| Master Index | 90_MASTER_INDEX | ACTIVE | Compact state + models |

### Vault Metrics (from compact state, 2026-05-18)

| Metric | Value |
|---|---|
| note_count (sampled) | 14 (startup check scope) |
| linked_notes | 13 |
| orphan_notes | 0 |
| entity_count | 14 |
| duplicate_candidates | 0 |
| coverage_ratio | 0.9286 |

**Note:** Semantic health scan is bounded by startup rules (max 14-15 files). Full vault has 1,300+ notes — true orphan/duplicate counts are unknown.

---

## 5. Research Inventory

### Evidence Maturity

| Level | Count |
|---|---|
| FACT | 0 |
| FACT_CANDIDATE | 0 |
| REPLAY_VALIDATED | 0 |
| WEAK_SIGNAL | 13 |
| OOS_NEEDED | 0 |

**Research maturity score: 15/100**
**Research phase: weak-signal replay collection**

### Replay Collection Status

| Item | Count |
|---|---|
| Replay plans created | 13 |
| Plans approved by operator | 0 |
| Plans executed | 0 |
| Result files found | 44 (from prior sessions) |
| SUPPORTS | 9 |
| CONTRADICTS | 12 |
| INCONCLUSIVE | 16 |
| NEEDS_REVIEW | 7 |

### Task Queue Status

| Status | Count |
|---|---|
| READY | 14 |
| PENDING | 2 |
| BLOCKED | 3 |
| COMPLETED | 0 |
| TOTAL | 19 |

**Top task:** TQ-REPLAY-000-WEAK-SIGNALS — Collect replay evidence for 13 weak signals.

### Frontiers

| Frontier | Status |
|---|---|
| FRONTIER_EV_BLINDNESS | ACTIVE (primary) |
| FRONTIER_LIFECYCLE_TIMING | ACTIVE |
| FRONTIER_OBSERVABILITY | ACTIVE |
| FRONTIER_CONTINUITY_GAPS | ACTIVE |
| FRONTIER_CONTRADICTION_PRESSURE | ACTIVE |

---

## 6. Dashboard Inventory

| Dashboard | Location | Status |
|---|---|---|
| Operator Dashboard (Obsidian) | `00_DASHBOARD/OPERATOR_DASHBOARD.md` | ACTIVE |
| Research State | `00_DASHBOARD/RESEARCH_STATE.md` | ACTIVE (generated 2026-05-29) |
| Memory Health | `00_DASHBOARD/MEMORY_HEALTH.md` | PRESENT |
| Semantic Link Health | `00_DASHBOARD/SEMANTIC_LINK_HEALTH.md` | PRESENT |
| Next Best Research Actions | `00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md` | ACTIVE |
| Active Blockers | `00_DASHBOARD/ACTIVE_BLOCKERS.md` | ACTIVE |
| Research Maturity | `00_DASHBOARD/RESEARCH_MATURITY.md` | PRESENT |
| Web Dashboard (runtime) | `http://127.0.0.1:8484` | IMPLEMENTED (smoke tested) |
| Static Dashboard | `outputs/cognition_dashboard/index.html` | GENERATED |
| Contradiction Dashboard | `outputs/contradiction_dashboard/` | PRESENT |
| Executable Dashboard | `outputs/executable_dashboard/` | PRESENT |
| Executable Farming Dashboard | `outputs/executable_farming_dashboard/` | PRESENT |
| Session Edge Dashboard | `outputs/session_edge_dashboard/` | PRESENT |

---

## 7. Governance Inventory

### QUANT_RESEARCH_OS Layer

| Document | Purpose | Status |
|---|---|---|
| `GOVERNANCE/SAFETY_GOVERNANCE.md` | Master safety rules | ACTIVE |
| `GOVERNANCE/RUNTIME_BOUNDARIES.md` | Runtime boundary map | ACTIVE |
| `GOVERNANCE/RESEARCH_DOCTRINE.md` | Research-first doctrine | ACTIVE |
| `GOVERNANCE/MODEL_POLICY.md` | AI model usage rules | ACTIVE |
| `GOVERNANCE/OPERATOR_WORKFLOW.md` | Operator workflow | ACTIVE |
| `COGNITION/EVIDENCE_PROMOTION_RULES.md` | Evidence promotion gates | ACTIVE |
| `COGNITION/KNOWLEDGE_BASE_RULES.md` | Knowledge integrity rules | ACTIVE |
| `COGNITION/SEMANTIC_LINKING_RULES.md` | Wikilink conventions | ACTIVE |
| `COGNITION/CONTRADICTION_RULES.md` | Contradiction handling | ACTIVE |
| `COGNITION/RESEARCH_STATE_RULES.md` | Research state rules | ACTIVE |
| `COGNITION/MARKET_MEMORY_RULES.md` | Market memory rules | ACTIVE |
| `AI_RUNTIME/AGENT_EXECUTION_RULES.md` | Agent behavior rules | ACTIVE |
| `AI_RUNTIME/RETRIEVAL_LIMITS.md` | Context budget | ACTIVE |
| `AI_RUNTIME/TASK_ROUTING.md` | Task routing | ACTIVE |

### Approval Gates (from PH67/68)

| Gate | Status | Blocker |
|---|---|---|
| PATH_GATE | BLOCKED | PATH_JOIN_0_77 |
| RUNTIME_GATE | BLOCKED | RUNTIME_TRUTH_UNKNOWN (depends on PATH_GATE) |
| MOS_GATE | BLOCKED | MOS_UNKNOWN (depends on RUNTIME_GATE) |
| EXECUTABLE_GATE | BLOCKED | EXECUTABLE_PNL_BLOCKED (depends on MOS_GATE) |

**All 4 approval gates are BLOCKED. No executable approval is possible.**

---

## 8. Dead / Obsolete Artifacts

### HIGH PRIORITY — Dead or Stale

| Artifact | Location | Issue |
|---|---|---|
| `phase_58f_cleanup.py` | hermes_research_worker/ | One-off cleanup script — no longer needed |
| `phase_58f_verify.py` | hermes_research_worker/ | One-off verification script — no longer needed |
| `install_hermes_cli.ps1` | root | Installer script — outdated since CLI path changed |
| `docs/cleanup/` (28 files) | docs/cleanup/ | Obsidian migration plans never executed — stale |
| `docs/cognition_audit/` (3 files) | docs/cognition_audit/ | Superseded by PH69 audit |
| `hermes_research_worker/docs/SKILL_USAGE_AUDIT.md` | hermes_research_worker/docs/ | Outdated skill audit |

### ROOT PHASE FILES — Archived Candidate (23 files)

All PHASE_6X_*, SAFE_COMMIT_*, ROOT_*, GIT_* markdown files at workspace root are historical records that should move to `docs/phase_archive/` or equivalent. They are not needed for daily operation and clutter the root.

---

## 9. Duplicate Artifacts

### CRITICAL — Bridge Synthesis Runaway Duplication

**Location:** `obsidian_quant_research_os/50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/`

**Issue:** The `--external-signal-bridge` command has been run repeatedly on its own generated outputs, causing exponentially prefixed filenames:

```
BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS-...
BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS-...
BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS-...
BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS-...
BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_DISCOVERY_BRIDGE_...
```

**Estimated duplicate files:** 80-100+ near-identical bridge synthesis notes for the same FRONTIER_CONTINUITY_GAPS source.
**Severity:** HIGH — these consume Obsidian graph space, pollute search, and slow cognition index scans.
**Root cause:** Discovery bridge reads its own `bridge_syntheses/` output folder and re-bridges it on each run.

### Moderate Duplicates

| Artifact | Locations | Note |
|---|---|---|
| `HERMES_OBSIDIAN_OPERATIONAL_WORKFLOW.md` | root/ AND shared_ai_bootstrap/ | Same or similar content in two places |
| `cognition_status.json` | outputs/cognition/ AND outputs/cognition_dashboard/ | Same state file in two output directories |
| startup scripts | hermes_start.bat, start_hermes.ps1, daily_hermes_startup.ps1 | Three startup scripts with overlapping purpose |
| `QUANT_OS_COMPACT_STATE.md` reference | Compact state refers to old path `C:\quant\obsidian_quant_research_os\` | Path mismatch with actual vault at `C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os\` |

### Minor Duplicates

| Artifact | Note |
|---|---|
| DISCOVERY-GITHUB-P0-INVENTORY_PRESSURE-* (2 files with different hashes) | Same topic, different hash — possible duplicate discovery candidates |
| DISCOVERY-GITHUB-P0-INVENTORY_SKEW-* (2 files) | Same topic, different hash |
| DISCOVERY-GITHUB-P0-GLFT_MODEL-* (2 files) | Same topic, different hash |

---

## 10. Missing Architecture Pieces

| Missing Component | Priority | Blocked By |
|---|---|---|
| **PATH_JOIN_0_77 resolution** | CRITICAL | Nothing — this is the root unlock |
| Replay evidence collection (any of 13 weak signals) | CRITICAL | Operator approval of at least 1 replay plan |
| FACTS.md population (0 facts) | CRITICAL | Evidence must precede promotion |
| PH70E runtime JSONL policy | HIGH | PH70D is complete; E is next |
| Notification delivery implementation | HIGH | PH70D identifies it as BLOCKED |
| Bridge synthesis deduplication fix | HIGH | Runtime code issue (not a policy issue) |
| Obsidian migration execution | MEDIUM | 28 cleanup plans exist but were never run |
| Root cleanup (23 ARCHIVED_CANDIDATE files) | MEDIUM | No blocker — just housekeeping |
| 24/7 scheduler implementation | MEDIUM | PH70B planned it; no Python impl yet |
| Archive execution gate | MEDIUM | PH69 planned it; not implemented |
| Daily notes cadence | LOW | Only 1 daily note (2026-05-19) |
| Operator review of 44 existing replay results | HIGH | No blocker — these exist and need review |

---

## Summary Metrics

| Metric | Value |
|---|---|
| Total files (approx.) | 2,090 |
| Python modules | ~94 |
| Test files | 75 |
| Obsidian notes | ~1,300 |
| Phase planning docs | ~200 |
| Runtime outputs (JSON) | ~100+ |
| FACTS promoted | 0 |
| Weak signals | 13 |
| Research maturity | 15/100 |
| Root files needing archive | 23 |
| Bridge synthesis duplicates | ~80-100 |
| Approval gates blocked | 4/4 |
| workspace_health_score | 42/100 |
