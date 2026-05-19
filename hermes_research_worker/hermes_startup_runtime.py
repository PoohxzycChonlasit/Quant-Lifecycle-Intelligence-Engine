"""
Governed semi-autonomous startup runner for Hermes.

This runner performs local health checks and optional scoped dashboard refreshes.
It does not create autonomous loops, execute replay, mutate runtime files, or
perform trading actions.
"""

from __future__ import annotations

import datetime

from hermes_compact_state import update_research_state_summary, update_skill_audit_summary, update_task_queue_summary
from hermes_ollama import ollama_status
from hermes_paths import COMPACT_STATE_FILE, canonical_paths, expected_startup_files
from hermes_research_state import run_research_state
from hermes_runtime_config import load_runtime_config, scoped_retrieval_policy
from hermes_skill_audit import run_skill_usage_audit
from hermes_task_queue import run_task_queue
from hermes_telegram import send_telegram_notification, telegram_status
from hermes_notifications import build_startup_summary_message


def build_startup_plan() -> dict[str, object]:
    return {
        "mode": "governed_semi_autonomous",
        "allowed_steps": [
            "startup_checks",
            "compact_state_load",
            "ollama_health_check",
            "qwen_model_check",
            "telegram_notification_check",
            "research_state_refresh_when_requested",
            "task_queue_refresh_when_requested",
            "skill_audit_refresh_when_requested",
            "session_handoff_draft_when_requested",
        ],
        "runtime_repo_in_scope": False,
        "autonomous_trading_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_vault_rewriting_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "autonomous_research_loop_enabled": False,
    }


def _path_status() -> dict[str, str]:
    results: dict[str, str] = {}
    for name, path in canonical_paths().items():
        results[name] = "OK" if path.exists() else "MISSING"
    for path in expected_startup_files():
        results[f"startup:{path.name}"] = "OK" if path.exists() else "MISSING"
    return results


def run_governed_startup(
    *,
    refresh_dashboards: bool = False,
    notify: bool = False,
    model_probe: bool = False,
) -> dict[str, object]:
    """Run governed startup checks and optional scoped dashboard refreshes."""

    config = load_runtime_config()
    result: dict[str, object] = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "plan": build_startup_plan(),
        "runtime_config": config.as_safe_dict(),
        "retrieval_policy": scoped_retrieval_policy(config),
        "paths": _path_status(),
        "compact_state_loaded": COMPACT_STATE_FILE.exists(),
        "ollama": ollama_status(run_probe=model_probe, config=config),
        "telegram": telegram_status(),
        "refresh_dashboards": refresh_dashboards,
        "refreshed": [],
        "safety": {
            "runtime_behavior_changed": False,
            "live_behavior_changed": False,
            "trading_runtime_modified": False,
            "replay_logic_modified": False,
            "runtime_repo_modified": False,
            "autonomous_trading_enabled": False,
            "autonomous_vault_rewriting_enabled": False,
            "autonomous_replay_execution_enabled": False,
        },
    }

    if refresh_dashboards:
        research_state = run_research_state(write_outputs=True)
        update_research_state_summary(research_state)
        task_queue = run_task_queue(write_outputs=True)
        update_task_queue_summary(task_queue)
        skill_audit = run_skill_usage_audit(write_outputs=True)
        update_skill_audit_summary(skill_audit)
        result["refreshed"] = ["research_state", "task_queue", "skill_audit", "compact_state_summaries"]

    if notify:
        message = build_startup_summary_message(result)
        result["telegram_notification"] = send_telegram_notification(message)

    return result
