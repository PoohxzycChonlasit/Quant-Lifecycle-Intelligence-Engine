"""Phase 66C: Executable farming progress tracker.

Research-layer progress tracker for executable evidence farming targets. This
module does not mutate runtime repositories, run replay, run bots, approve
executable evidence, promote truth, or automatically unlock targets.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from executable_farming_registry import build_executable_farming_registry


OUTPUT_DIR = HERMES / "outputs" / "executable_farming_progress"
FARMING_PROGRESS_REL = "94_EXECUTABLE_FARMING_PROGRESS"

PROGRESS_STATES = {"SEEDING", "GROWING", "PARTIAL", "READY_FOR_REVIEW", "UNLOCKED"}
PROGRESS_ORDER = [
    "EXECUTABLE_PNL_PROGRESS",
    "RUNTIME_TRUTH_PROGRESS",
    "PATH_JOIN_PROGRESS",
    "MOS_PROGRESS",
    "DUST_PROGRESS",
]

TARGET_TO_PROGRESS = {
    "EXECUTABLE_PNL_DISCOVERY": "EXECUTABLE_PNL_PROGRESS",
    "RUNTIME_TRUTH_DISCOVERY": "RUNTIME_TRUTH_PROGRESS",
    "PATH_JOIN_PROGRESS": "PATH_JOIN_PROGRESS",
    "MOS_DISCOVERY": "MOS_PROGRESS",
    "DUST_REDUCTION": "DUST_PROGRESS",
}

FARMING_PROGRESS_DOCS: dict[str, str] = {
    "PROGRESS_POLICY.md": """# Executable Farming Progress Policy

The farming progress tracker summarizes research-only progress toward executable evidence readiness.

- Advisory only.
- No runtime repository mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- No automatic unlock.
- Operator review is required before progress can affect blockers.
""",
    "TARGET_PROGRESS_MODEL.md": """# Target Progress Model

Tracked progress targets:

- `EXECUTABLE_PNL_PROGRESS`
- `PATH_JOIN_PROGRESS`
- `MOS_PROGRESS`
- `DUST_PROGRESS`
- `RUNTIME_TRUTH_PROGRESS`

States:

- `SEEDING`
- `GROWING`
- `PARTIAL`
- `READY_FOR_REVIEW`
- `UNLOCKED`
""",
    "UNLOCK_PROGRESS_RULES.md": """# Unlock Progress Rules

Progress is not unlock authority.

- `SEEDING` means evidence work is only initialized.
- `GROWING` and `PARTIAL` remain blocker context.
- `READY_FOR_REVIEW` requires operator review before any blocker decision.
- `UNLOCKED` can only be set by governed operator workflow.

No progress state approves execution or promotes truth.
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


def ensure_executable_farming_progress_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / FARMING_PROGRESS_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in FARMING_PROGRESS_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _overall_progress_state(progress_targets: list[dict[str, Any]]) -> str:
    if any(target.get("state") == "UNLOCKED" for target in progress_targets):
        return "UNLOCKED"
    if any(target.get("state") == "READY_FOR_REVIEW" for target in progress_targets):
        return "READY_FOR_REVIEW"
    if any(target.get("state") == "PARTIAL" for target in progress_targets):
        return "PARTIAL"
    if any(target.get("state") == "GROWING" for target in progress_targets):
        return "GROWING"
    return "SEEDING"


def _sort_progress(progress_targets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        progress_targets,
        key=lambda target: (
            PROGRESS_ORDER.index(target["progress_id"]) if target.get("progress_id") in PROGRESS_ORDER else 999,
            str(target.get("progress_id", "")),
        ),
    )


def _progress_targets(registry: dict[str, Any]) -> list[dict[str, Any]]:
    progress_targets: list[dict[str, Any]] = []
    for target in registry.get("targets", []):
        linked_target_id = str(target.get("target_id", ""))
        progress_id = TARGET_TO_PROGRESS.get(linked_target_id, linked_target_id)
        state = str(target.get("state", "SEEDING"))
        if state == "ARCHIVED":
            state = "SEEDING"
        progress_targets.append({
            "progress_id": progress_id,
            "linked_target_id": linked_target_id,
            "state": state,
            "priority": target.get("priority", "LOW"),
            "unlock_progress_rule": target.get("unlock_condition", ""),
            "operator_action": target.get("operator_action", "Operator review required."),
        })
    return _sort_progress(progress_targets)


def build_executable_farming_progress(
    vault_dir: Path | None = None,
    queue_output_dir: Path | None = None,
    gate_output_dir: Path | None = None,
    blocker_output_dir: Path | None = None,
    unlock_output_dir: Path | None = None,
    dashboard_output_dir: Path | None = None,
    review_output_dir: Path | None = None,
    farming_output_dir: Path | None = None,
    registry_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_farming_progress_docs(vault_dir)
    registry = build_executable_farming_registry(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        blocker_output_dir=blocker_output_dir,
        unlock_output_dir=unlock_output_dir,
        dashboard_output_dir=dashboard_output_dir,
        review_output_dir=review_output_dir,
        farming_output_dir=farming_output_dir,
        output_dir=registry_output_dir,
    )

    progress_targets = _progress_targets(registry)
    top_progress_target = progress_targets[0] if progress_targets else {}
    progress_state = _overall_progress_state(progress_targets)
    generated_at = _now_iso()
    result = {
        "status": "READY",
        "generated_at": generated_at,
        "progress_state": progress_state,
        "target_count": len(progress_targets),
        "growing_count": sum(1 for target in progress_targets if target.get("state") == "GROWING"),
        "ready_count": sum(1 for target in progress_targets if target.get("state") == "READY_FOR_REVIEW"),
        "partial_count": sum(1 for target in progress_targets if target.get("state") == "PARTIAL"),
        "unlocked_count": sum(1 for target in progress_targets if target.get("state") == "UNLOCKED"),
        "top_progress_target": top_progress_target,
        "operator_action": "Operator review required; progress tracking cannot unlock targets or approve execution.",
        "progress_targets": progress_targets,
        "policy_docs": docs,
        "outputs": {
            "executable_farming_progress": str(out / "executable_farming_progress.json"),
            "executable_farming_progress_status": str(out / "executable_farming_progress_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "progress_state": progress_state,
        "target_count": result["target_count"],
        "growing_count": result["growing_count"],
        "ready_count": result["ready_count"],
        "top_progress_target": top_progress_target,
        "operator_action": result["operator_action"],
        "safety": _safety(),
    }
    _write_json(out / "executable_farming_progress.json", result)
    _write_json(out / "executable_farming_progress_status.json", status)
    return result


def executable_farming_progress_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "executable_farming_progress_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "progress_state": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "generated_at": data.get("generated_at", ""),
        "progress_state": data.get("progress_state", "SEEDING"),
        "target_count": data.get("target_count", 0),
        "growing_count": data.get("growing_count", 0),
        "ready_count": data.get("ready_count", 0),
        "top_progress_target": data.get("top_progress_target", {}),
        "operator_action": data.get("operator_action", ""),
        "safety": data.get("safety", _safety()),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_executable_farming_progress(), indent=2))
