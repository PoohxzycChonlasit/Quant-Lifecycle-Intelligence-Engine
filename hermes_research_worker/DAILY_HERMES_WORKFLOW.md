# Daily Hermes Workflow

## Daily Startup

Run:

```powershell
hermes --daily-startup
```

Optional operator-controlled flags:

```powershell
hermes --daily-startup --notify-telegram
hermes --daily-startup --refresh-continuity
hermes --daily-startup --write-startup-report
```

The helper script is:

```powershell
.\daily_hermes_startup.ps1 -NotifyTelegram
```

## What Daily Startup Checks

- canonical Hermes root
- compact-state availability
- Ollama availability
- qwen model availability
- Telegram setup status
- optional scoped continuity refresh
- optional local startup report

## Boundaries

- Research-only.
- Advisory-only task frontier.
- No autonomous trading.
- No autonomous replay execution.
- No autonomous vault rewriting.
- No automatic fact promotion.
- No protected runtime repository mutation.
