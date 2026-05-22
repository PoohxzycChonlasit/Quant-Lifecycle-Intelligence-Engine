# Terminal S3 Status Consistency Audit

Date: 2026-05-22

Document type: read-only consistency audit.

Runtime behavior changed: No.
Live behavior changed: No.
Paper launch: No.
Replay run: No.
Code changed: No.
Tests run: none, docs-only.

---

## Scope

Determine whether the Terminal UI V2 label `S3 READY` is correct or misleading.

Reported terminal sample:

```
PolyTrade Execution Reality
...
Phase6 BLOCKED
S3 READY
```

Research evidence previously recorded:

```
S3 = CAUTION
No promotion
Evidence harvest mode
```

---

## Files Inspected

- `utils/display.py` — full render path for S3 label
- `tests/test_terminal_dashboard_display.py` — test fixture source
- `polymarket/trader.py` — `dashboard_probe_counts()` and runtime call sites
- `main.py` — display update call sites
- `docs/research/execution_reality_daily_monitor.md`
- `docs/research/sessions/2026-05-22/phase5_evidence_monitor.md`
- `docs/research/sessions/2026-05-21/warmup_session_maturation_audit.md`
- `docs/research/sessions/2026-05-21/model_visibility_entry_handoff_audit.md`
- `docs/research/sessions/2026-05-22/execution_reality_replay_gap_audit.md`
- `runtime_clean_validation_2026-05-19.md`

---

## Finding 1 — Three Separate S3 Labels Exist in the UI

### Label A: Header `| S3 [s3_status] |`

**Location:** `utils/display.py:2056–2077`, inside `_header()`.

Source: `_execution_reality["s3_status"]`, initialized as `""`.

**Runtime value: always `n/a`.** `update_execution_reality()` — the only method that can write `s3_status` — is **never called from `polymarket/trader.py` or `main.py`**. Confirmed by grep: zero matches in both files.

---

### Label B: Research Cockpit panel — SEM-C / S3 section

**Location:** `utils/display.py:2549–2590`, inside `_quant_research_panel()`.

Logic:
```python
probe0_ok = zero_size_probe_count is not None and int(zero_size_probe_count) >= 15
s3_probe_ready = bool(obs.get("s3_probe_ready", probe0_ok))
s3_hint = "READY" if s3_probe_ready else "collecting"
```

Shows `S3: READY` once the session accumulates 15 or more zero-size probe events. This threshold is met within a few minutes of any active paper session.

**This is a mechanical probe counter. It is not an evidence gate.**

---

### Label C: Test fixture

**Location:** `tests/test_terminal_dashboard_display.py:448–453`

```python
display.update_execution_reality(
    readiness_pct=65.0,
    phase6_status="BLOCKED",
    s3_status="READY",   # <-- test fixture value only
    git_clean_state="dirty",
)
```

Hardcodes `s3_status="READY"` as a rendering test input. Exact match to the reported terminal sample. This is **not** an assertion that S3 is actually READY.

---

## Finding 2 — Naming Collision

| Definition | Location | Meaning |
|---|---|---|
| Research evidence S3 | Research docs, audit reports | Stage 3 evidence readiness: warmup maturation, model visibility, MFE/MAE, paired trades, expiry |
| Probe S3 | `_quant_research_panel()` | Semantic Probe 3 mechanically initialized (zero_size_probe_count >= 15) |

The Research Cockpit panel `S3: READY` means "probe initialized." Research docs `S3 = CAUTION` means "stage 3 evidence is insufficient for promotion." These are different concepts with the same label.

---

## Finding 3 — Research Evidence State

All five research documents reviewed are consistent:

| Document | S3 verdict |
|---|---|
| `warmup_session_maturation_audit.md` 2026-05-21 | CAUTION |
| `model_visibility_entry_handoff_audit.md` 2026-05-21 | CAUTION |
| `execution_reality_replay_gap_audit.md` 2026-05-22 | CAUTION |
| `phase5_evidence_monitor.md` 2026-05-22 | NOT READY |
| `execution_reality_daily_monitor.md` 2026-05-22 | COLLECT_MORE_EVIDENCE |
| `runtime_clean_validation_2026-05-19.md` | s3_status: CAUTION |

Current readiness gates (Phase 5 evidence monitor):

| Gate | Required | Current | Status |
|---|---:|---:|---|
| Confirmed paired trades | 20 | 9 | NOT MET |
| BTC confirmed paired trades | 5 | 1 | NOT MET |
| TP/WIN confirmed outcomes | 5 | 3 | NOT MET |
| SL/LOSS confirmed outcomes | 5 | 6 | MET |
| 60s+ quote-age evidence | 1 | 1 | MET |

Phase 6 readiness: 65.0%.

Additional open S3 blockers:
- model_output_ready=false on all 42 trade opens (serialization overwrite bug)
- No expiry closes observed
- No MFE/MAE close-path truth
- Latency truth fields missing (signal_ts, decision_ts, fill_ts)
- Fill truth simulated, not executable
- Cancel/final derisk realism unproven

---

## Root Cause

The `S3 READY` label has two origins, neither of which reflects the research evidence state:

1. **Test fixture**: `test_execution_reality_header_renders_phase_a_status_fields` uses `s3_status="READY"` as a rendering test input. If observed during a test run, output exactly matches the reported terminal sample. Most likely source.

2. **Research Cockpit mechanical probe**: `S3: READY` appears in the Research Cockpit SEM-C panel whenever `zero_size_probe_count >= 15`. Met in any normal session within minutes. Does not represent evidence readiness.

---

## Correct Label

| Label candidate | Accurate? |
|---|---|
| `S3 READY` | **No** — three readiness gates open, multiple evidence blockers |
| `S3 CAUTION` | **Yes** — matches all research docs |
| `S3 NOT_PROMOTED` | **Yes** — explicit, used in audit headers |
| `S3 READY_FOR_REVIEW` | **No** — daily monitor says COLLECT_MORE_EVIDENCE |

**Recommended terminal label: `S3 CAUTION`**

---

## Issues Found (Not Fixed Here)

1. Header `s3_status` never updated at runtime — always `n/a`. Needs a runtime call site.
2. Research Cockpit `S3: READY` threshold (15 zero-size probes) too low and misleadingly named. Should be `S3 probes: initialized` or similar.
3. Test fixture uses `s3_status="READY"` — incorrect evidence value. Should be `"CAUTION"`.
4. `update_execution_reality()` not wired from trader/main to any research state. Intended flow from `terminal_ui_v2_redesign.md` not implemented.

---

## Safety Verification

- Runtime behavior changed: No
- Live behavior changed: No
- Code modified: No
- Paper runtime launched: No
- Replay tools run: No
- Tests run: none, read-only audit
- Persistent tests: unchanged
