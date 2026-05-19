# Hermes Runtime Architecture

## Purpose

Document the complete governed architecture of the Hermes Research Worker as of
Phase 24G (2026-05-19). This note is the authoritative runtime architecture reference
within the Obsidian vault.

## Evidence / Source

- `hermes_research_worker/docs/UNIFIED_LIVE_RUNTIME.md`
- `hermes_research_worker/docs/BACKGROUND_RUNTIME.md`
- `hermes_research_worker/docs/GOVERNED_RUNTIME_LOOP.md`
- `hermes_research_worker/docs/LIVE_DASHBOARD.md`
- `hermes_research_worker/docs/RUNTIME_OBSERVABILITY.md`
- `hermes_research_worker/HERMES_OPERATIONAL_RUNTIME.md`

## Confidence

High — architecture is implemented and verified operational.

## Uncertainty

- Telegram Qwen3 model integration (LLM-assisted research) is not yet enabled.
- Contradiction monitoring is passive (event-log based), not AI-assisted.

## Related Links

- [[HERMES_GOVERNANCE]]
- [[HERMES_EVOLUTION_MAP]]
- [[HERMES_TELEGRAM_INTEGRATION]]
- [[AI_WORKFLOW_INDEX]]
- [[QUANT_OS_COMPACT_STATE]]

---

## Single-Command Runtime

```bash
python hermes_worker.py --live
```

Launches the complete governed stack:

```
Main thread:  Terminal dashboard (rich.Live, Ctrl+C exits all)
Thread 1:     Background runtime loop (15m/1h refresh cadence)
Thread 2:     Web dashboard (http://127.0.0.1:8484, read-only)
Thread 3:     Runtime supervisor (15s health check, max 3 restarts)
              Shared: runtime/HERMES_RUNTIME_STATE.json + HERMES_STOP
```

---

## Runtime Profiles

| Profile | Terminal UI | Web Dashboard | Telegram |
|---|---|---|---|
| `full` (default) | Yes | Yes | No |
| `dashboard` | Yes | No | No |
| `headless` | No | Yes | No |
| `minimal` | No | No | No |
| `telegram` | Yes | Yes | Yes |

---

## Background Runtime Cadence

| Event | Interval |
|---|---|
| Stop-file poll | 30 seconds |
| Heartbeat | Every tick |
| Continuity refresh (research_state + task_queue) | 15 minutes |
| Stale-state check | 1 hour |
| Ollama health check | 1 hour |
| Telegram summary (if enabled) | 30 minutes |
| Supervisor health check | 15 seconds |

---

## Module Map

| Module | Purpose |
|---|---|
| `hermes_worker.py` | CLI entry point — all commands |
| `hermes_background_runtime.py` | Bounded background loop, stop mechanism |
| `hermes_dashboard.py` | Rich terminal dashboard (read-only) |
| `hermes_web_dashboard.py` | Stdlib web dashboard (127.0.0.1 only) |
| `hermes_live_runtime.py` | Unified orchestrator (`--live`) |
| `hermes_startup_runtime.py` | Governed startup checks |
| `hermes_runtime_config.py` | Config loader (safety flags hard-coded) |
| `hermes_telegram.py` | Notification-only Telegram integration |
| `hermes_ollama.py` | Local Ollama/Qwen health checks |
| `hermes_compact_state.py` | Compact state reader/writer |
| `hermes_research_state.py` | Research state dashboard builder |
| `hermes_task_queue.py` | Advisory task queue builder |
| `hermes_notifications.py` | Message builders (no send authority) |
| `hermes_paths.py` | Path registry |
| `hermes_env.py` | Safe `.env` loader (no secret printing) |

---

## Runtime State Files

| File | Written by | Purpose |
|---|---|---|
| `runtime/HERMES_RUNTIME_STATE.json` | Background loop | Heartbeat, cadence, event log |
| `runtime/HERMES_STOP` | `--stop-runtime` or supervisor | Graceful shutdown signal |

---

## Hard-Coded Safety Flags

These cannot be changed by environment variables or runtime arguments:

- `research_only = True`
- `no_runtime_writes = True`
- `autonomous_trading_enabled = False`
- `autonomous_replay_enabled = False`
- `autonomous_vault_rewrite_enabled = False`
- `autonomous_truth_mutation_enabled = False`
- Web dashboard: `BIND_HOST = "127.0.0.1"`, `ALLOWED_METHODS = {"GET"}`

---

## Graceful Shutdown

1. Ctrl+C → terminal dashboard exits
2. Stop event set
3. `HERMES_STOP` file written
4. Runtime loop exits within one tick (~30s)
5. Web dashboard thread stops
6. Supervisor thread stops
7. Process exits cleanly

---

## CLI Commands Reference

```bash
# Unified live runtime (recommended)
python hermes_worker.py --live
python hermes_worker.py --live --telegram
python hermes_worker.py --live --headless
python hermes_worker.py --live --open-browser

# Individual components
python hermes_worker.py --background-runtime
python hermes_worker.py --dashboard
python hermes_worker.py --dashboard-web
python hermes_worker.py --runtime-status
python hermes_worker.py --stop-runtime

# Verification
python hermes_worker.py --dry-run
python hermes_worker.py --ollama-status
python hermes_worker.py --telegram-status
python hermes_worker.py --governed-startup
```

---

## Timestamp

Added: 2026-05-19 (Phase 25A knowledge consolidation)
