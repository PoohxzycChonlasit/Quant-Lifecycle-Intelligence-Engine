"""
Notification message builders for governed Hermes.

These helpers build short operator-facing summaries. They do not send commands,
promote facts, execute replay, or mutate runtime state.
"""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import Any

from hermes_paths import COMPACT_STATE_FILE
from hermes_telegram_formatter import (
    format_research_brief,
    format_research_state_card,
    format_task_frontier_card,
)


def _yes_no(value: object) -> str:
    return "Yes" if bool(value) else "No"


def build_startup_summary_message(startup: dict[str, Any]) -> str:
    ollama = startup.get("ollama", {})
    telegram = startup.get("telegram", {})
    safety = startup.get("safety", {})
    refreshed = startup.get("refreshed", [])
    return "\n".join(
        [
            "Hermes governed startup",
            f"model={ollama.get('model_selected') or 'NONE'}",
            f"ollama_reachable={_yes_no(ollama.get('ollama_reachable'))}",
            f"telegram_status={telegram.get('status', 'UNKNOWN')}",
            f"compact_state_loaded={_yes_no(startup.get('compact_state_loaded'))}",
            f"refreshed={', '.join(refreshed) if refreshed else 'None'}",
            f"runtime_behavior_changed={safety.get('runtime_behavior_changed', False)}",
            f"autonomous_trading={safety.get('autonomous_trading_enabled', False)}",
            f"autonomous_replay={safety.get('autonomous_replay_execution_enabled', False)}",
            f"autonomous_vault_rewrite={safety.get('autonomous_vault_rewriting_enabled', False)}",
        ]
    )


def build_research_state_message(summary: dict[str, Any]) -> str:
    return format_research_state_card(summary)


def build_task_frontier_message(summary: dict[str, Any]) -> str:
    return format_task_frontier_card(summary)


def build_research_brief_message(research: dict[str, Any], task: dict[str, Any]) -> str:
    return format_research_brief(research, task)


def build_stale_state_warning(path: Path = COMPACT_STATE_FILE, *, stale_hours: int = 24) -> dict[str, object]:
    if not path.exists():
        return {
            "stale": True,
            "message": "Hermes stale-state warning\ncompact_state=MISSING\naction=run governed startup",
        }
    modified = datetime.datetime.fromtimestamp(path.stat().st_mtime, tz=datetime.timezone.utc)
    age_hours = (datetime.datetime.now(datetime.timezone.utc) - modified).total_seconds() / 3600
    stale = age_hours > stale_hours
    return {
        "stale": stale,
        "age_hours": round(age_hours, 2),
        "message": "\n".join(
            [
                "Hermes stale-state warning",
                f"compact_state_age_hours={round(age_hours, 2)}",
                f"stale={stale}",
                "action=refresh continuity if stale",
            ]
        ),
    }


def build_contradiction_advisory_message() -> str:
    return "\n".join(
        [
            "Hermes contradiction candidate advisory",
            "status=operator_review_required",
            "auto_resolve=False",
            "fact_promotion=False",
            "next=review contradiction candidates with evidence lineage",
        ]
    )
