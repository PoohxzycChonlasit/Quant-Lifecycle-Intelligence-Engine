# Hermes Background Runtime

## Purpose

Provide a safe, bounded, advisory-only background runtime loop for Hermes Research Worker.
The loop refreshes research continuity state, monitors for stale state, checks Ollama/Qwen
health, and sends optional Telegram summaries — nothing more.

## Hard Safety Constraints (non-configurable)

| Constraint | Value |
|---|---|
| research_only | True |
| no_runtime_writes | True |
| autonomous_trading_enabled | False |
| autonomous_replay_enabled | False |
| autonomous_vault_rewrite_enabled | False |
| autonomous_truth_mutation_enabled | False |
| runtime_repo_in_scope | False |

The loop NEVER modifies `Polymarket-Adaptive-Quant-Engine-v.1` or any trading runtime file.
The loop NEVER executes replay jobs.
The loop NEVER promotes facts autonomously.
The loop NEVER rewrites vault notes autonomously.

## Runtime Cadence

| Event | Interval | Purpose |
|---|---|---|
| Stop-file poll | 30 seconds | Check for graceful shutdown signal |
| Heartbeat | Every tick | Record last-alive timestamp |
| Continuity refresh | 15 minutes | Refresh research_state + task_queue dashboards |
| Stale-state check | 1 hour | Detect stale research state |
| Ollama health check | 1 hour | Verify local Ollama/Qwen availability |
| Telegram summary | 30 minutes | Optional notification-only summary |

## CLI Commands

```bash
# Start the background loop (blocking — run in a separate terminal or as a background process)
python hermes_worker.py --background-runtime

# Start with optional Telegram summaries
python hermes_worker.py --background-runtime --runtime-telegram

# Check current loop state (read-only, safe at any time)
python hermes_worker.py --runtime-status

# Request graceful shutdown
python hermes_worker.py --stop-runtime
```

## To Run in Background (Windows)

```bash
# Start in a separate terminal window
start python hermes_worker.py --background-runtime

# Or redirect output to a log file
python hermes_worker.py --background-runtime > runtime/hermes_runtime.log 2>&1
```

## Runtime Control Files

| File | Purpose |
|---|---|
| `runtime/HERMES_STOP` | Create this file to request graceful shutdown |
| `runtime/HERMES_RUNTIME_STATE.json` | Current loop state (read by --runtime-status) |

## Observability

`--runtime-status` reports:

- `loop_status` — running / stopped / not_started / error
- `start_time` — when the loop was started
- `last_heartbeat` — most recent tick timestamp
- `last_continuity_refresh` — last research_state+task_queue refresh
- `last_stale_check` — last stale-state monitoring run
- `last_ollama_check` — last Ollama health check
- `last_telegram_summary` — last optional Telegram notification
- `iteration_count` — total ticks completed
- `ollama_reachable` — current Ollama health
- `recent_events` — last 20 bounded event log entries

## Write Targets

The background loop writes ONLY to:

- `hermes_research_worker/runtime/HERMES_RUNTIME_STATE.json`
- `obsidian_quant_research_os/` governed dashboard files (research_state, task_queue, compact_state)

It NEVER writes to `Polymarket-Adaptive-Quant-Engine-v.1` or any other path.

## Safety Confirmation

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Autonomous trading enabled: No
- Autonomous vault rewriting enabled: No
- Autonomous replay execution enabled: No
- Autonomous truth mutation enabled: No
