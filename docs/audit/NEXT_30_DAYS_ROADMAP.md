# Next 30 Days Roadmap
# Quant-Lifecycle-Intelligence-Engine

**Audit Date:** 2026-05-29
**Mode:** READ_ONLY — roadmap advisory only, no changes implied

---

## Priority Framework

Priorities are ranked by impact on evidence maturity. The system has powerful infrastructure and zero validated evidence. All 30-day effort should be directed at producing the first facts, not expanding infrastructure further.

| Priority | Label | Description |
|---|---|---|
| P0 | CRITICAL | Unblocks the entire evidence chain |
| P1 | HIGH | Produces first evidence or fixes active damage |
| P2 | MEDIUM | Improves quality without blocking other work |
| P3 | LOW | Housekeeping — defer if time is short |

---

## Week 1 (Days 1-7): Unblock the Evidence Chain

### P0-1 — Resolve PATH_JOIN_0_77

**Why:** This is the root blocker for all four approval gates. Until PATH_JOIN_0_77 is resolved, no evidence can be approved, no claim can graduate from WEAK_SIGNAL, and FACTS.md stays empty.

**What it means:** PATH_JOIN_0_77 is a join between path truth sources (from the Polymarket trading engine) that has not been validated. This requires reading the actual runtime path logs or join records from `Polymarket-Adaptive-Quant-Engine-v.1/` to confirm whether path join at the 0.77 confidence threshold is achievable.

**Action:** Operator-approved bounded read of the relevant path truth source files. Create a path join evidence record. If resolved, update PATH_GATE status from BLOCKED to PARTIAL or REVIEWING.

**Scope:** Bounded read-only. No runtime mutation. Operator approval required.

---

### P0-2 — Approve and Execute 1 Replay Plan

**Why:** 13 replay plans are written, 0 are approved. 44 replay result files already exist and are classified but have never been promoted through operator review. There is no need to generate new replay commands — existing results can be reviewed first.

**Action:**
1. Operator reviews the 44 classified replay results (9 SUPPORTS, 12 CONTRADICTS, 16 INCONCLUSIVE, 7 NEEDS_REVIEW).
2. Identify 1-3 SUPPORTS results that directly address a weak signal.
3. Promote at least 1 weak signal to REPLAY_VALIDATED status.
4. Update evidence_maturity_summary.md and RESEARCH_STATE.md.

**This does not require running any new replay commands.** The 44 results already exist.

**Scope:** Operator review of existing files only. No new execution.

---

### P0-3 — Fix Bridge Synthesis Runaway Loop

**Why:** 80-100+ near-duplicate bridge synthesis notes are polluting the Obsidian vault, slowing the cognition index, and wasting operator attention. The root cause is `hermes_discovery_bridge.py` reading its own prior outputs.

**Action (code fix required):**
- In `hermes_discovery_bridge.py`, scope the discovery source scan to exclude `bridge_syntheses/` subfolder from being re-processed.
- Add a deduplication check: before writing a new bridge synthesis note, check if a note with the same core source name already exists in `bridge_syntheses/`.
- Clean up the ~80 recursive duplicate files (operator-approved deletion).

**Scope:** Code change in 1 file + vault cleanup. No governance changes needed.

---

## Week 2 (Days 8-14): First Fact Candidate

### P1-1 — Promote First FACT_CANDIDATE

**Why:** If Week 1 produces at least 1 REPLAY_VALIDATED signal, Week 2 can move toward the first FACT_CANDIDATE. A fact candidate does not require OOS validation — it requires replay validation + operator review.

**Action:**
1. Run evidence promotion analysis (`hermes_worker.py --evidence-analysis`).
2. If any signal has moved to REPLAY_VALIDATED, evaluate it for fact candidate status.
3. Write a fact candidate entry in `11_EVIDENCE_PROMOTION/fact_candidates.md`.
4. Schedule operator review.

**Scope:** Research-only. No runtime changes. Operator final review required.

---

### P1-2 — PH70E Runtime JSONL Policy

**Why:** PH70D identified RUNTIME_JSONL as BLOCKED pending a formal policy. This is blocking the runtime source contract and will block any future operator-supervised read of JSONL logs.

**Action:** Create `docs/phase70_runtime/PH70E_RUNTIME_JSONL_POLICY.md` defining:
- Which JSONL files are read-approved under what operator conditions
- Scope limits (file size, recency window)
- Output requirements (research-only, no runtime feedback)
- Approval gate for each JSONL access type

**Scope:** Documentation only. No Python implementation required for PH70E.

---

### P1-3 — Reconcile Ph28-47 Python Cognition with PH69 Design

**Why:** The cognition loop designed in PH69 (INGEST→CLASSIFY→MEMORY→CONTRADICTION→REVIEW→PROPOSAL→NOTIFICATION→OPERATOR→ARCHIVE) and the Python cognition loop built in Phases 28-47 are separate artifacts that have never been compared. If they are materially different, one or both is wrong.

**Action:** Create a reconciliation document (`docs/phase69_cognition_loop/PH69_PYTHON_RECONCILIATION.md`) that:
- Maps each PH69 loop stage to the Python module that implements it (if any).
- Identifies stages with no Python implementation.
- Identifies Python modules that have no PH69 stage equivalent.

**Scope:** Documentation review only. No code changes.

---

## Week 3 (Days 15-21): Cleanup and 24/7 Foundation

### P2-1 — Root File Archive

**Why:** 23 phase checkpoint/handoff files at the workspace root are housekeeping debt. They clutter the workspace and confuse the startup context.

**Action:** Create `docs/phase_archive/` and move (with git tracking) all root PHASE_*, SAFE_COMMIT_*, ROOT_*, GIT_* markdown files there. Update README.md to reflect the new location.

**Scope:** File moves only. Git commit. No content changes.

---

### P2-2 — Compact State Path Correction

**Why:** The compact state (`90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`) references the old path `C:\quant\obsidian_quant_research_os\` instead of the correct `C:\quant\Quant-Lifecycle-Intelligence-Engine\obsidian_quant_research_os\`. This can cause silent path resolution failures.

**Action:** Update the path reference in `QUANT_OS_COMPACT_STATE.md`. Verify that `hermes_paths.py` uses the correct path (it likely does — the compact state reference may be an historical note, but it should be corrected for accuracy).

**Scope:** 1-2 line edit in compact state. No Python changes needed unless hermes_paths.py is also wrong.

---

### P2-3 — PH70F: 24/7 Scheduler Implementation Skeleton

**Why:** PH70B designed the scheduler model. A minimal Python scheduler skeleton (cron-style timing, no autonomous execution, operator-reviewed digest on schedule) would make the PH70 planning concrete.

**Action:** Create `hermes_research_worker/hermes_research_scheduler_v2.py` (or extend the existing `hermes_research_scheduler.py`) implementing:
- A configurable cadence (daily, weekly)
- A dry-run mode that logs "would run X at Y" without executing
- Operator-facing schedule status command

**Scope:** Python implementation. No deployment required. Dry-run only. Tests required.

---

### P2-4 — Phase 58F Script Cleanup

**Why:** `phase_58f_cleanup.py` and `phase_58f_verify.py` are one-off scripts from Phase 58F that have no ongoing purpose. They clutter the module list.

**Action:** Confirm the scripts are no longer needed (Phase 58F is complete), then remove them from `hermes_research_worker/`. Remove corresponding test references if any.

**Scope:** File deletion after operator confirmation.

---

## Week 4 (Days 22-30): Evidence Acceleration

### P1-4 — Execute 3 More Operator-Approved Replay Reviews

**Why:** The first REPLAY_VALIDATED signal proves the evidence pipeline works. Weeks 4 should push 3 more signals through review.

**Action:** For each of the 9 SUPPORTS results in the replay corpus:
1. Match against weak signal claims.
2. Write a minimal evidence summary note.
3. Flag for operator review.

Goal: 4 total REPLAY_VALIDATED signals by Day 30.

---

### P2-5 — Daily Notes Cadence

**Why:** `00_DAILY/` has 1 note dated 2026-05-19 — 10 days of no daily notes. A daily note is the lowest-effort artifact and anchors operator attention.

**Action:** Establish a discipline of writing a daily note after each research session. Notes need only record: what was reviewed, any new weak signals spotted, any operator actions taken.

**Scope:** Process change only. No code change.

---

### P3-1 — Obsidian Cleanup Plan Execution (Partial)

**Why:** 28 Obsidian cleanup/migration plans exist in `docs/cleanup/` but were never executed. The vault has grown beyond the planned structure.

**Action:** Execute the lowest-risk batch from `docs/cleanup/OBSIDIAN_SAFE_MOVE_GROUPS.md`. Focus on folders with clear destination and no active wikilinks at risk.

**Scope:** Vault file moves only. Operator-approved. Staged, not all-at-once.

---

### P3-2 — Remove Agent Registry / Skills Numbering Collision

**Why:** `13_AGENT_REGISTRY/` and `13_SKILLS/` share prefix 13, causing Obsidian navigation confusion.

**Action:** Renumber one folder (e.g., move `13_AGENT_REGISTRY/` to `23_AGENT_REGISTRY/` or similar) to clear the collision.

**Scope:** Folder rename + wikilink updates. Low risk if done carefully.

---

## 30-Day Success Criteria

| Criterion | Target |
|---|---|
| PATH_JOIN_0_77 | Investigated — PARTIAL or RESOLVED |
| Replay plans approved | At least 1 |
| REPLAY_VALIDATED signals | At least 1 (target: 4) |
| FACT_CANDIDATES | At least 1 |
| FACTS promoted | 0 (requires OOS first — no shortcut) |
| Bridge synthesis duplication | FIXED — no more recursive naming |
| Root file count | Down from 35 to <15 |
| PH70E | COMPLETE (docs) |
| Ph28-47 / PH69 reconciliation | COMPLETE (docs) |
| Daily notes | At least 20 of 30 days covered |
| Research maturity score | From 15 → target 35-40 |

---

## What NOT to Build in the Next 30 Days

The following would be premature given the current evidence state:

| Do NOT build | Reason |
|---|---|
| More cognition pattern modules | 6 already exist with 0 facts to reason about |
| Multi-agent routing expansion | 1 agent exists; multi-agent is premature |
| Autonomous notification delivery | Still BLOCKED by PH70D — policy must precede delivery |
| More external ingestion sources | Fix bridge loop before adding sources |
| More synthesis layers | Novel synthesis, observatory, quant reasoning all have outputs with no validated evidence upstream |
| PH71+ planning | PH70 is not complete; plan ahead only after execution validates the current layer |
| More proposal generation | 8 DRAFT proposals exist; none have been operator-approved; new proposals dilute attention |

---

## Recommended Next Phase

**PH70E** (Runtime JSONL Policy) — documentation only, no new Python — is the logical next step in the phase sequence.

**But the higher-leverage work is outside the phase sequence:**
- Resolving PATH_JOIN_0_77
- Executing replay evidence review on the 44 existing results
- Fixing the bridge synthesis runaway loop

These three actions would increase `research_os_score` from 28 to an estimated 50+ without any new Python code.

**Recommended Phase Label:** PH70E + Evidence Unlock Sprint

---

## Risk Register

| Risk | Probability | Impact | Mitigation |
|---|---|---|---|
| PATH_JOIN_0_77 cannot be resolved from available data | MEDIUM | HIGH | Document what data is missing; create explicit operator decision record |
| Bridge synthesis fix introduces new dedup bugs | LOW | MEDIUM | Test with dry-run before writing; scope to bridge_syntheses/ subfolder only |
| Vault cleanup moves break wikilinks | MEDIUM | MEDIUM | Use docs/cleanup/ rollback plan; validate links before commit |
| Evidence review promotes wrong evidence prematurely | LOW | HIGH | Keep operator approval gate; no auto-promotion allowed |
| Daily note discipline not maintained | HIGH | LOW | Low cost to start; low cost if missed |
