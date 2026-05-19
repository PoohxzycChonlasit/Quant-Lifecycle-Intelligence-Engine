# Hermes Evolution Map

## Purpose

Track the phase-by-phase evolution of the Hermes Research Worker from initial
scaffold to operational governed runtime. This is the authoritative phase
timeline for Hermes within the Obsidian vault.

## Evidence / Source

- `hermes_research_worker/HERMES_OPERATIONAL_RUNTIME.md`
- `hermes_research_worker/docs/` (BACKGROUND_RUNTIME, LIVE_DASHBOARD, UNIFIED_LIVE_RUNTIME)
- `obsidian_quant_research_os/10_REPORTS/PROJECT_STATUS_SNAPSHOT_2026-05-19.md`

## Confidence

High for phases confirmed operational. Low for future phases not yet started.

## Uncertainty

- Phase 26+ is not planned and does not exist.
- LLM-assisted research (Ollama/Qwen3 integrated into task execution) is not yet
  active — Ollama is available but not called for research tasks.

## Related Links

- [[HERMES_GOVERNANCE]]
- [[HERMES_RUNTIME_ARCHITECTURE]]
- [[HERMES_TELEGRAM_INTEGRATION]]
- [[AI_WORKFLOW_INDEX]]
- [[QUANT_OS_COMPACT_STATE]]

---

## Phase Timeline

### Phases 4–23: Hermes Scaffold
- **Status**: Operational
- **Period**: Pre-2026-05-19
- **Key deliverables**:
  - Initial Hermes scaffold (`hermes_worker.py`)
  - Governed startup checks (`hermes_startup_runtime.py`)
  - Path registry, env loader, compact state reader
  - Telegram integration (notification-only)
  - Dry-run and safety verification
  - Advisory dashboard builders (research_state, task_queue)
  - Ollama/Qwen3 health check
  - Governance layer: hard-coded safety flags, no trading authority

---

### Phase 24E: Bounded Background Runtime Loop
- **Status**: Operational
- **Completed**: 2026-05-19
- **Module**: `hermes_background_runtime.py`
- **Key deliverables**:
  - Interval scheduler: 30s tick, 15m continuity refresh, 1h stale/Ollama checks
  - Heartbeat: every tick
  - Graceful shutdown via `HERMES_STOP` file
  - Runtime state persistence: `runtime/HERMES_RUNTIME_STATE.json`
  - CLI: `--background-runtime`, `--runtime-status`, `--stop-runtime`
  - MAX_LOG_ENTRIES=200 (bounded event log)
- **Safety**: `research_only=True`, `autonomous_trading_enabled=False`,
  `autonomous_replay_enabled=False` — all hard-coded

---

### Phase 24F: Live Dashboard UI
- **Status**: Operational
- **Completed**: 2026-05-19
- **Modules**: `hermes_dashboard.py`, `hermes_web_dashboard.py`
- **Key deliverables**:
  - Rich terminal dashboard (1Hz refresh, color-coded panels)
  - Layout: header, loop status, cadence timers, health, timestamps, event feed (18 entries)
  - Stdlib web dashboard (`http://127.0.0.1:8484`, GET-only, no CDN)
  - Web endpoints: `/` (HTML), `/api/status` (JSON), `/health` (text)
  - 2s JS polling auto-refresh in browser
  - CLI: `--dashboard`, `--runtime-ui`, `--dashboard-web`, `--web-port`
- **Safety**: `BIND_HOST="127.0.0.1"` hard-coded, `ALLOWED_METHODS={"GET"}` only

---

### Phase 24G: Unified `--live` Orchestrator
- **Status**: Operational
- **Completed**: 2026-05-19
- **Module**: `hermes_live_runtime.py`
- **Key deliverables**:
  - Single `python hermes_worker.py --live` launches entire governed stack
  - Thread architecture: main (terminal dashboard) + 3 daemon threads (runtime loop, web dashboard, supervisor)
  - 5 runtime profiles: `full`, `dashboard`, `headless`, `minimal`, `telegram`
  - Bounded supervisor: 15s health check, MAX_RESTART_ATTEMPTS=3
  - Coordinated Ctrl+C shutdown: stop_event → request_stop() → join threads (8s timeout)
  - CLI: `--live`, `--live-profile`, `--headless`, `--dashboard-only`, `--telegram`, `--open-browser`

---

### Phase 25A: Knowledge Consolidation
- **Status**: Complete (2026-05-19)
- **Completed**: 2026-05-19
- **Key deliverables**:
  - Created vault folders: `05_LIFECYCLE`, `06_MICROSTRUCTURE`, `07_MARKET_MEMORY`,
    `10_REPORTS`, `12_CONTRADICTIONS`
  - Created vault notes (8 new files):
    - `05_LIFECYCLE/LIFECYCLE_INTELLIGENCE.md`
    - `06_MICROSTRUCTURE/MARKET_MICROSTRUCTURE_INDEX.md`
    - `07_MARKET_MEMORY/MARKET_MEMORY_INDEX.md`
    - `08_AI_WORKFLOW/HERMES_RUNTIME_ARCHITECTURE.md`
    - `08_AI_WORKFLOW/HERMES_GOVERNANCE.md`
    - `08_AI_WORKFLOW/HERMES_EVOLUTION_MAP.md` (this file)
    - `08_AI_WORKFLOW/HERMES_TELEGRAM_INTEGRATION.md`
    - `10_REPORTS/PROJECT_STATUS_SNAPSHOT_2026-05-19.md`
    - `10_REPORTS/REPLAY_INTELLIGENCE_SUMMARY.md`
    - `12_CONTRADICTIONS/CONTRADICTION_INDEX.md`
  - Updated: `AI_WORKFLOW_INDEX.md`, `QUANT_OS_COMPACT_STATE.md`,
    `MASTER_QUANT_OS_INDEX.md`, `HYPOTHESES.md`
- **Governance**: Append-first discipline maintained; no FACT promoted; no vault broad-scan

---

## Future Phases (Not Yet Planned)

| Phase | Description | Gate |
|---|---|---|
| Phase 25B+ | LLM-assisted research tasks via Ollama/Qwen3 | Operator approval required |
| Phase 26+ | Not defined | Not planned |

---

## Governance Evolution Summary

| Phase | Key Governance Event |
|---|---|
| Phases 4–23 | Safety flags established: `research_only`, `no_runtime_writes` |
| Phase 24E | `HERMES_STOP` mechanism; bounded event log (MAX_LOG_ENTRIES=200) |
| Phase 24F | Web dashboard bound to 127.0.0.1 only; GET-only |
| Phase 24G | Bounded supervisor (max 3 restarts); coordinated shutdown |
| Phase 25A | Vault knowledge governance documented in HERMES_GOVERNANCE.md |

---

## Timestamp

Added: 2026-05-19 (Phase 25A knowledge consolidation)
