"""Phase 65E: Executable cognition dashboard.

Compact advisory dashboard for executable cognition review. This module does
not mutate runtime repositories, run replay, run bots, approve executable
evidence, or promote truth.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from executable_review_queue import build_executable_review_queue
from executable_approval_gate import build_executable_approval_gate
from executable_blocker_registry import build_executable_blocker_registry
from executable_unlock_tracker import build_executable_unlock_tracker


OUTPUT_DIR = HERMES / "outputs" / "executable_dashboard"
EXECUTABLE_DASHBOARD_REL = "90_EXECUTABLE_DASHBOARD"

EXECUTABLE_DASHBOARD_DOCS: dict[str, str] = {
    "DASHBOARD_POLICY.md": """# Executable Dashboard Policy

The executable dashboard summarizes executable cognition for operator review.

- Advisory only.
- No runtime repository mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- Operator review is required before any downstream action.
""",
    "SUMMARY_MODEL.md": """# Executable Dashboard Summary Model

Dashboard fields:

- `review_queue_count`
- `gate_status`
- `blocker_count`
- `unlock_state`
- `top_blocker`
- `top_unlock_requirement`
- `executable_truth_state`

`executable_truth_state` remains `LOCKED` while any approval gate, blocker, or unlock tracker state is locked.
""",
    "REVIEW_FLOW.md": """# Executable Dashboard Review Flow

Review flow:

1. Inspect review queue pressure.
2. Inspect approval gate status.
3. Inspect active blocker registry.
4. Inspect unlock tracker requirements.
5. Operator decides next evidence review action.

The dashboard never approves execution and never promotes truth.
""",
}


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


def ensure_executable_dashboard_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / EXECUTABLE_DASHBOARD_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in EXECUTABLE_DASHBOARD_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _truth_state(gate_status: str, blocker_count: int, unlock_state: str) -> str:
    if gate_status == "BLOCKED" or blocker_count > 0 or unlock_state == "LOCKED":
        return "LOCKED"
    if unlock_state == "READY_FOR_REVIEW":
        return "READY_FOR_REVIEW"
    if unlock_state == "PARTIAL":
        return "PARTIAL"
    return "UNLOCKED"


def build_executable_dashboard(
    vault_dir: Path | None = None,
    queue_output_dir: Path | None = None,
    gate_output_dir: Path | None = None,
    blocker_output_dir: Path | None = None,
    unlock_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_dashboard_docs(vault_dir)

    review_queue = build_executable_review_queue(vault_dir=vault_dir, output_dir=queue_output_dir)
    approval_gate = build_executable_approval_gate(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        output_dir=gate_output_dir,
    )
    blocker_registry = build_executable_blocker_registry(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        output_dir=blocker_output_dir,
    )
    unlock_tracker = build_executable_unlock_tracker(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        blocker_output_dir=blocker_output_dir,
        output_dir=unlock_output_dir,
    )

    gate_status = str(approval_gate.get("gate_status", "BLOCKED"))
    blocker_count = int(blocker_registry.get("blocker_count", 0))
    unlock_state = str(unlock_tracker.get("unlock_state", "LOCKED"))
    executable_truth_state = _truth_state(gate_status, blocker_count, unlock_state)
    generated_at = _now_iso()

    result = {
        "status": "READY",
        "generated_at": generated_at,
        "review_queue_count": review_queue.get("queue_count", 0),
        "gate_status": gate_status,
        "blocker_count": blocker_count,
        "unlock_state": unlock_state,
        "top_blocker": blocker_registry.get("top_blocker", {}),
        "top_unlock_requirement": unlock_tracker.get("top_unlock_requirement", {}),
        "executable_truth_state": executable_truth_state,
        "operator_action": "Operator review required; keep executable truth locked until blockers and unlock requirements are cleared.",
        "policy_docs": docs,
        "outputs": {
            "executable_dashboard": str(out / "executable_dashboard.json"),
            "executable_dashboard_status": str(out / "executable_dashboard_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "review_queue_count": result["review_queue_count"],
        "gate_status": gate_status,
        "blocker_count": blocker_count,
        "unlock_state": unlock_state,
        "top_blocker": result["top_blocker"],
        "top_unlock_requirement": result["top_unlock_requirement"],
        "executable_truth_state": executable_truth_state,
        "operator_action": result["operator_action"],
        "safety": _safety(),
    }
    _write_json(out / "executable_dashboard.json", result)
    _write_json(out / "executable_dashboard_status.json", status)
    return result


def format_executable_dashboard_card(result: dict[str, Any]) -> str:
    top_blocker = result.get("top_blocker", {}) or {}
    top_unlock = result.get("top_unlock_requirement", {}) or {}
    return "\n".join([
        f"Executable Truth: {result.get('executable_truth_state', 'UNKNOWN')}",
        f"Review Queue: {result.get('review_queue_count', 0)}",
        f"Gate: {result.get('gate_status', 'UNKNOWN')}",
        f"Blockers: {result.get('blocker_count', 0)}",
        f"Unlock: {result.get('unlock_state', 'UNKNOWN')}",
        f"Top Blocker: {top_blocker.get('blocker_id', 'NONE')}",
        f"Top Requirement: {top_unlock.get('requirement_id', 'NONE')}",
        f"Action: {result.get('operator_action', 'operator review required')}",
    ])


if __name__ == "__main__":
    print(json.dumps(build_executable_dashboard(), indent=2))
