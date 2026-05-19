# Telegram Setup

## Purpose

Configure Hermes Telegram notifications without giving Hermes command authority. Telegram is outbound notification-only.

## Setup Steps

1. Create a Telegram bot with BotFather.
2. Store the bot token outside git in `hermes_research_worker\.env` or the user environment.
3. Send one message to the bot from the target Telegram chat.
4. Retrieve the chat id manually using Telegram `getUpdates`.
5. Store the chat id outside git in `hermes_research_worker\.env` or the user environment.
6. Set `HERMES_TELEGRAM_ENABLED=1`.
7. Verify with:

```powershell
hermes --telegram-status
hermes --test-telegram
```

## Safe Commands

```powershell
hermes --telegram-setup
hermes --telegram-chat-id-help
hermes --telegram-status
hermes --notify-summary --summary-kind startup
hermes --notify-summary --summary-kind research-state
hermes --notify-summary --summary-kind task-frontier
hermes --notify-summary --summary-kind stale-state
hermes --notify-summary --summary-kind contradiction
```

## Secret Discipline

- Do not commit `.env`.
- Do not paste bot tokens into reports.
- Hermes status commands print only `SET` or `UNSET`.
- Hermes does not receive Telegram commands.
- Hermes does not trade, run replay, rewrite vault notes, or promote facts.
