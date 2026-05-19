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
    return "\n".join(
        [
            "Hermes research-state summary",
            f"phase={summary.get('phase', 'UNKNOWN')}",
            f"maturity_score={summary.get('maturity_score', 'UNKNOWN')}",
            f"facts={summary.get('fact_count', 'UNKNOWN')}",
            f"weak_signals={summary.get('weak_signal_count', 'UNKNOWN')}",
            f"next={summary.get('next_best_actions', ['NEEDS_REVIEW'])[0] if summary.get('next_best_actions') else 'NEEDS_REVIEW'}",
            "authority=advisory_only",
        ]
    )


def build_task_frontier_message(summary: dict[str, Any]) -> str:
    highest = summary.get("highest_utility_task")
    task_id = getattr(highest, "task_id", None) if highest else None
    return "\n".join(
        [
            "Hermes task frontier summary",
            f"total_tasks={summary.get('total_tasks', 'UNKNOWN')}",
            f"ready_tasks={len(summary.get('ready_tasks', []))}",
            f"blocked_tasks={len(summary.get('blocked_tasks', []))}",
            f"highest_utility_task={task_id or 'NONE'}",
            f"next_operator_action={summary.get('next_operator_action', 'NEEDS_REVIEW')}",
            "authority=advisory_only",
        ]
    )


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
