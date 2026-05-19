"""
Telegram notification-only integration for governed Hermes.

Secrets are loaded from environment variables and never printed. This module
only sends notifications; it does not receive commands or create autonomous
control authority.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Mapping

from hermes_env import mask_value, merged_env_with_dotenv


def _env_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class TelegramConfig:
    enabled: bool
    bot_token: str | None
    chat_id: str | None
    timeout: int = 10
    mode: str = "notification_only"

    @property
    def configured(self) -> bool:
        return bool(self.bot_token and self.chat_id)


def load_telegram_config(environ: Mapping[str, str] | None = None) -> TelegramConfig:
    env = merged_env_with_dotenv() if environ is None else environ
    timeout_value = env.get("HERMES_TELEGRAM_TIMEOUT", "10")
    try:
        timeout = max(1, int(timeout_value))
    except ValueError:
        timeout = 10
    return TelegramConfig(
        enabled=_env_bool(env.get("HERMES_TELEGRAM_ENABLED"), False),
        bot_token=env.get("HERMES_TELEGRAM_BOT_TOKEN") or None,
        chat_id=env.get("HERMES_TELEGRAM_CHAT_ID") or None,
        timeout=timeout,
    )


def telegram_status(config: TelegramConfig | None = None) -> dict[str, object]:
    cfg = config or load_telegram_config()
    if not cfg.configured:
        status = "NOT_CONFIGURED"
    elif not cfg.enabled:
        status = "DISABLED"
    else:
        status = "READY"
    return {
        "status": status,
        "configured": cfg.configured,
        "enabled": cfg.enabled,
        "mode": cfg.mode,
        "token": "SET" if cfg.bot_token else "UNSET",
        "chat_id": "SET" if cfg.chat_id else "UNSET",
    }


def telegram_setup_status(config: TelegramConfig | None = None) -> dict[str, object]:
    """Return operator setup guidance without exposing token/chat-id values."""

    cfg = config or load_telegram_config()
    status = telegram_status(cfg)
    return {
        **status,
        "bot_token": "SET" if cfg.bot_token else "UNSET",
        "chat_id": "SET" if cfg.chat_id else "UNSET",
        "bot_token_masked": mask_value(cfg.bot_token),
        "chat_id_masked": mask_value(cfg.chat_id),
        "setup_steps": [
            "Create a Telegram bot with BotFather and keep the token outside git.",
            "Set HERMES_TELEGRAM_BOT_TOKEN in hermes_research_worker\\.env or the user environment.",
            "Send a message to the bot from the target chat.",
            "Run hermes --telegram-chat-id-help for safe retrieval guidance.",
            "Set HERMES_TELEGRAM_CHAT_ID and HERMES_TELEGRAM_ENABLED=1 for notification-only mode.",
            "Run hermes --telegram-status and hermes --test-telegram.",
        ],
    }


def telegram_chat_id_help() -> dict[str, object]:
    """Describe chat-id retrieval without printing secret token values."""

    return {
        "title": "Telegram chat-id retrieval",
        "steps": [
            "Ensure HERMES_TELEGRAM_BOT_TOKEN is set in .env or the user environment.",
            "Send a message to the Hermes bot from the Telegram chat that should receive alerts.",
            "Open https://api.telegram.org/bot<token>/getUpdates locally, replacing <token> yourself.",
            "Copy the chat.id value into HERMES_TELEGRAM_CHAT_ID.",
            "Set HERMES_TELEGRAM_ENABLED=1 only after the chat id is correct.",
        ],
        "secrets_printed": False,
        "mode": "notification_only",
    }


def send_telegram_notification(message: str, config: TelegramConfig | None = None, dry_run: bool = False) -> dict[str, object]:
    """Send a notification if Telegram is configured and enabled."""

    cfg = config or load_telegram_config()
    status = telegram_status(cfg)
    if not cfg.configured:
        return {"ok": False, "status": "NOT_CONFIGURED", "notification_sent": False}
    if not cfg.enabled:
        return {"ok": False, "status": "DISABLED", "notification_sent": False}
    if dry_run:
        return {"ok": True, "status": "DRY_RUN", "notification_sent": False}

    url = f"https://api.telegram.org/bot{cfg.bot_token}/sendMessage"
    payload = urllib.parse.urlencode({"chat_id": cfg.chat_id, "text": message}).encode("utf-8")
    request = urllib.request.Request(url, data=payload, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=cfg.timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
        data = json.loads(raw) if raw else {}
        return {
            "ok": bool(data.get("ok")),
            "status": "SENT" if data.get("ok") else "SEND_FAILED",
            "notification_sent": bool(data.get("ok")),
        }
    except urllib.error.URLError as exc:
        return {"ok": False, "status": "SEND_FAILED", "notification_sent": False, "error": exc.__class__.__name__}
    except Exception as exc:
        return {"ok": False, "status": "SEND_FAILED", "notification_sent": False, "error": exc.__class__.__name__}
