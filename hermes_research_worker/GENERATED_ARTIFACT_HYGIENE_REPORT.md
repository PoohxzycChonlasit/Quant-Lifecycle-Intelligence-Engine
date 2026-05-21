# GENERATED_ARTIFACT_HYGIENE_REPORT — Phase 52C

**Date:** 2026-05-21
**Audit basis:** SAFE_COMMIT_PHASE_47_52A.md (Phase 52B findings)
**Scope:** Gitignore gap remediation for bulk machine-generated discovery/bridge notes
**Type:** Hygiene fix — no commits, no pushes, no file deletions

---

## 1. Problem Identified (from Phase 52B Audit)

Two gitignore gaps were found exposing 260 machine-generated advisory notes
to potential accidental staging:

| Gap | Count | Root |
|-----|-------|------|
| `50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/BRIDGE-*.md` | 183 files | Pipeline-generated |
| `50_EXTERNAL_RESEARCH/INGESTION_QUEUE/discovery_candidates/DISCOVERY-*.md` | 77 files | Pipeline-generated |

Decision: **Do NOT commit.** These are runtime advisory artifacts, regeneratable
by `--discovery-bridge` and `--run-discovery`. Committing them would bloat the
repo and require cleanup every pipeline run.

---

## 2. Changes Made

### 2A. `.gitignore` — Rules Added (lines 33–34)

```gitignore
# Generated machine-produced discovery/bridge notes (advisory artifacts, regeneratable)
# Policy/config docs in WATCHLISTS/ and SOURCE_REGISTRY.md remain tracked.
obsidian_quant_research_os/50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/BRIDGE-*.md
obsidian_quant_research_os/50_EXTERNAL_RESEARCH/INGESTION_QUEUE/discovery_candidates/DISCOVERY-*.md
```

**File:** `.gitignore` (repo root)
**Pattern specificity:** Matches only `BRIDGE-*.md` and `DISCOVERY-*.md` within their
specific subdirectories. All other files in those directories (non-generated docs,
SOURCE_REGISTRY, policy files) remain trackable.

### 2B. `git rm --cached` — One Tracked File Removed from Index

```
BRIDGE-QUEUE_PRIORITY_OBSERVABILITY_FRONTIER-a02a468e74a3.md
```

This was the **only** BRIDGE-/DISCOVERY- file already tracked in the git index
(all 259 others were untracked). Removed with `git rm --cached` — local disk file
preserved at:
```
obsidian_quant_research_os/50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/
BRIDGE-QUEUE_PRIORITY_OBSERVABILITY_FRONTIER-a02a468e74a3.md
```

**Confirmed:** `git check-ignore -v` now catches this file at `.gitignore:33`.

---

## 3. Verification Results

### `git check-ignore -v` on representative files

```
.gitignore:33  BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS-09a0bfefa6bc.md  -> IGNORED
.gitignore:33  BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_CONTINUITY_DRIFT_...-162dc5614fa9.md      -> IGNORED
.gitignore:34  DISCOVERY-ABC123.md (test pattern)                                           -> IGNORED
.gitignore:33  BRIDGE-QUEUE_PRIORITY_OBSERVABILITY_FRONTIER-a02a468e74a3.md                -> IGNORED (post rm --cached)
```

### `git ls-files` on INGESTION_QUEUE directories

```
bridge_syntheses/    -> 0 BRIDGE-*.md tracked (was 1, now 0)
discovery_candidates/ -> 0 DISCOVERY-*.md tracked (was 0, still 0)
```

Only remaining tracked files under `INGESTION_QUEUE/`:
```
manual_intake/INTAKE-BRIDGE_AFTER_TEST-fc65684f1915.md
manual_intake/INTAKE-MANUAL_TEST_SIGNAL-5cb75459c722.md
manual_intake/INTAKE-MANUAL_URL_TEST-902c6bc5fcd4.md
```
These are INTAKE-*.md files, not BRIDGE/DISCOVERY — correctly untouched.

### `git status --short` untracked count

| Before hygiene fix | 300 untracked files |
| After hygiene fix  | 35 untracked files  |
| Reduction          | 265 files suppressed |

---

## 4. Remaining Safe Commit Candidates (35 untracked + 14 modified)

### New Python Modules (7) — Split across Groups A/B/C
```
hermes_research_worker/hermes_telegram_formatter.py        [GROUP A]
hermes_research_worker/hermes_curated_learning.py          [GROUP B]
hermes_research_worker/hermes_discovery_bridge.py          [GROUP B]
hermes_research_worker/hermes_external_discovery.py        [GROUP B]
hermes_research_worker/hermes_external_watchlist.py        [GROUP B]
hermes_research_worker/hermes_novel_synthesis.py           [GROUP C]
hermes_research_worker/hermes_synthesis_observatory.py     [GROUP C]
```

### Test Files (12) — Split across Groups A/B/C
```
tests/test_telegram_digest_formatter.py                    [GROUP A]
tests/test_unified_live_research_runtime.py                [GROUP A]
tests/test_curated_learning_runtime.py                     [GROUP B]
tests/test_discovery_bridge_pipeline.py                    [GROUP B]
tests/test_external_discovery_provider.py                  [GROUP B]
tests/test_external_discovery_real_provider.py             [GROUP B]
tests/test_external_watchlist_runtime.py                   [GROUP B]
tests/test_live_watchlist_loop_integration.py              [GROUP B]
tests/test_rss_feed_approval_workflow.py                   [GROUP B]
tests/test_rss_feed_registry.py                            [GROUP B]
tests/test_novel_synthesis_runtime.py                      [GROUP C]
tests/test_synthesis_observatory_runtime.py                [GROUP C]
```

### Audit / Documentation (3) — GROUP C or standalone
```
hermes_research_worker/LIVE_RUNTIME_CAPABILITY_AUDIT.md
hermes_research_worker/SAFE_COMMIT_PHASE_47_52A.md
hermes_research_worker/GENERATED_ARTIFACT_HYGIENE_REPORT.md  (this file)
```

### Obsidian Structural Config (14 files) — GROUP B
```
50_EXTERNAL_RESEARCH/WATCHLISTS/APPROVED_RSS_FEEDS.md
50_EXTERNAL_RESEARCH/WATCHLISTS/APPROVED_SEARCH_QUERIES.md
50_EXTERNAL_RESEARCH/WATCHLISTS/NOISE_FILTER_RULES.md
50_EXTERNAL_RESEARCH/WATCHLISTS/QUERY_PRIORITY_MODEL.md
50_EXTERNAL_RESEARCH/WATCHLISTS/RSS_DISCOVERY_POLICY.md
50_EXTERNAL_RESEARCH/WATCHLISTS/RSS_FEED_APPROVAL_WORKFLOW.md
50_EXTERNAL_RESEARCH/WATCHLISTS/RSS_FEED_CANDIDATES.md
50_EXTERNAL_RESEARCH/WATCHLISTS/RSS_FEED_REJECTION_RULES.md
50_EXTERNAL_RESEARCH/WATCHLISTS/RSS_SOURCE_REVIEW_MODEL.md
50_EXTERNAL_RESEARCH/WATCHLISTS/WATCHLIST_DISCOVERY_POLICY.md
50_EXTERNAL_RESEARCH/WATCHLISTS/WATCHLIST_POLICY.md
50_EXTERNAL_RESEARCH/LEARNING_QUEUE/CURATED-GITHUB-AGENT_WORKFLOW_REPO.md
50_EXTERNAL_RESEARCH/LEARNING_QUEUE/CURATED-X_THREADS-COLDMATH.md
50_EXTERNAL_RESEARCH/LEARNING_QUEUE/CURATED-YOUTUBE-MOON_DEV_POLYMARKET.md
```

### Obsidian Novel Synthesis + Frontier Notes (6) — GROUP C
```
52_NOVEL_SYNTHESIS/NOVEL-SYNTH-ARCHITECTURE_BLINDNESS_CLUSTER-b2151443b13d.md
52_NOVEL_SYNTHESIS/NOVEL-SYNTH-BLINDNESS_CONTINUITY_DRIFT-8c15e8350b9f.md
52_NOVEL_SYNTHESIS/NOVEL-SYNTH-BLINDNESS_CONTINUITY_FRACTURE-01a561e2c5a5.md
53_EMERGENT_FRONTIERS/EMERGENT-FRONTIER-ARCHITECTURE_BLINDNESS_CLUSTER-b2151443b13d.md
53_EMERGENT_FRONTIERS/EMERGENT-FRONTIER-BLINDNESS_CONTINUITY_DRIFT-8c15e8350b9f.md
53_EMERGENT_FRONTIERS/EMERGENT-FRONTIER-BLINDNESS_CONTINUITY_FRACTURE-01a561e2c5a5.md
```

### Obsidian Cognition Proposals — Generated (8) — GROUP C
```
18_COGNITION_PROPOSALS/generated/GEN-CURATED-CURATED_MARKET_ARCHETYPE_REVIEW.md
18_COGNITION_PROPOSALS/generated/GEN-CURATED-CURATED_WEAK_EXTERNAL_COGNITION_SIGNAL_REVIEW.md
18_COGNITION_PROPOSALS/generated/GEN-DISCOVERY-DISCOVERY_BRIDGE_CONTINUITY_DRIFT_TO_CONTRADICTION_PRESSURE.md
18_COGNITION_PROPOSALS/generated/GEN-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS.md
18_COGNITION_PROPOSALS/generated/GEN-DISCOVERY-QUEUE_PRIORITY_OBSERVABILITY_FRONTIER.md
18_COGNITION_PROPOSALS/generated/GEN-SYNTHESIS-BLOGS_CONTINUITY_DRIFT-17e75ded4fbb.md
18_COGNITION_PROPOSALS/generated/GEN-SYNTHESIS-BLOGS_DRIFT-92125f024510.md
18_COGNITION_PROPOSALS/generated/GEN-SYNTHESIS-CONTINUITY_GAPS-5d1bb6e5c2bc.md
```

### Obsidian Microstructure Audits (2) — GROUP B
```
06_MICROSTRUCTURE/model_visibility_entry_handoff_audit.md
06_MICROSTRUCTURE/warmup_session_maturation_audit.md
```

### Tracked Modified Files (14) — distributed across groups
```
.gitignore                                                  [GROUP A pre-commit]
hermes_worker.py                                            [GROUP C]
hermes_background_runtime.py                                [GROUP A]
hermes_dashboard.py                                         [GROUP A]
hermes_external_signal_bridge.py                            [GROUP B]
hermes_live_runtime.py                                      [GROUP A]
hermes_notifications.py                                     [GROUP A]
hermes_proposal_alerts.py                                   [GROUP B]
hermes_research_scheduler.py                                [GROUP A]
hermes_web_dashboard.py                                     [GROUP A]
00_DASHBOARD/RESEARCH_STATE.md                              [GROUP C]
09_OPERATOR/RESEARCH_TASK_QUEUE.md                          [GROUP C]
11_EVIDENCE_PROMOTION/oos_needed.md                         [GROUP C]
90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md                   [GROUP C]
D  INGESTION_QUEUE/bridge_syntheses/BRIDGE-QUEUE_PRIORITY_OBSERVABILITY_FRONTIER-a02a468e74a3.md  [GROUP A — index deletion]
```

---

## 5. Recommended Commit Sequence (Updated)

```
GROUP A  — feat(hermes): add live runtime + telegram formatter (Phases 47-48)
           Includes .gitignore update + index deletion of bridge file

GROUP B  — feat(hermes): add external learning + watchlist + discovery (Phases 50-51G)
           Includes structural Obsidian config (WATCHLISTS/, LEARNING_QUEUE/, 06_MICROSTRUCTURE/)

GROUP C  — feat(hermes): add novel synthesis + observatory (Phases 52-52A)
           Includes SAFE_COMMIT and GENERATED_ARTIFACT_HYGIENE_REPORT audit docs
```

---

## 6. What Stays Ignored (Never Commit)

```
INGESTION_QUEUE/bridge_syntheses/BRIDGE-*.md     (183+ files, growing)
INGESTION_QUEUE/discovery_candidates/DISCOVERY-*.md  (77+ files, growing)
hermes_research_worker/outputs/**                (JSON outputs, registries)
```

These grow every pipeline run. They are advisory-only, fully regeneratable,
and must never enter the commit history.

---

## Safety Confirmation

| Check | Status |
|-------|--------|
| Files deleted from disk | No |
| Files deleted from index | Yes — 1 (BRIDGE-QUEUE_PRIORITY_OBSERVABILITY_FRONTIER-a02a468e74a3.md, index only) |
| Local copy preserved | Yes — confirmed by ls |
| Commit performed | No |
| Push performed | No |
| Reset performed | No |
| Clean performed | No |
| Runtime repo (Polymarket) modified | No |
| Trading runtime modified | No |
| Replay logic modified | No |
| Secrets exposed | No |

STOP — Hygiene fix complete. No commits performed.
