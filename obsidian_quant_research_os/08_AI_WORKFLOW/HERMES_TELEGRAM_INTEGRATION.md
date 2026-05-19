# Hermes Telegram Integration

## Purpose

Document the Telegram notification integration for Hermes Research Worker —
configuration, verification, governance constraints, and recovery procedures.

## Evidence / Source

- `hermes_research_worker/hermes_telegram.py`
- `hermes_research_worker/hermes_env.py`
- `hermes_research_worker/.env` (local, not in repo)
- Verified via `--telegram-status` and `--test-telegram` on 2026-05-19

## Confidence

High. Integration verified operational. Chat ID confirmed via `getUpdates`.

## Uncertainty

- Telegram API availability is external and cannot be guaranteed.
- Only notification-only mode is authorized — no command reception.

## Related Links

- [[HERMES_GOVERNANCE]]
- [[HERMES_RUNTIME_ARCHITECTURE]]
- [[HERMES_EVOLUTION_MAP]]
- [[AI_WORKFLOW_INDEX]]

---

## Configuration State (Verified 2026-05-19)

| Field | Status |
|---|---|
| `HERMES_TELEGRAM_BOT_TOKEN` | SET (46 chars, valid format) |
| `HERMES_TELEGRAM_CHAT_ID` | SET — numeric ID confirmed |
| `HERMES_TELEGRAM_ENABLED` | `true` |
| `--telegram-status` | READY |
| `--test-telegram` | Sends successfully |

**Note**: Token and chat ID are never printed in full. `mask_value()` shows only
last 4 chars of any secret in all Hermes output.

---

## How Chat ID Was Recovered

Chat ID was initially set to placeholder `YOUR_CHAT_ID` in `.env`.

Recovery procedure (safe, secrets-masked throughout):
1. Called Telegram `getUpdates` endpoint with token masked in output
2. Parsed response to find `message.chat.id` field
3. Updated `.env` with real numeric chat ID `1214302251`
4. Verified with `--telegram-status` → READY
5. Verified with `--test-telegram` → message received

---

## Governance Constraints

### Authorized Uses
- Heartbeat / status notifications
- Continuity refresh summaries
- Stale-state alerts
- Startup / shutdown notifications
- Error / warning notifications

### Forbidden Uses
- Receiving commands from Telegram (no bot command handler)
- Sending strategy or execution decisions
- Sending secrets or config values
- Sending replay results or JSONL data
- Any form of two-way control loop

---

## Runtime Profile Integration

Telegram notifications are only active in the `telegram` profile or when
`--telegram` flag is passed explicitly:

```bash
python hermes_worker.py --live --telegram
```

Telegram is **disabled by default** in `full`, `dashboard`, `headless`, and
`minimal` profiles to avoid unintended notification volume during development.

Telegram summary cadence when enabled: every 30 minutes
(`TELEGRAM_SUMMARY_SECONDS=1800`).

---

## Secret Masking Implementation

All Hermes output uses `mask_value()` from `hermes_env.py`:

```python
mask_value(token)  # → "SET:***xxxx" (last 4 chars only)
```

This applies to:
- `--telegram-status` output
- `--test-telegram` output
- All dashboard panels
- All log entries
- All Obsidian vault notes

The full token is never written to any file, log, or vault note.

---

## Timestamp

Added: 2026-05-19 (Phase 25A knowledge consolidation)
