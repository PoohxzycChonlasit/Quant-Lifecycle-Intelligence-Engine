"""Phase 65A: Executable cognition review queue.

Advisory-only queue for executable cognition notifications. This module does
not read or mutate runtime repositories, run replay, run bots, approve
executable evidence, promote truth, or resolve contradictions.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


OUTPUT_DIR = HERMES / "outputs" / "executable_review_queue"
REVIEW_QUEUE_REL = "86_EXECUTABLE_REVIEW_QUEUE"

PRIORITY_WEIGHT = {
    "CRITICAL": 4000,
    "HIGH": 3000,
    "MEDIUM": 2000,
    "LOW": 1000,
}

REVIEW_QUEUE_DOCS: dict[str, str] = {
    "REVIEW_QUEUE_POLICY.md": """# Executable Review Queue Policy

The executable review queue prioritizes executable cognition notifications for operator review.

- Advisory only.
- No runtime repository mutation.
- No replay execution.
- No bot execution.
- No truth promotion.
- No executable approval.
- No automatic resolution.
- Operator review is required for every item.
""",
    "PRIORITY_MODEL.md": """# Executable Review Queue Priority Model

Priority order:

CRITICAL > HIGH > MEDIUM > LOW.

Default queue pressure:

- BLOCKER items rank highest when they could prevent false executable approval.
- PATH_JOIN and MOS blockers rank HIGH when executable truth cannot be established.
- DUST items rank MEDIUM unless they imply false approval risk.
- FRONTIER items rank MEDIUM or LOW unless they become unlocks.
- UNLOCK items are advisory progress only and never approve execution.
""",
    "OPERATOR_TEMPLATE.md": """# Executable Review Operator Template

item_id:
queue_class:
priority:
sources_checked:
operator_notes:
decision:
next_action:

Safety:

- No runtime mutation.
- No replay execution.
- No bot execution.
- No truth promotion.
- No executable approval.
- Operator required.
""",
}

DEFAULT_QUEUE_ITEMS: list[dict[str, Any]] = [
    {
        "item_id": "EXECUTABLE_PNL_BLOCKED",
        "queue_class": "BLOCKER",
        "priority": "CRITICAL",
        "priority_reason": "executable_pnl is blocked; prevents false executable approval.",
        "notification_class": "BLOCKER_ALERT",
        "operator_action": "Keep executable PnL blocked until MOS/executable realism scope is approved.",
    },
    {
        "item_id": "RUNTIME_TRUTH_UNKNOWN",
        "queue_class": "BLOCKER",
        "priority": "HIGH",
        "priority_reason": "runtime truth remains unknown for SESSION_EDGE intake fields.",
        "notification_class": "BLOCKER_ALERT",
        "operator_action": "Require source-window runtime truth evidence before promotion.",
    },
    {
        "item_id": "PATH_JOIN_0_77",
        "queue_class": "PATH_JOIN",
        "priority": "HIGH",
        "priority_reason": "direct path joins remain at 0/77; executable lineage is blocked.",
        "notification_class": "PATH_JOIN_PROGRESS",
        "operator_action": "Review path join evidence as blocker context only.",
    },
    {
        "item_id": "MOS_UNKNOWN",
        "queue_class": "MOS",
        "priority": "HIGH",
        "priority_reason": "MOS authority and executable minimum scope are unknown.",
        "notification_class": "MOS_PROGRESS",
        "operator_action": "Define MOS assumptions before any executable PnL probe.",
    },
    {
        "item_id": "DUST_CLUSTER_77_CLOSES",
        "queue_class": "DUST",
        "priority": "MEDIUM",
        "priority_reason": "77 closes remain simulation-only dust context.",
        "notification_class": "DUST_CLUSTER",
        "operator_action": "Treat dust cluster as signal-only evidence; do not approve executable PnL.",
    },
    {
        "item_id": "EXECUTABLE_TRUTH_FRONTIER",
        "queue_class": "FRONTIER",
        "priority": "MEDIUM",
        "priority_reason": "executable truth frontier exists but remains blocked by MOS/path/runtime truth.",
        "notification_class": "EXECUTABLE_FRONTIER",
        "operator_action": "Track frontier progress without approval or truth promotion.",
    },
]


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "advisory_only": True,
        "runtime_mutated": False,
        "runtime_repo_modified": False,
        "replay_executed": False,
        "bot_run": False,
        "truth_promoted": False,
        "executable_approved": False,
        "auto_resolved": False,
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


def ensure_executable_review_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / REVIEW_QUEUE_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in REVIEW_QUEUE_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _sorted_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        items,
        key=lambda item: (
            -PRIORITY_WEIGHT.get(str(item.get("priority", "LOW")).upper(), PRIORITY_WEIGHT["LOW"]),
            str(item.get("item_id", "")),
        ),
    )


def build_executable_review_queue(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_review_docs(vault_dir)
    items = _sorted_items([dict(item) for item in DEFAULT_QUEUE_ITEMS])
    top = items[0] if items else {}
    generated_at = _now_iso()

    result = {
        "status": "READY",
        "generated_at": generated_at,
        "queue_count": len(items),
        "top_priority": top,
        "priority_reason": top.get("priority_reason", ""),
        "blocked_count": sum(1 for item in items if item.get("queue_class") == "BLOCKER"),
        "unlock_count": sum(1 for item in items if item.get("queue_class") == "UNLOCK"),
        "frontier_count": sum(1 for item in items if item.get("queue_class") == "FRONTIER"),
        "dust_count": sum(1 for item in items if item.get("queue_class") == "DUST"),
        "mos_count": sum(1 for item in items if item.get("queue_class") == "MOS"),
        "path_join_count": sum(1 for item in items if item.get("queue_class") == "PATH_JOIN"),
        "items": items,
        "policy_docs": docs,
        "outputs": {
            "executable_review_queue": str(out / "executable_review_queue.json"),
            "executable_review_status": str(out / "executable_review_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "queue_count": result["queue_count"],
        "top_priority": top,
        "priority_reason": result["priority_reason"],
        "blocked_count": result["blocked_count"],
        "unlock_count": result["unlock_count"],
        "frontier_count": result["frontier_count"],
        "safety": _safety(),
    }
    _write_json(out / "executable_review_queue.json", result)
    _write_json(out / "executable_review_status.json", status)
    return result


def executable_review_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "executable_review_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "queue_count": 0, "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "generated_at": data.get("generated_at", ""),
        "queue_count": data.get("queue_count", 0),
        "top_priority": data.get("top_priority", {}),
        "priority_reason": data.get("priority_reason", ""),
        "blocked_count": data.get("blocked_count", 0),
        "unlock_count": data.get("unlock_count", 0),
        "frontier_count": data.get("frontier_count", 0),
        "safety": data.get("safety", _safety()),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_executable_review_queue(), indent=2))
