# Source Registry

## Purpose

Track operator-curated external sources before any research signal is trusted.
This registry defines the governance model for source classification, curated
source categories, and status transitions.

## Updated: 2026-05-20 (Phase 38 — Curated Source Registry + Manual Intake UX)

---

## Governance Rules

- Default status for all new sources: **CANDIDATE_SOURCE**
- Operator review is required before any status promotion
- No source becomes TRUSTED automatically
- TRUSTED_CANDIDATE still means operator review is required per signal
- External signals cannot promote FACT status
- Hermes does not auto-create trusted sources
- BLOCKED_SOURCE is advisory — operator discipline required to enforce

---

## Source Status Model (Phase 38)

| Status | Meaning |
|---|---|
| `CANDIDATE_SOURCE` | Default. Manually supplied, not yet reviewed. Operator review required. |
| `WATCHLIST` | Operator has noted as potentially useful. Still untrusted. May be queued for repeated review. |
| `TRUSTED_CANDIDATE` | Operator-reviewed, considers reliable for weak-signal research. NOT auto-trusted — per-signal approval still required. |
| `HIGH_NOISE` | Consistently produces high-hype or low-signal content. Signals still ingestible but flagged for caution. |
| `BLOCKED_SOURCE` | Operator has blocked. Signals should not be ingested. Advisory only — operator enforces. |

### Status Transition Rules

```
CANDIDATE_SOURCE  →  WATCHLIST          (operator review, useful for repeated intake)
CANDIDATE_SOURCE  →  HIGH_NOISE         (operator review, consistently noisy)
CANDIDATE_SOURCE  →  BLOCKED_SOURCE     (operator decision, not useful or harmful)
WATCHLIST         →  TRUSTED_CANDIDATE  (operator review, reliable weak-signal source)
WATCHLIST         →  HIGH_NOISE         (operator review, noise detected)
TRUSTED_CANDIDATE →  WATCHLIST          (operator downgrade, confidence reduced)
ANY               →  BLOCKED_SOURCE     (operator decision at any time)
```

No transition is automatic. All transitions require explicit operator action.

---

## Curated Source Categories

### YOUTUBE
Channels producing quantitative or market-structure content.

**Curated examples (CANDIDATE_SOURCE — not endorsed):**
- Channels covering prediction market mechanics
- Channels covering crypto market microstructure
- Academic lectures on probability calibration

**Hype caution**: HIGH — many YouTube channels contain promotional or misleading claims.
Apply hype filter. Default to CANDIDATE_SOURCE. Do not queue without operator read.

---

### X_THREADS
X (Twitter) threads from researchers, traders, or domain experts.

**Curated examples (CANDIDATE_SOURCE — not endorsed):**
- Market microstructure researchers discussing CLOB dynamics
- Prediction market participants discussing edge and calibration
- Quant researchers sharing regime detection signals

**Hype caution**: HIGH — social media contains significant noise and speculation.
Queue URL as draft only. Operator must supply text content manually if relevant.

---

### GITHUB
GitHub repositories with quantitative research, tools, or notebooks.

**Curated examples (CANDIDATE_SOURCE — not endorsed):**
- Polymarket research tools and CLOB analysis utilities
- Market microstructure backtesting frameworks
- Markov chain / regime detection research code
- Prediction market probability calibration libraries

**Hype caution**: LOW — code is inspectable. Claims still require validation against
the project's replay evidence before any research use.

---

### BLOGS
Research blogs, Substack posts, or written analyses.

**Curated examples (CANDIDATE_SOURCE — not endorsed):**
- Academic blogs on prediction market calibration and efficiency
- Quant practitioner write-ups on orderbook dynamics and liquidity
- Crypto market-structure focused analytical blog posts

**Hype caution**: MEDIUM — quality varies significantly. Promotional blogs exist
alongside genuine research. Check author credentials and evidence claims.

---

### PAPERS
Academic papers, preprints, or formal research documents.

**Curated examples (CANDIDATE_SOURCE — not endorsed):**
- arXiv papers on prediction market efficiency and calibration
- Market microstructure academic research (spread models, liquidity theory)
- Markov chain models for financial time series and regime detection
- CLOB exchange design and order matching research

**Hype caution**: LOW — peer review increases credibility but does NOT replace
validation against project evidence. Use as weak-signal input only.

---

### POLYMARKET
Polymarket-specific sources: documentation, community analysis, or market mechanics.

**Curated examples (CANDIDATE_SOURCE — not endorsed):**
- Polymarket API and CLOB documentation
- Polymarket community analysis of market resolution mechanics
- Liquidity provider behavior and CLOB orderbook discussions
- Allowance and settlement flow documentation

**Hype caution**: MEDIUM — community sources may contain speculative claims.
Official documentation is more reliable. Validate all claims against local evidence.

---

### CRYPTO_MARKET_STRUCTURE
Sources focused on crypto market microstructure and exchange mechanics.

**Curated examples (CANDIDATE_SOURCE — not endorsed):**
- CLOB exchange design documentation and research
- Crypto orderbook dynamics research and analysis
- Funding rate and basis dynamics research
- DEX vs CEX liquidity and orderbook comparison research

**Hype caution**: MEDIUM — mix of rigorous research and promotional content.
Focus on mechanism descriptions, not performance claims.

---

## What Sources Are NOT Registered

- No source is registered as TRUSTED or REVIEWED in this file.
- This registry defines the governance model. Specific source entries are
  created by the operator as intake notes in `INGESTION_QUEUE/manual_intake/`.
- Hermes does not maintain a live source database automatically.

---

## Timestamp

Updated: 2026-05-20 (Phase 38 — Curated Source Registry + Manual Intake UX)
Original: Phase 36 — Governed External Research Ingestion Foundation
