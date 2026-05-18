# PROJECT DISCOVERY REPORT
**Phase 0 — Read-Only Discovery**
**Generated:** 2026-05-18
**Source Project:** `C:\Users\POOHXYZ\Desktop\quant\Polymarket-Adaptive-Quant-Engine-v.1`
**Report Author:** Claude Code (Phase 0 scan, no source modifications made)

---

## 1. Folder Map

```
Polymarket-Adaptive-Quant-Engine-v.1/
│
├── main.py                              # CLI entry point / mode router
├── README.md                            # Primary docs (Thai/English)
├── CLAUDE.md                            # Claude Code guidance
├── CODEX_START_HERE.md                  # Minimal context for new codex work
├── CURRENT_PROJECT_STATUS.md            # Operational truth (latest)
├── PROJECT_RULES.md                     # Safety and scope rules
├── PROJECT_STRUCTURE.md                 # Pointer to canonical structure
├── KNOWN_ISSUES.md                      # Active blockers
├── AGENTS.md                            # AI agent operating rules
├── MASTER_AGENT_ROUTER.md               # Role selection guide
├── FILE_INDEX.md                        # Quick file map
├── DOCUMENTATION_MAP.md                 # Doc structure index
├── QUANT_FUTURE_DECISION_ENGINE.md      # Three-option future analysis
├── QUANT_REGIME_PROBABILITY_ENGINE.md   # Regime/probability design
├── INVENTORY_REPLAY_RESEARCH_PLAN.md    # Phase 2 research plan
├── BOUNDED_MULTI_PRICE_INVENTORY_ENGINE.md # Phase 3 design
├── QUANT_LIFECYCLE_INVENTORY_ENGINE.md  # Lifecycle coordination design
├── MARKET_MICROSTRUCTURE_RESEARCH_PLAN.md
├── VULTR_PAPER_RUN.md                   # VPS paper run guide
├── CHATGPT_PROJECT_START_PROMPT.md      # ChatGPT onboarding prompt
├── DOC_TRUTH_RECONCILIATION_2026-05-14.md
│
├── config/
│   ├── __init__.py
│   └── settings.py                      # Pydantic BaseSettings (.env loader)
│
├── polymarket/                          # CORE TRADING LOGIC
│   ├── __init__.py
│   ├── trader.py
│   ├── client.py
│   ├── gamma_fetcher.py
│   ├── market_feed.py
│   ├── oracle_price_feed.py
│   ├── signal.py
│   ├── probability_model.py
│   ├── expected_value.py
│   ├── quant_indicators.py
│   ├── regime_diagnostics.py
│   ├── order_intent.py
│   ├── order_manager.py
│   ├── position_manager.py
│   ├── position_sizing.py
│   ├── arbitrage.py
│   ├── arbitrage_executor.py
│   ├── virtual_ptb.py
│   ├── bankroll_tiers.py
│   ├── risk_modes.py
│   ├── delta_engine.py
│   ├── lucky_shot.py
│   ├── trend_runner.py
│   ├── trade_frequency.py
│   ├── realtime_logger.py
│   ├── five_min_monitor.py
│   ├── opportunity_scanner.py
│   ├── price_to_beat_fetcher.py
│   └── backtester_5m.py
│
├── hft/                                 # HIGH-FREQUENCY TRADING MODULE
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── market_manager.py
│   ├── signal_engine.py
│   ├── risk_manager.py
│   ├── execution_engine.py
│   ├── execution_router.py
│   ├── strategy_engine.py
│   └── utils.py
│
├── crypto_scalper/                      # FREQTRADE INTEGRATION
│   ├── __init__.py
│   ├── backtest.py
│   ├── live_runner.py
│   ├── realtime_feed.py
│   ├── market_data.py
│   ├── config.py
│   └── freqtrade_strategies/
│       └── my_5m_scalper.py
│
├── dashboard/
│   ├── __init__.py
│   ├── app.py
│   ├── data_loader.py
│   ├── offline_quant_report_dashboard.py
│   ├── polymarket_5m_dashboard.py
│   └── live_dashboard.py
│
├── utils/
│   ├── logger.py
│   ├── quant_event_logger.py
│   ├── telegram_alerts.py
│   ├── telegram_reporter.py
│   ├── risk_manager.py
│   ├── position_tracker.py
│   ├── display.py
│   ├── config_validator.py
│   ├── rate_limiter.py
│   ├── scan_log_loader.py
│   ├── no_entry_diagnostics.py
│   ├── no_entry_root_cause_classifier.py
│   ├── executable_state_persistence_classifier.py
│   ├── admission_probe_classifier.py
│   └── decision_cycle_timing_classifier.py
│
├── tools/                               # OFFLINE ANALYSIS (evidence-only, no runtime feedback)
│   ├── quant_data_quality.py
│   ├── replay_analyzer.py
│   ├── no_entry_analyzer.py
│   ├── session_runtime_evaluator.py
│   ├── paper_evaluation_report.py
│   ├── offline_telegram_summary.py
│   └── research_state_writer.py
│
├── research/
│   ├── markov_analysis.py
│   └── markov_backtest.py
│
├── scripts/
│   ├── ai_analyst.py
│   ├── hft_paper_summary.py
│   └── vultr_deploy_paper.py
│
├── tests/                               # 80+ regression tests
│   ├── test_paper_mode.py
│   ├── test_execution_risk_controls.py
│   ├── test_risk_modes.py
│   ├── test_bankroll_tiers.py
│   ├── test_delta_engine.py
│   ├── test_arbitrage_executor.py
│   ├── test_expected_value.py
│   ├── test_config_validation.py
│   ├── test_position_reconciliation.py
│   ├── test_exit_agent.py
│   ├── test_latency_diagnostics.py
│   ├── test_liquidity_depth_observability.py
│   ├── test_quant_data_quality.py
│   ├── test_ev_field_coverage.py
│   ├── test_ev_field_coverage_audit.py
│   ├── test_entry_budget_consumption_probe.py
│   ├── test_hybrid_v1_observability.py
│   └── ... (additional lifecycle/continuity/replay/event-driven/timing tests)
│
├── docs/
│   ├── PROJECT_STRUCTURE.md
│   ├── KNOWN_ISSUES.md
│   ├── PAPER_TRADING_RUNBOOK.md
│   ├── OBSERVABILITY_PLAN.md
│   ├── BANKROLL_TIER_SYSTEM.md
│   ├── EVENT_DRIVEN_EXECUTABLE_LIQUIDITY_ADMISSION_PLAN.md
│   ├── DOC_SYNC_PROCEDURE.md
│   ├── docs_reorg_dependency_audit.md
│   ├── PROJECT_CLEANUP_REPORT.md
│   ├── AGENT_WORKFLOW.md
│   ├── quant_agent_setup_md/
│   │   ├── 00_MASTER_CONTEXT.md
│   │   ├── 01_QUANT_OPERATING_SYSTEM.md
│   │   ├── 02_AGENT_INDEX.md
│   │   ├── README.md
│   │   ├── roles/                       # 23 role guides (01–23)
│   │   ├── playbooks/                   # CODEX, DAILY, INCIDENT_RESPONSE, README
│   │   └── templates/                   # AGENT_PROMPT_PACK, BUGS_AND_FIXES, CURRENT_STATUS, TRADE_REVIEW
│   └── research/
│       └── sessions/
│           ├── 2026-05-17/              # Late window cutoff / orderbook degradation
│           └── 2026-05-18/              # Runtime reports and observations
│
├── runtime/                             # GENERATED DATA — do not edit
│   ├── quant_data/
│   │   ├── trade_journal/               # YYYY-MM-DD.jsonl
│   │   ├── decision_log/
│   │   ├── execution_log/
│   │   ├── risk_log/
│   │   ├── market_snapshots/
│   │   └── system_health/
│   ├── realtime_logs/
│   │   └── YYYY-MM-DD/                  # scan_log.csv, scan_log_<ts>_<pid>.csv
│   ├── reports/                         # Offline analysis JSON reports
│   ├── quant_reports/
│   ├── quant_reports_dashboards/
│   └── research_state/
│       └── latest_research_state.md     # Safe compact summary
│
├── logs/                                # App logs — do not edit
│   ├── polytrade_bot_*.log
│   └── logs.zip
│
├── backtest_results/
│   └── polymarket_5m/
│       ├── backtest_summary.json
│       ├── equity_curve.csv
│       └── trades.csv
│
├── archive/
│   └── legacy/docs/
│       ├── 2026-05-09-md-cleanup/
│       └── AI_*.md (legacy agent docs)
│
├── .codex/
│   ├── prompts/
│   ├── security/
│   ├── skills/
│   └── README.md
│
├── .env                                 # SENSITIVE — not read
├── .env.example                         # Template (safe)
├── requirements.txt
└── .pytest_cache/
```

---

## 2. Key Python Modules And Scripts

### Entry Points

| File | Mode | Description |
|------|------|-------------|
| `main.py` | All | CLI router: `--mode paper/live/verify/polymarket-backtest` |
| `hft/main.py` | HFT async | `python -m hft.main --balance 100 --paper` |
| `crypto_scalper/backtest.py` | Backtest | Freqtrade backtest runner |
| `crypto_scalper/live_runner.py` | Live | Freqtrade live runner |

### Core Trading (polymarket/)

| Module | Category | What It Does |
|--------|----------|--------------|
| `trader.py` | Runtime | Main coordinator; lifecycle management; trade cycle loop; paper/live routing |
| `client.py` | Data/Execution | CLOB orderbook client wrapper (`py-clob-client`); balance tracking; order receipts |
| `gamma_fetcher.py` | Data | Market discovery via Gamma API; `GammaFetcher`, `ActiveFiveMinMarket` |
| `market_feed.py` | Data | Binance WebSocket + REST 5-min candle feed; thread-safe singleton |
| `oracle_price_feed.py` | Data | Chainlink oracle + Price-To-Beat feed; WebSocket epoch tracking |
| `signal.py` | Strategy | Counter-momentum signal (RSI, EMA, ATR, volume); `compute_realtime_signal()` |
| `probability_model.py` | Strategy | Fair value probability estimation; `ProbabilityModelInput/Result` |
| `expected_value.py` | Strategy | EV calculation (`p_win - ask_price`); tier-based min EV thresholds |
| `quant_indicators.py` | Strategy | MA, ATR, MACD, Bollinger Bands, RSI, volume indicators |
| `regime_diagnostics.py` | Strategy | Market regime classification (VOLATILE, TRENDING, etc.) |
| `order_intent.py` | Execution | ENTRY/EXIT validation guard; `OrderIntent`, `validate_order_intent()` |
| `order_manager.py` | Execution | RiskPlan builder; position sizing; `OrderRequest` |
| `position_manager.py` | Execution | Position state management; lifecycle phase tracking |
| `position_sizing.py` | Risk | Dynamic sizing; Kelly-fraction capping; tier multipliers |
| `arbitrage.py` | Strategy | Arbitrage detection; edge/buffer calculations |
| `arbitrage_executor.py` | Execution | Arbitrage execution; live/paper routing |
| `virtual_ptb.py` | Paper | Virtual PTB tracker; simulated oracle resolution for paper mode |
| `bankroll_tiers.py` | Risk | Tiered bankroll logic; `BankrollRankLock`; hysteresis |
| `risk_modes.py` | Risk | Risk mode ladder: `RiskMode` (NORMAL/DEFENSIVE/LOCKDOWN) |
| `delta_engine.py` | Research | Delta/micro-delta estimation; oracle price vs strike |
| `lucky_shot.py` | Strategy | Low-probability high-payout opportunity scorer |
| `trend_runner.py` | Strategy | EMA-based trend entry evaluation |
| `trade_frequency.py` | Risk | Tier-based entry frequency limits |
| `realtime_logger.py` | Observability | CSV scan log writer (fail-soft); per-run timestamped output |
| `five_min_monitor.py` | Observability | 5-min market monitoring loop |
| `opportunity_scanner.py` | Runtime | Opportunity scanning logic |
| `price_to_beat_fetcher.py` | Data | PTB utility fetcher |
| `backtester_5m.py` | Research | Offline historical backtester; no look-ahead; slippage simulation |

### HFT Module (hft/)

| Module | What It Does |
|--------|--------------|
| `main.py` | Async orchestrator; 10-second loop cadence |
| `config.py` | HFT configuration block |
| `market_manager.py` | HFT market state; open position tracking |
| `signal_engine.py` | HFT signal generation (p_model, EV, edge) |
| `risk_manager.py` | HFT risk constraints |
| `execution_engine.py` | FOK→GTC order placement with retries |
| `execution_router.py` | Order routing logic |
| `strategy_engine.py` | HFT strategy logic |
| `utils.py` | Fee calculation utilities |

### Utilities (utils/)

| Module | What It Does |
|--------|--------------|
| `quant_event_logger.py` | Structured JSONL event logging; 6 channels (trade_journal, decision_log, execution_log, risk_log, market_snapshots, system_health) |
| `display.py` | Terminal UI V2; responsive; FPS-aware; safe truncation |
| `risk_manager.py` | Hard risk policies; floor balance; max risk % |
| `position_tracker.py` | Position reconciliation; inventory classification |
| `telegram_alerts.py` | Alert cooldown/deduplication layer |
| `telegram_reporter.py` | Telegram report builder |
| `logger.py` | Fail-soft logging; Windows file-lock resilience |
| `config_validator.py` | Startup config validation; paper balance source check |
| `rate_limiter.py` | API rate limiting |
| `scan_log_loader.py` | CSV scan log loader (multi-file) |
| `no_entry_diagnostics.py` | No-entry analysis helpers |
| `no_entry_root_cause_classifier.py` | Root cause classification for blocked entries |
| `executable_state_persistence_classifier.py` | State persistence classification |
| `admission_probe_classifier.py` | Admission eligibility classification |
| `decision_cycle_timing_classifier.py` | Decision cycle timing analysis |

### Offline Tools (tools/) — Evidence Only, No Runtime Feedback

| Module | What It Does |
|--------|--------------|
| `quant_data_quality.py` | JSONL integrity checker; continuity validation |
| `replay_analyzer.py` | Offline replay summary from JSONL events |
| `no_entry_analyzer.py` | No-entry root cause analysis |
| `session_runtime_evaluator.py` | Session health/bottleneck summary |
| `paper_evaluation_report.py` | PASS/CAUTION/FAIL paper evidence evaluator |
| `offline_telegram_summary.py` | Offline Telegram formatter (no runtime feedback loop) |
| `research_state_writer.py` | Compact research state summary writer |

### Research (research/)

| Module | What It Does |
|--------|--------------|
| `markov_analysis.py` | Markov chain analysis of trade sequences |
| `markov_backtest.py` | Markov-based backtesting |

### Config

| Module | What It Does |
|--------|--------------|
| `config/settings.py` | Pydantic `BaseSettings`; loads from `.env`; tunable thresholds (RSI, vol, ATR, EMA, etc.) |

---

## 3. Docs Found

### Root-Level Operational Docs

| File | Purpose |
|------|---------|
| `README.md` | Thai/English overview; architecture; modes; philosophy |
| `CURRENT_PROJECT_STATUS.md` | Operational truth — most current status |
| `PROJECT_RULES.md` | Safety rules and scope constraints |
| `CODEX_START_HERE.md` | Minimal context for new codex/AI work |
| `CLAUDE.md` | Claude Code guidance and boundaries |
| `AGENTS.md` | AI agent operating rules |
| `MASTER_AGENT_ROUTER.md` | Role selection guide for multi-agent work |
| `FILE_INDEX.md` | Quick file map |
| `DOCUMENTATION_MAP.md` | Doc structure index |
| `KNOWN_ISSUES.md` | Active blockers |

### Design / Roadmap Docs

| File | Purpose |
|------|---------|
| `QUANT_FUTURE_DECISION_ENGINE.md` | Three-option future analysis framework |
| `QUANT_REGIME_PROBABILITY_ENGINE.md` | Regime/probability design |
| `INVENTORY_REPLAY_RESEARCH_PLAN.md` | Phase 2: paper-only inventory replay |
| `BOUNDED_MULTI_PRICE_INVENTORY_ENGINE.md` | Phase 3: bounded multi-price inventory |
| `QUANT_LIFECYCLE_INVENTORY_ENGINE.md` | Lifecycle coordination design |
| `MARKET_MICROSTRUCTURE_RESEARCH_PLAN.md` | Market microstructure research plan |
| `VULTR_PAPER_RUN.md` | VPS paper run guide |

### Operational Docs (docs/)

| File | Purpose |
|------|---------|
| `docs/PAPER_TRADING_RUNBOOK.md` | Paper mode operation workflow |
| `docs/OBSERVABILITY_PLAN.md` | Observability roadmap |
| `docs/BANKROLL_TIER_SYSTEM.md` | Risk tier system documentation |
| `docs/EVENT_DRIVEN_EXECUTABLE_LIQUIDITY_ADMISSION_PLAN.md` | Admission plan |
| `docs/DOC_SYNC_PROCEDURE.md` | Doc maintenance procedure |
| `docs/PROJECT_CLEANUP_REPORT.md` | Cleanup audit |
| `docs/AGENT_WORKFLOW.md` | AI agent workflow |

### AI Agent Guides (docs/quant_agent_setup_md/)

- `00_MASTER_CONTEXT.md`, `01_QUANT_OPERATING_SYSTEM.md`, `02_AGENT_INDEX.md`
- **23 role guides**: PROJECT_MANAGER, CODE_ARCHITECT, RISK_MANAGER, EXIT_EXECUTION, MARKET_DATA, POSITION_RECONCILIATION, TEST_CI, RESEARCH_QUANT, SIGNAL_STRATEGY, BACKTEST_REPLAY, OBSERVABILITY_INCIDENT, REVIEW_LEARNING, TELEGRAM_ALERT, NO_ENTRY_DIAGNOSTICS, CONFIG_SAFETY, PAPER_EVALUATION, CLEAN_SHUTDOWN, MARKET_REGIME, FAIR_VALUE_ENGINE, INVENTORY_ENGINE, EXECUTION_MICROSTRUCTURE, INVENTORY_ANALYTICS, QUANT_LIFECYCLE_INVENTORY
- **Playbooks**: `CODEX_WORKFLOW.md`, `DAILY_WORKFLOW.md`, `INCIDENT_RESPONSE.md`
- **Templates**: `AGENT_PROMPT_PACK.md`, `BUGS_AND_FIXES_TEMPLATE.md`, `CURRENT_STATUS_TEMPLATE.md`, `TRADE_REVIEW_TEMPLATE.md`

### Research Session Logs

| Path | Content |
|------|---------|
| `docs/research/sessions/2026-05-17/` | Late window cutoff; orderbook degradation diagnostics |
| `docs/research/sessions/2026-05-18/` | Runtime reports and observations |

---

## 4. Runtime Boundaries

**Paper mode is the safe default.** The system explicitly separates paper and live paths.

### Paper Mode (Safe Default)
- Real market data and orderbooks consumed
- Simulated order execution only (no wallet touches)
- Virtual balance tracking via `VirtualPriceToBeatTracker`
- No actual order placement, cancellation, or fill
- No allowance or wallet interaction

### Live Mode (Not Ready)
- Requires explicit `--mode live` flag
- Blocked: live wallet sync incomplete, live order fill/cancel/reconcile cycle unproven
- `polymarket/client.py` wraps `py-clob-client` for real CLOB interaction
- `web3` / `eth-account` present for Polygon wallet operations

### HFT Module
- `hft/main.py` is a separate async orchestrator (10-second loop)
- Has its own `risk_manager.py` and `execution_engine.py`
- `--paper` flag controls paper/live routing within HFT

### Crypto Scalper
- Freqtrade integration; separate live/backtest runners
- `crypto_scalper/live_runner.py` — live path (NEEDS_EVIDENCE: live readiness)

### Config Boundary
- All secrets loaded from `.env` via `config/settings.py` (Pydantic BaseSettings)
- `.env` never read in this Phase 0 scan

---

## 5. Replay And Research Components

### Replay (Offline Evidence Only)

| Component | Role |
|-----------|------|
| `tools/replay_analyzer.py` | Reads JSONL event logs; produces offline replay summary; no runtime feedback |
| `tools/no_entry_analyzer.py` | Root cause analysis for no-entry sessions |
| `tools/session_runtime_evaluator.py` | Session health and bottleneck summary |
| `tools/paper_evaluation_report.py` | PASS/CAUTION/FAIL evaluator from paper data |
| `tools/quant_data_quality.py` | JSONL integrity and continuity checker |
| `tools/research_state_writer.py` | Compact research state writer (`runtime/research_state/latest_research_state.md`) |

**Architecture rule**: Offline tools never wire back into runtime. Reports are evidence, not feedback. No automatic behavior changes from offline outputs.

### Research

| Component | Role |
|-----------|------|
| `research/markov_analysis.py` | Markov chain analysis of outcome sequences |
| `research/markov_backtest.py` | Markov-based backtesting framework |
| `polymarket/backtester_5m.py` | Historical 5-min backtester; no look-ahead; slippage simulation; 60-day reference |

### Phase Roadmap (Paper-First Only)

| Phase | Status | Description |
|-------|--------|-------------|
| Phase 1 | **Active** | Observability-first; real data + simulated execution |
| Phase 2 | Planned | Paper-only inventory replay research |
| Phase 3 | Planned | Bounded multi-price inventory (hard caps, stops, forced exit) |
| Phase 4 | Future | Continuous probabilistic inventory (only after paper evidence) |

---

## 6. Lifecycle Components

### Trade Lifecycle

| Component | Role |
|-----------|------|
| `polymarket/trader.py` | Main coordinator; full lifecycle management; cycle loop |
| `polymarket/order_intent.py` | Entry/exit validation guard; blocks invalid transitions |
| `polymarket/order_manager.py` | RiskPlan builder; order construction |
| `polymarket/position_manager.py` | Position state machine; lifecycle phase tracking |
| `utils/position_tracker.py` | Position reconciliation; inventory classification |

### Risk Lifecycle

| Component | Role |
|-----------|------|
| `polymarket/risk_modes.py` | `RiskMode` ladder: NORMAL → DEFENSIVE → LOCKDOWN; drawdown-triggered |
| `polymarket/bankroll_tiers.py` | `BankrollRankLock`; tiered multipliers; hysteresis |
| `utils/risk_manager.py` | Hard policies: floor balance, max risk % |
| `polymarket/position_sizing.py` | Dynamic sizing; Kelly-fraction capping |
| `polymarket/trade_frequency.py` | Tier-based entry frequency limits |

### Shutdown / Continuity

- `docs/quant_agent_setup_md/roles/17_CLEAN_SHUTDOWN_AGENT.md` — Documented clean shutdown role
- Cross-run identity continuity tracked via `utils/quant_event_logger.py` and tested in `tests/test_continuity_*.py`
- `utils/config_validator.py` — Startup validation before lifecycle begins

---

## 7. Observability And Logging Components

### Structured Event Logging (JSONL)

| Channel | File Pattern | Content |
|---------|-------------|---------|
| `trade_journal` | `runtime/quant_data/trade_journal/YYYY-MM-DD.jsonl` | Full trade entries and exits |
| `decision_log` | `runtime/quant_data/decision_log/YYYY-MM-DD.jsonl` | Entry/exit decisions |
| `execution_log` | `runtime/quant_data/execution_log/YYYY-MM-DD.jsonl` | Execution attempts |
| `risk_log` | `runtime/quant_data/risk_log/YYYY-MM-DD.jsonl` | Risk blocks and mode changes |
| `market_snapshots` | `runtime/quant_data/market_snapshots/YYYY-MM-DD.jsonl` | Market state snapshots |
| `system_health` | `runtime/quant_data/system_health/YYYY-MM-DD.jsonl` | System health metrics |

**Module**: `utils/quant_event_logger.py`

### CSV Scan Logs

| Pattern | Content |
|---------|---------|
| `runtime/realtime_logs/YYYY-MM-DD/scan_log.csv` | Classic per-day log |
| `runtime/realtime_logs/YYYY-MM-DD/scan_log_<ts>_<pid>.csv` | Per-run timestamped log |
| `runtime/realtime_logs/YYYY-MM-DD/daily_summary_<ts>_<pid>.json` | Per-run daily summary |

**Module**: `polymarket/realtime_logger.py` (fail-soft, Windows file-lock resilient)

### Application Logs

- `logs/polytrade_bot_<ts>_<pid>.log` — Main rotating app log
- **Module**: `utils/logger.py` (fail-soft on Windows file lock errors)

### Terminal UI

- `utils/display.py` — Terminal UI V2; responsive to terminal width/height; FPS-aware; safe truncation; multi-mode (auto/compact/standard/wide/fullscreen)

### Alerts

- `utils/telegram_alerts.py` — Cooldown/deduplication layer
- `utils/telegram_reporter.py` — Report builder
- `tools/offline_telegram_summary.py` — Offline formatter (preview + send modes)

### Research State

- `runtime/research_state/latest_research_state.md` — Compact summary written by `tools/research_state_writer.py`; intended as safe first-read for new research tasks

---

## 8. Safe To Read

Files confirmed safe to read without risk of secrets exposure:

**Root docs**: `README.md`, `CURRENT_PROJECT_STATUS.md`, `PROJECT_RULES.md`, `CODEX_START_HERE.md`, `CLAUDE.md`, `AGENTS.md`, `MASTER_AGENT_ROUTER.md`, `FILE_INDEX.md`, `DOCUMENTATION_MAP.md`, `KNOWN_ISSUES.md`, all `QUANT_*.md`, `INVENTORY_*.md`, `MARKET_MICROSTRUCTURE_*.md`, `BOUNDED_*.md`, `VULTR_PAPER_RUN.md`

**Config template**: `.env.example` (template only, no real keys)

**All docs/**: Full `docs/` tree including all 23 agent role guides, playbooks, templates, research sessions

**All source headers**: `polymarket/*.py`, `hft/*.py`, `utils/*.py`, `tools/*.py`, `research/*.py`, `scripts/*.py`, `dashboard/*.py`, `config/settings.py`, `main.py`

**Requirements**: `requirements.txt`

**Test files**: All files under `tests/`

**Compact runtime summary**: `runtime/research_state/latest_research_state.md`

**Backtest results**: `backtest_results/polymarket_5m/backtest_summary.json`, `equity_curve.csv`, `trades.csv` (generated, non-sensitive)

---

## 9. Must Not Be Touched

### Secrets / Credentials (Do Not Read or Print)

| Path | Reason |
|------|--------|
| `.env` | API keys, wallet addresses, private configs — never read |
| Any `*_key*`, `*_secret*`, `*wallet*`, `*private*` files if found | Credential material |

### Runtime Trading Code (Do Not Modify)

Per project rules and Phase 0 constraints:

| Area | Files |
|------|-------|
| Trading runtime | `polymarket/trader.py`, `polymarket/client.py`, `polymarket/order_manager.py`, `polymarket/order_intent.py` |
| Strategy logic | `polymarket/signal.py`, `polymarket/probability_model.py`, `polymarket/expected_value.py`, `polymarket/regime_diagnostics.py` |
| Replay logic | `polymarket/backtester_5m.py`, `tools/replay_analyzer.py` |
| Wallet/Risk/Execution | `utils/risk_manager.py`, `polymarket/risk_modes.py`, `polymarket/bankroll_tiers.py`, `hft/execution_engine.py`, `hft/risk_manager.py` |
| Live trading paths | Anything under `--mode live`; HFT live execution; `crypto_scalper/live_runner.py` |

### Generated Data (Do Not Edit)

| Path | Reason |
|------|--------|
| `runtime/` tree | Generated JSONL, CSV, reports — must remain as system-of-record |
| `logs/` | App logs — system-owned |
| `backtest_results/` | Generated output — overwritten by system |
| `.pytest_cache/` | Tool-generated |

---

## 10. Recommended Obsidian Structure

> **Note**: These are recommendations for a research OS built alongside this project. They are not changes to the source project.

```
Obsidian Vault: PolyQuant Research OS/
│
├── 00_MOC/                              # Maps of Content
│   ├── PROJECT_OVERVIEW.md              # Linked overview + phase tracker
│   ├── AGENT_ROLES_MOC.md               # Links to all 23 agent role notes
│   └── RESEARCH_MOC.md                  # Active research threads
│
├── 01_Project_Status/
│   ├── CURRENT_STATUS.md                # Mirror of CURRENT_PROJECT_STATUS.md
│   ├── KNOWN_ISSUES.md                  # Mirror + annotations
│   └── PHASE_TRACKER.md                 # Phase 1→4 progress
│
├── 02_Architecture/
│   ├── FOLDER_MAP.md                    # Derived from this report
│   ├── MODULE_REGISTRY.md               # Table of all modules + purpose
│   ├── DATA_FLOWS.md                    # Paper mode / live mode data flow
│   └── RISK_LADDER.md                   # Risk mode / bankroll tier diagram
│
├── 03_Research/
│   ├── sessions/                        # One note per research session
│   │   ├── 2026-05-17.md
│   │   └── 2026-05-18.md
│   ├── MARKOV_ANALYSIS.md               # Findings from markov_analysis.py
│   ├── REGIME_RESEARCH.md               # Regime diagnostics findings
│   └── INVENTORY_REPLAY_PLAN.md         # Phase 2 replay research
│
├── 04_Observability/
│   ├── JSONL_SCHEMA.md                  # Event channel schemas
│   ├── SCAN_LOG_SCHEMA.md               # CSV scan log fields
│   └── DAILY_REVIEW_TEMPLATE.md         # Template for daily log review
│
├── 05_Agent_Guides/                     # Mirror of docs/quant_agent_setup_md/
│   ├── roles/                           # One note per agent role
│   ├── playbooks/
│   └── templates/
│
├── 06_Design_Docs/
│   ├── FUTURE_DECISION_ENGINE.md
│   ├── REGIME_PROBABILITY_ENGINE.md
│   ├── BOUNDED_INVENTORY_ENGINE.md
│   └── LIFECYCLE_INVENTORY_ENGINE.md
│
├── 07_Decisions/
│   └── YYYY-MM-DD_decision_title.md     # ADR-style decision log
│
└── 08_Reference/
    ├── REQUIREMENTS.md                  # Key dependencies and versions
    ├── API_REFERENCE.md                 # Polymarket CLOB, Gamma, Binance
    └── GLOSSARY.md                      # Domain terms (PTB, EV, regime, etc.)
```

**Obsidian Plugins Recommended**: Dataview (for dynamic tables from frontmatter), Templater (session/decision templates), Canvas (architecture diagrams), Graph view (for cross-linking research threads).

---

## 11. Recommended Hermes Scaffold

> **Note**: Hermes here refers to a research-only worker agent. These are recommendations only — no code created in Phase 0.

Hermes should be scoped as **read-only research** — it reads JSONL/CSV logs, runs offline tools, and writes research summaries. It must never touch runtime, strategy, wallet, or execution code.

### Proposed Hermes Boundaries

```
hermes/
├── __init__.py
├── config.py                            # Hermes-specific config (read-only paths, output dir)
├── runner.py                            # Hermes CLI entry point
│
├── readers/
│   ├── jsonl_reader.py                  # Read from runtime/quant_data/
│   ├── csv_reader.py                    # Read from runtime/realtime_logs/
│   └── report_reader.py                 # Read from runtime/reports/
│
├── analyzers/
│   ├── session_analyzer.py              # Wrap tools/session_runtime_evaluator.py (read-only call)
│   ├── no_entry_analyzer.py             # Wrap tools/no_entry_analyzer.py
│   ├── data_quality_checker.py          # Wrap tools/quant_data_quality.py
│   └── paper_evaluator.py              # Wrap tools/paper_evaluation_report.py
│
├── writers/
│   ├── research_state_writer.py         # Write to runtime/research_state/ only
│   └── obsidian_exporter.py            # Export session notes to Obsidian vault
│
└── outputs/
    └── hermes_reports/                  # Hermes-owned output directory (separate from runtime/reports/)
```

### Hermes Operating Rules

1. **Read scope**: `runtime/quant_data/`, `runtime/realtime_logs/`, `runtime/research_state/`, `backtest_results/`
2. **Write scope**: `runtime/research_state/`, `hermes/outputs/hermes_reports/`
3. **Never import from**: `polymarket/`, `hft/`, `utils/risk_manager.py`, `utils/position_tracker.py` (runtime modules)
4. **Allowed imports from**: `tools/` (call as subprocess or import individual analysis functions), `utils/logger.py`, `utils/scan_log_loader.py`
5. **No feedback loop**: Hermes outputs are evidence only; runtime does not read Hermes outputs
6. **Trigger**: Manual or scheduled; never triggered by runtime events

### Hermes CLI (Proposed)

```bash
python -m hermes.runner --date 2026-05-18 --task session-summary
python -m hermes.runner --date 2026-05-18 --task no-entry-analysis
python -m hermes.runner --date 2026-05-18 --task data-quality
python -m hermes.runner --date 2026-05-18 --task paper-eval
python -m hermes.runner --date 2026-05-18 --task export-obsidian
```

---

## 12. Phase 0 Safety Confirmation

**This section certifies the Phase 0 constraints were honored during this scan.**

| Constraint | Status |
|-----------|--------|
| Worked only under `C:\Users\POOHXYZ\Desktop\quant` | CONFIRMED |
| Did not scan entire drive | CONFIRMED |
| Did not modify trading runtime code | CONFIRMED — no source files edited |
| Did not modify strategy | CONFIRMED |
| Did not modify replay logic | CONFIRMED |
| Did not modify wallet/risk/execution | CONFIRMED |
| Did not enable live trading | CONFIRMED |
| Did not touch secrets | CONFIRMED — `.env` identified by path only, not read |
| Did not read or print secret values | CONFIRMED |
| Did not create, edit, delete, rename, or move any source files | CONFIRMED |
| Created only the single allowed report file | CONFIRMED — this file only |
| No code changes made | CONFIRMED |

**Sensitive files identified but NOT read:**

- `Polymarket-Adaptive-Quant-Engine-v.1/.env` — Contains API keys, wallet config, private settings

**Uncertainties (NEEDS_EVIDENCE):**

- `crypto_scalper/live_runner.py` live readiness — not assessed; marked as potential live path
- Full contents of `.codex/security/` — directory noted, not read; may contain additional constraints
- Exact contents of `runtime/quant_data/` JSONL files — not read (generated data); schemas derived from module headers
- Whether `scripts/vultr_deploy_paper.py` deploys real infrastructure — not verified in Phase 0

**Phase 0 made zero modifications to any source or runtime file.**
The only file created during this phase is:
`C:\Users\POOHXYZ\Desktop\quant\PROJECT_DISCOVERY_REPORT.md`

---

*End of Phase 0 Discovery Report*
