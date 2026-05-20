# Safe Commit Plan — Phases 33A–42
Date: 2026-05-20
Status: PLAN ONLY — operator approval required before execution

---

## Prerequisites (must be done before committing)

### Step 1 — Fix .gitignore gap (REQUIRED)

Add `hermes_research_worker/outputs/` to `.gitignore` to prevent generated JSON artifacts from being committed.

```
# Add to .gitignore:
hermes_research_worker/outputs/
```

This covers all advisory-only runtime artifacts:
- `outputs/cognition_index/*.json`
- `outputs/external_ingestion/*.json`
- `outputs/proposals/*.json` / `*.md`
- `outputs/research_lifecycle/*.json`
- `outputs/research_loop/*.json`
- `outputs/research_scoring/*.json`

### Step 2 — Untrack Obsidian app-state files (RECOMMENDED)

`workspace.json` and `graph.json` are already in `.gitignore` but were previously committed, so Git still tracks them. Stop tracking:

```
git rm --cached obsidian_quant_research_os/.obsidian/workspace.json
git rm --cached obsidian_quant_research_os/.obsidian/graph.json
```

### Step 3 — Exclude generated output files from tracked changes

Do NOT stage:
```
hermes_research_worker/outputs/cognition/frontier_pressure_summary.json
hermes_research_worker/outputs/cognition/frontier_pressure_summary.md
```

---

## Safe Commit Plan

### Commit 1 — .gitignore fix

**Files to stage:**
```
.gitignore
```

**Commit message:**
```
fix: add hermes_research_worker/outputs/ to .gitignore

Generated JSON/MD artifacts from scoring, lifecycle, proposals, and
loop outputs are advisory-only and should not be committed.
```

---

### Commit 2 — Phases 38–42 Hermes source modules + CLI

**Files to stage (explicit paths only — no `git add .`):**

```bash
git add hermes_research_worker/hermes_worker.py
git add hermes_research_worker/hermes_cognition_index.py
git add hermes_research_worker/hermes_external_ingestion.py
git add hermes_research_worker/hermes_external_intake.py
git add hermes_research_worker/hermes_external_signal_bridge.py
git add hermes_research_worker/hermes_proposal_alerts.py
git add hermes_research_worker/hermes_proposal_generation.py
git add hermes_research_worker/hermes_research_lifecycle.py
git add hermes_research_worker/hermes_research_scheduler.py
git add hermes_research_worker/hermes_research_scoring.py
git add hermes_research_worker/hermes_research_scoring_calibration.py
```

**Commit message:**
```
feat: add Phases 38-42 Hermes research worker modules

Phase 38: Curated Source Registry + Manual External Intake UX
  - hermes_external_intake.py: manual URL/text intake, 5-status source model
  - hermes_external_ingestion.py: external ingestion pipeline
  - hermes_external_signal_bridge.py: bridge synthesis from external signals

Phase 39: Scheduled Research Loop + Daily Cognition Digest
  - hermes_research_scheduler.py: 5-stage background loop, stop-file mechanism

Phase 40: Research Scoring + Frontier Priority Engine
  - hermes_research_scoring.py: 4-dimension scoring (signal/freshness/pressure/attention)

Phase 41: Research Scoring Calibration + Noise Reduction
  - hermes_research_scoring_calibration.py: raised thresholds, P0 gate, caps, dedup

Phase 42: Research Lifecycle Engine + Memory Decay + Archive Governance
  - hermes_research_lifecycle.py: NEW/ACTIVE/STALE/ARCHIVED/RESURRECTED states

Additional modules:
  - hermes_proposal_generation.py: fast proposal generation engine
  - hermes_proposal_alerts.py: Telegram proposal notifications
  - hermes_cognition_index.py: vault cognition index builder

hermes_worker.py: CLI commands for all phases added.

Safety: research-only, no trading, no replay, advisory_only outputs.
```

---

### Commit 3 — Phase 38–42 test files

**Files to stage:**
```bash
git add hermes_research_worker/tests/test_cognition_index_runtime.py
git add hermes_research_worker/tests/test_emergent_proposal_runtime.py
git add hermes_research_worker/tests/test_external_ingestion_runtime.py
git add hermes_research_worker/tests/test_external_intake_runtime.py
git add hermes_research_worker/tests/test_external_signal_bridge.py
git add hermes_research_worker/tests/test_fast_index_proposal_generation.py
git add hermes_research_worker/tests/test_proposal_telegram_alerts.py
git add hermes_research_worker/tests/test_research_lifecycle_runtime.py
git add hermes_research_worker/tests/test_research_scheduler_runtime.py
git add hermes_research_worker/tests/test_research_scoring_calibration.py
git add hermes_research_worker/tests/test_research_scoring_runtime.py
```

**Commit message:**
```
test: add Phase 38-42 runtime test suites

Covers: cognition index, external ingestion, external intake,
signal bridge, proposal generation, proposal alerts, research
scheduler, research scoring, calibration, and lifecycle engine.

All tests pass. Isolation via @contextmanager temp dir pattern.
Safety checks: no trading, no replay, no vault broad scan.
```

---

### Commit 4 — Obsidian vault updates (modified tracked files)

**Files to stage:**
```bash
git add obsidian_quant_research_os/00_DASHBOARD/OPERATOR_DASHBOARD.md
git add obsidian_quant_research_os/00_DASHBOARD/RESEARCH_STATE.md
git add obsidian_quant_research_os/02_HYPOTHESES/HYPOTHESES.md
git add obsidian_quant_research_os/03_NON_EDGE/NON_EDGE.md
git add obsidian_quant_research_os/09_OPERATOR/RESEARCH_TASK_QUEUE.md
git add obsidian_quant_research_os/13_SKILLS/RESEARCH_SKILLS_INDEX.md
git add obsidian_quant_research_os/13_SKILLS/SKILL_ROUTING_TABLE.md
git add obsidian_quant_research_os/90_MASTER_INDEX/MASTER_QUANT_OS_INDEX.md
git add obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md
```

**Commit message:**
```
docs: update Obsidian vault governance notes for Phases 38-42

Updates to operator dashboard, research state, hypotheses,
non-edge analysis, task queue, skills index, routing table,
master index, and compact state to reflect Phase 38-42 completion.
```

---

### Commit 5 — Obsidian 50_EXTERNAL_RESEARCH governance files (operator decision)

These are new vault notes created by Phase 38. They contain governance schemas and policies, not secrets. Operator should verify content before staging.

**Candidate files (operator review required):**
```bash
git add obsidian_quant_research_os/50_EXTERNAL_RESEARCH/EXTERNAL_INGESTION_POLICY.md
git add obsidian_quant_research_os/50_EXTERNAL_RESEARCH/EXTERNAL_SIGNAL_SCHEMA.md
git add obsidian_quant_research_os/50_EXTERNAL_RESEARCH/HYPE_FILTERING_RULES.md
git add obsidian_quant_research_os/50_EXTERNAL_RESEARCH/SOURCE_REGISTRY.md
git add obsidian_quant_research_os/50_EXTERNAL_RESEARCH/SOURCE_TRUST_CLASSIFICATION.md
```

**Candidate files (operator decision — test artifacts):**
```
obsidian_quant_research_os/50_EXTERNAL_RESEARCH/BLOGS/EXT-TEST_EXTERNAL_SIGNAL-*.md
obsidian_quant_research_os/50_EXTERNAL_RESEARCH/INGESTION_QUEUE/bridge_syntheses/BRIDGE-*.md
obsidian_quant_research_os/50_EXTERNAL_RESEARCH/INGESTION_QUEUE/manual_intake/INTAKE-*.md
```
> Recommendation: Exclude test intake artifacts from commit. They are transient test notes.

---

### Commit 6 — Generated Obsidian proposal notes (operator decision)

```
obsidian_quant_research_os/18_COGNITION_PROPOSALS/generated/GEN-*.md
```
> These 5 proposal notes were generated by the Hermes scoring engine. They represent real research outputs. Operator should decide whether to commit them as vault content or treat them as generated artifacts and add to `.gitignore`.

---

### Commit 7 — Checkpoint audit + commit plan (this file)

```bash
git add hermes_research_worker/CHECKPOINT_PHASE_33_42_AUDIT.md
git add hermes_research_worker/SAFE_COMMIT_PLAN_PHASE_33_42.md
```

---

## Files Explicitly Excluded from All Commits

| File | Reason |
|------|--------|
| `hermes_research_worker/outputs/**` | Generated advisory artifacts — add to .gitignore |
| `hermes_research_worker/outputs/cognition/frontier_pressure_summary.json` | Generated output |
| `hermes_research_worker/outputs/cognition/frontier_pressure_summary.md` | Generated output |
| `obsidian_quant_research_os/.obsidian/workspace.json` | Gitignored app state — untrack |
| `obsidian_quant_research_os/.obsidian/graph.json` | Gitignored app state — untrack |
| `C:\quant\Polymarket-Adaptive-Quant-Engine-v.1\*` | Protected runtime repo — untouched |

---

## Recommended Next Command

When operator approves, execute in order:

```bash
# Step 1: Fix .gitignore
# (Edit .gitignore to add hermes_research_worker/outputs/)

# Step 2: Untrack app-state files
git rm --cached obsidian_quant_research_os/.obsidian/workspace.json
git rm --cached obsidian_quant_research_os/.obsidian/graph.json

# Step 3: Commit .gitignore fix first
git add .gitignore
git commit -m "fix: add hermes_research_worker/outputs/ to .gitignore"

# Step 4: Stage and commit source modules (Commit 2)
# Step 5: Stage and commit tests (Commit 3)
# Step 6: Stage and commit Obsidian governance (Commit 4)
# Step 7: Operator decision on 50_EXTERNAL_RESEARCH and GEN-* notes
# Step 8: Commit checkpoint docs (Commit 7)
```

---

## Safety Confirmation

- Runtime behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Secrets exposed: No
- Commit performed: No
- Push performed: No
