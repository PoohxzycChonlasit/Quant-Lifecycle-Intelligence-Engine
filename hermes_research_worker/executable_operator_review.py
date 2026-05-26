"""Phase 65F: Executable operator review workflow.

Advisory-only workflow for executable dashboard decisions. This module creates
operator review guidance only; it does not mutate runtime repositories, run
replay, run bots, approve executable evidence, promote truth, or unlock items.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from executable_dashboard import build_executable_dashboard


OUTPUT_DIR = HERMES / "outputs" / "executable_operator_review"
OPERATOR_REVIEW_REL = "91_EXECUTABLE_OPERATOR_REVIEW"

DECISION_OPTIONS = ["KEEP_BLOCKED", "NEEDS_MORE_EVIDENCE", "READY_FOR_FUTURE_REVIEW"]

EXECUTABLE_OPERATOR_REVIEW_DOCS: dict[str, str] = {
    "OPERATOR_REVIEW_POLICY.md": """# Executable Operator Review Policy

Executable operator review records advisory decisions from the executable dashboard.

- Default decision is `KEEP_BLOCKED`.
- `EXECUTABLE_PNL_BLOCKED` cannot be approved.
- A `LOCKED` dashboard cannot move to ready.
- Review creates advisory decisions only.
- No runtime mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- No automatic unlock.
""",
    "REVIEW_DECISION_MODEL.md": """# Executable Review Decision Model

Allowed review decisions:

- `KEEP_BLOCKED`
- `NEEDS_MORE_EVIDENCE`
- `READY_FOR_FUTURE_REVIEW`

`READY_FOR_FUTURE_REVIEW` is unavailable while executable truth is `LOCKED`.
The decision model does not approve execution or promote truth.
""",
    "EXECUTABLE_REVIEW_TEMPLATE.md": """# Executable Review Template

review_id:
dashboard_state:
default_decision:
reviewable_items:
blocked_items:
operator_notes:
next_action:

Safety:

- No runtime mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- No automatic unlock.
""",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety_state() -> dict[str, bool]:
    return {
        "advisory_only": True,
        "runtime_mutated": False,
        "runtime_repo_modified": False,
        "replay_executed": False,
        "bot_run": False,
        "truth_promoted": False,
        "executable_approved": False,
        "auto_resolved": False,
        "auto_unblocked": False,
        "auto_unlocked": False,
        "operator_required": True,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def ensure_executable_operator_review_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / OPERATOR_REVIEW_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in EXECUTABLE_OPERATOR_REVIEW_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _review_items(dashboard: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    dashboard_state = str(dashboard.get("executable_truth_state", "LOCKED"))
    top_blocker = dashboard.get("top_blocker", {}) or {}
    top_unlock = dashboard.get("top_unlock_requirement", {}) or {}

    blocked_items: list[dict[str, Any]] = []
    reviewable_items: list[dict[str, Any]] = []
    if top_blocker:
        blocked_items.append({
            "item_id": top_blocker.get("blocker_id", "UNKNOWN_BLOCKER"),
            "item_type": "BLOCKER",
            "decision": "KEEP_BLOCKED",
            "reason": "Top blocker remains active; executable approval is forbidden.",
            "executable_approved": False,
            "operator_required": True,
        })
    if top_unlock:
        reviewable_items.append({
            "item_id": top_unlock.get("requirement_id", "UNKNOWN_REQUIREMENT"),
            "item_type": "UNLOCK_REQUIREMENT",
            "decision": "KEEP_BLOCKED" if dashboard_state == "LOCKED" else "NEEDS_MORE_EVIDENCE",
            "reason": "Locked dashboard cannot move to ready; more evidence is required.",
            "executable_approved": False,
            "operator_required": True,
        })
    reviewable_items = blocked_items + reviewable_items
    return reviewable_items, blocked_items


def build_executable_operator_review(
    vault_dir: Path | None = None,
    queue_output_dir: Path | None = None,
    gate_output_dir: Path | None = None,
    blocker_output_dir: Path | None = None,
    unlock_output_dir: Path | None = None,
    dashboard_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_operator_review_docs(vault_dir)
    dashboard = build_executable_dashboard(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        blocker_output_dir=blocker_output_dir,
        unlock_output_dir=unlock_output_dir,
        output_dir=dashboard_output_dir,
    )

    dashboard_state = str(dashboard.get("executable_truth_state", "LOCKED"))
    default_decision = "KEEP_BLOCKED" if dashboard_state == "LOCKED" else "NEEDS_MORE_EVIDENCE"
    reviewable_items, blocked_items = _review_items(dashboard)
    ready_for_future_review_count = sum(1 for item in reviewable_items if item.get("decision") == "READY_FOR_FUTURE_REVIEW")
    generated_at = _now_iso()

    result = {
        "review_status": "READY",
        "generated_at": generated_at,
        "dashboard_state": dashboard_state,
        "default_decision": default_decision,
        "decision_options": DECISION_OPTIONS,
        "reviewable_items": reviewable_items,
        "blocked_items": blocked_items,
        "reviewable_count": len(reviewable_items),
        "blocked_count": len(blocked_items),
        "ready_for_future_review_count": ready_for_future_review_count,
        "operator_action": (
            "Operator review required; keep executable cognition blocked until evidence removes blockers. "
            "No review decision approves execution."
        ),
        "policy_docs": docs,
        "outputs": {
            "executable_operator_review": str(out / "executable_operator_review.json"),
            "executable_operator_review_status": str(out / "executable_operator_review_status.json"),
        },
        "safety_state": _safety_state(),
    }
    status = {
        "review_status": "READY",
        "generated_at": generated_at,
        "dashboard_state": dashboard_state,
        "default_decision": default_decision,
        "reviewable_count": len(reviewable_items),
        "blocked_count": len(blocked_items),
        "ready_for_future_review_count": ready_for_future_review_count,
        "operator_action": result["operator_action"],
        "safety_state": _safety_state(),
    }
    _write_json(out / "executable_operator_review.json", result)
    _write_json(out / "executable_operator_review_status.json", status)
    return result


def executable_operator_review_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "executable_operator_review_status.json"
    if not path.exists():
        return {"review_status": "NOT_RUN", "default_decision": "KEEP_BLOCKED", "vault_mutated": False}
    data = _load_json(path)
    return {
        "review_status": data.get("review_status", "READY"),
        "generated_at": data.get("generated_at", ""),
        "dashboard_state": data.get("dashboard_state", "LOCKED"),
        "default_decision": data.get("default_decision", "KEEP_BLOCKED"),
        "reviewable_count": data.get("reviewable_count", 0),
        "blocked_count": data.get("blocked_count", 0),
        "ready_for_future_review_count": data.get("ready_for_future_review_count", 0),
        "operator_action": data.get("operator_action", ""),
        "safety_state": data.get("safety_state", _safety_state()),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_executable_operator_review(), indent=2))
