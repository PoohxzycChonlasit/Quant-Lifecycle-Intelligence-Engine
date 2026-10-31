---
title: "CR-001 | Coin Research — Source & Research Feasibility"
date: 2026-10-31
status: DRAFT_OPERATOR_REVIEW
source_status: CANDIDATE_SOURCE
research_scope: [AMR, OV1, QLIE-Polymarket]
run_mode: manual_scoped_deep_research
runtime_authority: NONE
fact_promotion: NONE
trading_authority: NONE
---

# CR-001 — Coin Research: initial blueprint and feasibility audit

**Prepared:** 2026-10-31 (Asia/Bangkok)  
**Proposed location:** `obsidian_quant_research_os/50_EXTERNAL_RESEARCH/INGESTION_QUEUE/manual_intake/CR-001_COIN_RESEARCH_FEASIBILITY_2026-10-31.md`  
**Authority:** Operator-review draft; no strategy, replay, paper, testnet, wallet, live, or data-collection authorization.  
**Status of repository write:** prepared outside Git repository pending separately authorized Git commit/push.  
**Do not automatically promote any claim to FACT.**

## 0. Decision summary

The existing Quant-Lifecycle-Intelligence-Engine (QLIE) already has a research-only Obsidian vault, source registry, Hermes research worker, evidence promotion, contradiction handling and daily research practice. **Do not build a second research OS.** Extend the current operator-curated external research queue with a scoped `Coin Research` line of inquiry and deliver read-only research packets to two independent projects:

* **AMR** — Binance USDⓈ-M crypto perpetual-futures, regime/signal/cost/point-in-time research.
* **OV1** — Deribit BTC options/volatility, physical `P` versus risk-neutral `Q`, options-chain/hedge/fees/liquidity source feasibility.

QLIE's original **Polymarket** context remains protected. Its research-source registry can retain prediction-market microstructure and execution studies as secondary cross-application references, but the Coin Research mission does **not** modify the Polymarket runtime.

**Recommended next gate: CR-001 Source Rights & Causal Data Feasibility (manual, documents only)**. This has priority over discovering dozens of alpha signals: a compelling strategy is not testable without licensed, sufficiently complete, point-in-time and executable input data.

## 1. Confirmed repository observations (read-only GitHub connector, 2026-10-31)

| Repository | Observed Git state | Observation | Limit |
|---|---|---|---|
| QLIE | `main` `0fbc56df7181f80989be0854052b5d1de50f1611`; main commit dated 2026-06-04 | Research-first design; `obsidian_quant_research_os/50_EXTERNAL_RESEARCH/`, `QUANT_RESEARCH_OS/`, Hermes and `shared_ai_bootstrap/`. `Polymarket-Adaptive-Quant-Engine-v.1` is a Git **submodule** entry. | Cloud main is not evidence of latest local checkout or runtime behavior. Last commit message reports 1,970 passing and 11 failing tests; those tests were not rerun here. |
| AMR | `main` `321997f0d90eb8f3b97132485f14cb4e93d2ab09`; commit 2026-10-30 | `docs/ai_os/CURRENT_LOOP.md`: Task016 closed; synthetic prospective ETH signal compatibility; frozen P5 unchanged. | Not evidence of alpha, OOS pass, production data readiness, or live. Existing M1 full gate remains BLOCKED in project record. |
| OV1 | `main` `b744739c003a01db24e27994d90fd2fa9c742010`; 2026-10-20 | `PROJECT_STATUS.md` reports 000G closed, 001 historical/live read-only data feasibility next, real pilot data/economics incomplete. Separate task/hand-off branches exist. | Current GitHub main may lag local/task-branch evidence. Do not infer M033/holdout or provider rights from main alone. |

**Sources of repository observations:** authenticated GitHub connector responses for the exact paths listed below. Not public-web citations; verify Git SHA and effective task authority before project edits.

- QLIE `README.md`, `shared_ai_bootstrap/START_HERE_FOR_ALL_AGENTS.md`, `shared_ai_bootstrap/SKILL.md`, `obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md`, `QUANT_RESEARCH_OS/GOVERNANCE_RULES.md`.
- QLIE `obsidian_quant_research_os/50_EXTERNAL_RESEARCH/SOURCE_REGISTRY.md`, `EXTERNAL_INGESTION_POLICY.md`, `SOURCE_TRUST_CLASSIFICATION.md`, `QUANT_RESEARCH_OS/COGNITION/EVIDENCE_PROMOTION_RULES.md`, `docs/phase67_source_design/SOURCE_GAP_ANALYSIS.md`.
- AMR `AGENTS.md`, `README.md`, `docs/ai_os/CURRENT_LOOP.md`; OV1 `AGENTS.md`, `README.md`, `PROJECT_STATUS.md`, `HANDOFF.md`.

**Authority note:** QLIE source ingestion policy prohibits autonomous browsing and autonomous source expansion **inside Hermes**. This operator-requested manual scoped research package does not change that policy or automate ingestion.

## 2. Research OS: reuse existing components, add no speculative infrastructure

```text
Operator-approved question (one at a time)
  -> curated primary sources / academic papers
  -> claim, date, applicability, rights, alternative explanation
  -> source status CANDIDATE_SOURCE (never auto-TRUSTED)
  -> explicit falsifiable research hypothesis or NON_EDGE concern
  -> data/cost/point-in-time feasibility assessment
  -> operator REVIEW_REQUIRED
  -> project-specific research packet (AMR or OV1)
  -> project owner separately decides whether to open its own bounded research task
  -> project-specific tests and gates remain authoritative
```

QLIE is a **research evidence supplier**, not a shared strategy controller. No agent may automatically alter trading risk, strategies, live settings, signals or executable inputs in AMR, OV1, or the protected Polymarket runtime.

**Minimal artifact vocabulary (metadata in one note; no new DB):**

| Field | Meaning |
|---|---|
| `research_id` | Stable, non-reused CR-### label |
| `question` / `target_project` | Falsifiable question and AMR/OV1 scope |
| `source_url`, `title`, `publisher`, `published_at`, `accessed_at` | Source lineage |
| `source_kind`, `source_status`, `rights_status` | Official docs / paper / vendor; CANDIDATE_SOURCE; PERMITTED/RESTRICTED/UNKNOWN |
| `claim`, `support`, `limits`, `contradiction` | What the source actually supports and how it could fail |
| `data_fields`, `event_time`, `received_time`, `available_at` | Point-in-time availability and clock provenance |
| `testable`, `missing_evidence`, `next_probe` | One next experiment; explicit no-go if input missing |
| `reviewer`, `review_state`, `promotion_state` | Must remain review-required and unpromoted until operator action |

**Avoid duplicate notes:** keep initial candidate sources in this single packet; once operator approves a source, link existing research notes by ID. Do not create 12 loose note fragments or duplicate the existing source registry.

## 3. Specific online findings, with citations and applicability

The source review was **documentation/abstract level only**: no bulk market-data downloads, HTTP API probes against exchanges, financial calculations, historical strategy evaluations or full-paper replication were performed. Each entry is a `CANDIDATE_SOURCE`, even when published by an exchange.

| Source ID | Primary source | Verified claim / limitation | Relevance | Rights or research gate |
|---|---|---|---|---|
| S01 | [Binance USDⓈ-M market data reference](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data) | Funding history (`/fapi/v1/fundingRate`), `fundingInfo`, OHLCV and open-interest endpoints documented; historical open-interest statistics limited to about one month from that API. | AMR | Respect rate limits; historical data gaps and availability times matter; source permission requires review. |
| S02 | [Binance Vision Dataset Terms, updated 2026-08-26](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md) | Non-commercial grant `CC BY-NC-SA 4.0` unless otherwise specified; explicitly forbids live proprietary trading execution and commercial bot product usage under standard dataset terms. | AMR — HIGH | **RESTRICTED for commercial/live reuse** unless separately licensed; non-commercial personal research only within terms. Do not assume public/free means unrestricted. |
| S03 | [Binance public-data archive README](https://github.com/binance/binance-public-data) | Daily/monthly public archived klines and trades, checksum files; data can be corrected/replaced. | AMR | Historical `as-of` version/fingerprint, timestamp units, data licensing and revisions need verification. |
| S04 | [Deribit market data best practices](https://docs.deribit.com/articles/market-data-collection-best-practices) | Sequence continuity per instrument; cross-instrument ordering asynchronous; WebSocket preferred for live, REST for snapshots/backfill; snapshots alone do not prove historical fill. | OV1 | Trade/event/receipt clock and gap proof needed. No source capture authorized by this note. |
| S05 | [Deribit options data best practices](https://docs.deribit.com/articles/options-data-collection-best-practices) | Chain lifecycle channels; option amounts in BTC/ETH underlying units; ticker has IV and Greeks; narrow subscriptions encouraged. | OV1 — HIGH | Must prove strike/expiry coverage, units, freshness, source rights; avoid full-chain aggressive polling. |
| S06 | [Tardis Deribit history coverage](https://docs.tardis.dev/historical-data-details/deribit) | Documentation describes Deribit historical options/instruments coverage since 2019; options-chain and depth formats supported. | OV1 | **Rights/cost/access UNKNOWN for this user's use**; do not download until authorized entitlement, retention and economic fields confirmed. |
| S07 | [Polymarket market-data overview](https://institute.polymarket.com/data) | Separate Gamma market metadata, CLOB prices/history, Data API trades. | QLIE/PMQ reference | Price-history samples and trade histories alone may not reconstruct executable historical depth. |
| S08 | [Polymarket fees](https://docs.polymarket.com/trading/fees) | Fees are price-dependent and category-dependent (`fee = shares × feeRate × p(1-p)` in docs); market-specific fees matter. | QLIE/PMQ reference | Don't hard-code a global constant taker fee; fee snapshots/as-of needed. |
| S09 | [The Probability of Backtest Overfitting](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253) | Presents statistical framework for strategy selection/overfitting risk. | AMR+OV1 | Supports trial ledger and selection-bias controls, not a trading edge. |
| S10 | [The Deflated Sharpe Ratio](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551) | Treats multiple trials, non-normality and selection bias in Sharpe interpretation. | AMR+OV1 | Supplement, not replace locked OOS/prospective validation. |
| S11 | [Fundamentals of Perpetual Futures](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4301150) | Financial/economic theory of perpetual-futures funding and limits to arbitrage. | AMR | A hypothesis source, not net expected-value proof. |
| S12 | [Theory of European Option Underwriting Portfolios](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7376939) | Modeling options-underwriting liabilities and capital allocation. | OV1 | Not a mandate to short naked options. No net executable-profit evidence imported. |
| S13 | [A Unified Residual-Exposure Approximation of Dynamic Hedging P&L](https://papers.ssrn.com/sol3/Delivery.cfm/6668882.pdf?abstractid=6668882&mirid=1) | Analytical decomposition of residual hedging exposures/costs; abstract accessible in search. | OV1 | Evaluate as validation/attribution approach; underlying PDF not fully independently audited. |
| S14 | [Who Profits from Prediction Markets? Execution, not Information](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6191618) | Empirical study separates forecast quality from entry price/execution. | QLIE/PMQ reference | Dataset results not assumed transferable to another market/venue. |

**Reference evidence date:** 2026-10-31; official web documentation may change. Each source requires recheck when used in a project experiment.

## 4. Gaps and risk-based priorities

| ID | Gap | Actual evidence vs unknown | Severity | Smallest feasible closure |
|---|---|---|---|---|
| G01 | AMR source licensing and reuse | **Confirmed** Binance Vision restrictions; it is **unknown** which provider/path will be used for any future AMR production research. | CRITICAL | Rights matrix: source, license, personal research, paper, production, redistribution, written permission. |
| G02 | OV1 historical chain and cost completeness | Main reports `INSUFFICIENT_Q_CROSS_SECTION`, `INSUFFICIENT_P_HISTORY`, and `EXECUTION_ECONOMICS_INCOMPLETE` for preserved pilots. | CRITICAL | Eligibility/availability matrix; no longer run or data purchase without separate rights. |
| G03 | Local versus GitHub state drift | AMR latest observed main is recent; OV1 main does not establish local/branch milestone. QLIE main last commit June. | HIGH | Exact SHA, current task branch, owner authorized checkpoint for each packet; do not claim runtime verification. |
| G04 | Point-in-time and replay ability | Exchange docs show asynchronous streams and historic restrictions. Exact `available_at` and completeness for our datasets unknown. | HIGH | Explicit source/event/receipt/decision times, continuity, clocks, missing/corrected data policy. |
| G05 | Executable costs/fills | No evidence a quote-based strategy has live executable net edge; OV1 main says incomplete. | HIGH | Identify fee, spread, slippage, book depth, size, maker probability, funding, hedge and position liquidation terms. |
| G06 | Research duplicate governance | QLIE already has Source Registry, research skills, manual intake and evidence ladders. | MEDIUM | One note + links, no new plugin/database/workflow until real bottleneck. |
| G07 | Multiple testing and false discovery | Existing trial governance in OV1 and research scaffolding in AMR; no shared proof of strategy edge. | HIGH | Pre-register a testable hypothesis and baseline before code/data trials. |
| G08 | External intake semantics vs operator deep research | QLIE Hermes policy forbids autonomous source expansion. | HIGH | Keep externally researched URLs as an explicit operator-requested DRAFT queue; no auto-trust or background harvesting. |

## 5. Research questions and scoped experiment candidates

### AMR-C1 — Funding/regime input feasibility (NO STRATEGY CHANGE)

**Question:** Can we prove funding-rate history and a simple volatility-regime baseline are point-in-time, legally usable, and economically coherent enough to support a future frozen AMR experiment?

- **Baseline:** existing frozen simple/structural feature and cost models in AMR; no frozen P5 changes.
- **Inputs to qualify (not acquire now):** contract identity, mark/index and funding history, fee schedule applicability, symbol lifecycle, candle close and first-servable time, corrections, right-to-use.
- **First falsifier:** rights denied/ambiguous, missing as-of timestamps, incorrect settlement semantics, or insufficient coverage -> `BLOCKED_DATA`.
- **Not authorized:** change future strategy parameters, reevaluate locked holdout, public-source capture without owner task scope, order endpoints.

### OV1-C1 — BTC options history and executable-risk feasibility (NO STRATEGY CHANGE)

**Question:** Does an authorized historical Deribit source provide consistent BTC option chain (across strikes and expiries), bid/ask depth, trade timestamps, index/forward, fees, hedge inputs and settlement sufficient for a Q/P and cost feasibility proof?

- **Baseline:** OV1's existing Black-76/Q/P and cost/fill read-only research contracts.
- **First falsifier:** fewer independent strikes/expiries than required, incompatible size/price currencies, missing depth/fee provenance, inconsistent clock, or no rights -> `INSUFFICIENT_DATA` / `BLOCKED_RIGHTS`.
- **Not authorized:** run owner four-hour no-order runtime, start strategy tournament, unlock holdout or tune thresholds, place any order, buy external data.

### Cross-reference QLIE/PMQ (not an active third strategy mission)

Archive only a claim: prediction-market execution quality and fees may materially change theoretical EV. Do not change the original Polymarket submodule/runtime, create a signal feedback loop, or replicate PMQ's existing documentation without checking its latest task-state separately.

## 6. Proposed long-lived research cadence (manual and bounded)

| Event | Action | Output and limit |
|---|---|---|
| One operator-approved research session | Pick ONE falsifiable question and 2–5 relevant original/academic sources; check date/rights/claims. | One versioned markdown note, new sources `CANDIDATE_SOURCE`; zero raw datasets. |
| Before any new candidate experiment | Check `rights`, `source_as_of`, source clock/provenance, available cost/fee fields, frozen baseline and test contamination. | `PASS_FEASIBILITY` / `INCONCLUSIVE` / `BLOCKED`; never auto-start trials. |
| After a project independently runs a licensed, authorized experiment | Read only approved receipts and compare to preregistration; preserve negative outcomes. | Operator-review recommendation and links, not auto FACT or strategy activation. |
| On version changes affecting a cited source | Verify URL/doc version and affected claims; don't silently rewrite historical claims. | New review note or dated append with changed/unchanged status. |
| When evidence is negative | Record stop/pivot recommendation with falsifier. | `NON_EDGE` candidate / blocked outcome, not speculative pipeline expansion. |

**Stop/Pivot rules:** If data cannot be obtained with documented rights and necessary timestamps; if fees/liquidity cannot be estimated conservatively; if a simple baseline is not beaten on properly isolated data; or if the research has no upcoming project gate, stop and park the topic.

## 7. CR-001 next READY action and Definition of Done

**Mission:** `CR-001-SOURCE-RIGHTS-AND-PIT-FEASIBILITY`.

**Exact scope:** Read-only review of documented source rights and historical-field coverage for (A) Binance Futures BTCUSDT/ETHUSDT funding/candles/mark/index and (B) Deribit BTC options chain/book/trades/mark/greeks/index/settlement. Cross-check previously catalogued links and current task-state. No provider requests beyond browsing official documentation; no local runtime, raw data download, code edit, Git commit or push without separate authority.

**Deliverables:**

1. One reviewed source feasibility matrix with `field`, `instrument`, `resolution`, `event_time`, `available_at`, `history_limit`, `license_use`, `cost`, `blocking_unknown`, and exact official link.
2. One AMR experiment candidate and one OV1 experiment candidate, each with null hypothesis, simple baseline, falsifier, locked OOS prohibition and explicit source gate.
3. One short operator handoff with status `READY|BLOCKED|INCONCLUSIVE`, evidence references and the next **single** authorized action.

**Evidence-based done:** Each high-impact cell links to the specific source statement or explicitly reads `UNKNOWN`; no paper abstract is treated as executable alpha; no dataset, code, frozen contracts, research status, operator facts, Git branch or runtime modified. Independent current-state verification from each target project's canonical repo is required before starting any downstream project task.

## 8. Handoff / preservation

- **Research status:** `DRAFT_OPERATOR_REVIEW` (this file is research synthesis, NOT a validated engineering checkpoint).
- **Sources checked:** cited official documentation and academic abstracts; full methods/data replication not performed.
- **Read actions:** authenticated GitHub metadata/docs; official and academic web search only.
- **Code edits:** NONE. **Trading/replay:** NONE. **Exchange API data download:** NONE.
- **Vault/FACT promotion:** NONE. **Owner Git commit/push:** pending explicit authorization.
- **Next retrieval:** QLIE candidate-source intake path, AMR active exact task state, OV1 active exact task/rights checkpoint; do not broaden vault scans.
- **Critical unresolved items:** data licensing, Deribit external entitlements, market-data completeness, source timing, current local/checkpoint reconciliation.
