# Hermes Live Runtime Profiles

## Overview

Runtime profiles let the operator choose which services to launch with `--live`.
All profiles are governed, research-only, and advisory-only.

## Profile Reference

### `full` (default)

```bash
python hermes_worker.py --live
python hermes_worker.py --live --live-profile full
```

**Services:** runtime loop + terminal dashboard + web dashboard + supervisor

Best for: primary operator terminal session. Provides full observability.

---

### `dashboard`

```bash
python hermes_worker.py --live --dashboard-only
python hermes_worker.py --live --live-profile dashboard
```

**Services:** runtime loop + terminal dashboard + supervisor (no web)

Best for: terminal-only environments, or when the web dashboard is not needed.

---

### `headless`

```bash
python hermes_worker.py --live --headless
python hermes_worker.py --live --live-profile headless
```

**Services:** runtime loop + web dashboard + supervisor (no terminal rich UI)

Best for: server environments, background sessions, SSH without full TTY.
Access the dashboard at http://127.0.0.1:8484.

---

### `minimal`

```bash
python hermes_worker.py --live --live-profile minimal
```

**Services:** runtime loop + supervisor only

Best for: resource-constrained environments, or when only the runtime loop is needed.
Use `--runtime-status` to check state.

---

### `telegram`

```bash
python hermes_worker.py --live --live-profile telegram
# or equivalently:
python hermes_worker.py --live --telegram
```

**Services:** full stack + Telegram notifications (30m interval)

Best for: unattended operation with mobile alerts.
Requires `HERMES_TELEGRAM_ENABLED=true` and valid bot token/chat_id in `.env`.

---

## Combining Flags

Flags override profiles:

```bash
# Minimal profile but add telegram
python hermes_worker.py --live --live-profile minimal --telegram

# Full profile on a custom port
python hermes_worker.py --live --web-port 9000

# Headless with browser auto-open
python hermes_worker.py --live --headless --open-browser
```

## Runtime Cadence (all profiles)

| Event | Interval |
|---|---|
| Heartbeat | Every 30s tick |
| Continuity refresh (research_state + task_queue) | 15 minutes |
| Stale-state check | 1 hour |
| Ollama health check | 1 hour |
| Telegram summary (if enabled) | 30 minutes |
| Supervisor health check | 15 seconds |

## Safety (all profiles)

All profiles share the same hard-coded safety constraints:

- `research_only = True`
- `no_runtime_writes = True`
- `autonomous_trading_enabled = False`
- `autonomous_replay_enabled = False`
- `autonomous_vault_rewrite_enabled = False`
- `runtime_repo_modified = False`
