# Hermes Governed Operational Runtime

## Purpose

This document defines the local governed runtime setup for Hermes. Hermes is research-only, notification-only, and operator-governed. It has no authority to trade, mutate the protected runtime repository, run replay jobs, rewrite the vault autonomously, or promote truth.

## Local Model Configuration

Hermes uses local Ollama by default:

- endpoint: `http://localhost:11434`
- preferred model: `qwen3:latest`
- fallback model: `qwen2.5:latest`
- default timeout: `30` seconds

The operator can override these values with environment variables:

- `HERMES_MODEL`
- `HERMES_FALLBACK_MODEL`
- `HERMES_OLLAMA_HOST`
- `HERMES_OLLAMA_TIMEOUT`
- `HERMES_RETRIEVAL_MAX_DOCS`

## Telegram Notification Mode

Telegram integration is notification-only. Tokens are loaded only from environment variables and are never printed by status commands.

Required variables:

- `HERMES_TELEGRAM_ENABLED=1`
- `HERMES_TELEGRAM_BOT_TOKEN`
- `HERMES_TELEGRAM_CHAT_ID`
- `HERMES_TELEGRAM_TIMEOUT`

Allowed notification types:

- startup checks
- task summary notifications
- contradiction candidate alerts
- session handoff draft notifications
- stale-state warnings

Prohibited notification behavior:

- no trading instructions
- no replay execution
- no autonomous market conclusions
- no truth mutation
- no vault rewriting

## Startup Automation

Use the launcher from the canonical root:

```powershell
.\start_hermes.ps1
```

Optional switches:

```powershell
.\start_hermes.ps1 -RefreshContinuity
.\start_hermes.ps1 -NotifyTelegram
.\start_hermes.ps1 -SkipModelProbe
```

The batch helper also exists:

```bat
hermes_start.bat
```

## Direct Verification Commands

Run these from `C:\quant\Quant-Lifecycle-Intelligence-Engine\hermes_research_worker`:

```powershell
python hermes_worker.py --check-paths
python hermes_worker.py --ollama-status --model-probe
python hermes_worker.py --telegram-status
python hermes_worker.py --test-telegram
python hermes_worker.py --governed-startup --model-probe
```

## Safety Boundaries

- Runtime behavior changed: No
- Live behavior changed: No
- Trading runtime modified: No
- Replay logic modified: No
- Runtime repo modified: No
- Autonomous trading enabled: No
- Autonomous vault rewriting enabled: No
- Autonomous replay execution enabled: No
- Secrets exposed: No
