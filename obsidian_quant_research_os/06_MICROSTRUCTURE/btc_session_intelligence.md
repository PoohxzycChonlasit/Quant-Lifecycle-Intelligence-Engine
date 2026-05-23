# BTC Session Intelligence Audit

Document type: read-only BTC session window analysis.

Created: 2026-05-23

Updated: 2026-05-23

Runtime behavior changed: No. Live behavior changed: No.
Code changed: No. Tests: none, docs-only.

---

## Classification

```text
BTC_ACTIVE_WINDOW
```

BTC produces entries across multiple UTC hours but at very low rates (< 0.5%).
No hour qualifies as BTC_HIGH_SIGNAL_WINDOW (requires ≥2 BTC TP outcome-truth — current: 0).
Primary active window: **04h–05h UTC**.

---

## Hour Summary

| Hour | Decisions | Entry% | Actual opens | Class |
|---|---:|---:|---:|---|
| 00h | 644 | 0.0% | 0 | DORMANT |
| 01h | 639 | 0.0% | 0 | DORMANT |
| 02h | 466 | 0.4% | 3 | LIGHT |
| 03h | 765 | 0.0% | 1 | LIGHT |
| 04h | 1082 | 0.1% | 4 | **ACTIVE** |
| 05h | 1641 | 0.0% | 6 | **ACTIVE** |
| 06h | 1995 | 0.0% | 2 | LIGHT |
| 07h | 1908 | 0.0% | 0 | DORMANT |
| 08h | 2612 | 0.0% | 3 | LIGHT |
| 09h | 2358 | 0.0% | 1 | LIGHT |
| 10h | 1876 | 0.1% | 1 | LIGHT |
| 11h | 628 | 0.3% | 2 | LIGHT |
| 12h | 1251 | 0.1% | 4 | **ACTIVE** |
| 13h | 1073 | 0.0% | 0 | DORMANT |
| 14h | 1091 | 0.2% | 2 | LIGHT |
| 15h | 824 | 0.0% | 1 | LIGHT ← only outcome-truth BTC |
| 16h | 843 | 0.1% | 1 | LIGHT |
| 17h–23h | — | 0.0% | 0–1 | DORMANT |

Total BTC opens: 30 (instrumentation era). Outcome-truth: 1 (SL only, 15h).

---

## Active Window Detail

**04h–05h UTC (PRIMARY):** 11 opens (37% of all BTC), 6 sessions started here.
High decision volume + consistent entry production. Best start window for BTC accumulation.

**12h UTC (SECONDARY):** 4 opens (13%). Secondary cluster; only STRONG depth BTC entry observed.

**Long sessions:** Top 3 BTC-producing sessions (5-6 BTC each) were long runs spanning 04h through 12h+.

---

## Session Patterns

| Run | Start | BTC opens | BTC hours |
|---|---|---:|---|
| `12476_ae4fa786` | 04:25 | 5 | 04, 05, 05, 06, 02 |
| `25443b98` | 05:35 | 5 | 08, 08, 12, 16, 04 |
| `ed644582` | 13:50 | 6 | 14, 22, 02, 03, 05, 06 |
| `d6c09eac` | 11:10 | 3 | 11, 12, 14 |
| Others (8 runs) | various | 1 | — |

---

## Primary Skip Reason

`delta_extreme` blocks 40–60% of BTC decisions at every hour. This is structural — BTC's short-window price volatility makes it harder to clear EV gates than ETH at all hours.

---

## Quote Age

Single outcome-truth BTC trade (15h): entry at **48.617s** (display_snapshot_sampling, 30-60s bucket), result SL. 29 of 30 BTC entries have no quote-age data (pre-patch). No distribution possible yet.

---

## Liquidity Depth

ACCEPTABLE dominates all hours. One STRONG entry at 12h. The single outcome-truth BTC SL was at UNSTABLE depth (15h). Cannot infer depth-to-outcome pattern from n=1.

---

## Recommendation

Target session starts: **04h–05h UTC** for highest BTC entry yield.
Long sessions starting at 04h that run through 12h produce the most BTC trades per session.

Do not promote S3. Do not change strategy, risk, or execution. Evidence-gathering context only.

---

## Update Trigger

- Any new BTC outcome-truth trade
- First BTC TP observed (changes HIGH_SIGNAL classification eligibility)
- BTC n reaches 5+ outcome-truth (enables depth-to-outcome analysis)
