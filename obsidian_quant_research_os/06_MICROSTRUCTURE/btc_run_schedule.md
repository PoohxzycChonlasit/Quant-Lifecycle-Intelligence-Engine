# BTC Window Run Plan

Document type: operational run plan — docs only.

Created: 2026-05-23

Updated: 2026-05-23

Runtime behavior changed: No. Live behavior changed: No.
Code changed: No. Tests: none, docs-only.

---

## Run Parameters

| Parameter | Value |
|---|---|
| Command | `python main.py` (paper default) |
| Start target | **04:00 UTC ± 30 min** |
| Minimum duration | **≥ 6 hours** (covers 04h–05h primary + 12h secondary) |
| Stop condition | ≥ 6h elapsed OR ≥ 2 BTC outcome-truth closes confirmed |

---

## Gate Targets

| Gate | Pre-run | Target | Delta needed |
|---|---:|---:|---:|
| BTC outcome-truth trades | 1 | ≥ 3 | +2 |
| Readiness (old formula) | 79% | ≥ 80% | +1 BTC trade |
| TP outcomes (all assets) | 6 | ≥ 8 | +2 |
| Paired trades (all assets) | 15 | ≥ 17 | +2 |

**Minimum success:** `BTC ≥ 3 AND readiness ≥ 80%`

---

## Expected Yield

Historical rate: 1.7 BTC opens per 04h-start session (6 sessions, 10 pre-patch BTC opens).

| Scenario | BTC added | BTC total | Readiness | BTC gate |
|---|---:|---:|---:|---|
| Conservative | 1 | 2 | 83% | NOT MET |
| Expected | 2 | 3 | 87% | **MET** |
| Optimistic | 3 | 4 | 91% | MET |

---

## Window Coverage

| Hour | BTC expectation |
|---|---|
| 04h | Primary window opens. First BTC entries likely. |
| 05h | Most productive BTC hour (6 historical opens). |
| 06h–11h | Reduced BTC. ETH accumulation continues. |
| 12h | Secondary BTC window. Additional BTC entries possible. |

---

## Pre-Run Checklist

- [ ] Start within 04:00–04:30 UTC
- [ ] Paper mode default — no `--mode live`
- [ ] JSONL path writing to `runtime/quant_data/`
- [ ] No stale processes holding file locks
- [ ] Note run ID from startup banner

---

## Post-Run Analysis

```bash
python tools/quant_data_quality.py --date YYYY-MM-DD --run-id RUN_ID --write-report
python tools/replay_analyzer.py --date YYYY-MM-DD --csv
python tools/no_entry_analyzer.py --date YYYY-MM-DD --run-id RUN_ID --write-report
```

Then update:
- `btc_harvest_window_monitor.md`
- `btc_evidence_watch.md`
- `execution_reality_daily_monitor.md`

---

## Success Conditions

| Gate | Clears when |
|---|---|
| Readiness ≥ 80% | BTC OT total reaches 2 (79% → 83%) |
| BTC task gate (≥ 3) | BTC OT total reaches 3 |
| Phase 6 review eligible | All four task gates met simultaneously |

---

## Abort Conditions

Exclude run from ledger if:
- `market_analysis_exception` > 0
- `model_output_ready=false` on consecutive cycles
- JSONL write stops due to file lock

---

## Fallback

If 0 BTC entries: do not change strategy or risk. Check `no_entry_analyzer` for `delta_extreme`
dominance. Run a second 04h session the next day. Two null sessions before investigating BTC
market availability.

---

## Do Not

- Promote S3 based on this session alone
- Change risk sizing, thresholds, or delta_extreme limits
- Count pre-outcome-truth BTC closes
- Run `--mode live`
