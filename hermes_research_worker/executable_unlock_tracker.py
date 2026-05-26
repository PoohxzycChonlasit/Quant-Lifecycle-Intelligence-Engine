"""Phase 65D: Executable truth unlock tracker.

Advisory-only tracker for progress toward executable truth unlock. This module
does not mutate runtime repositories, run replay, run bots, approve executable
evidence, promote truth, or automatically unlock requirements.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from executable_blocker_registry import build_executable_blocker_registry


OUTPUT_DIR = HERMES / "outputs" / "executable_unlock_tracker"
UNLOCK_TRACKER_REL = "89_EXECUTABLE_UNLOCK"

UNLOCK_STATES = {"LOCKED", "PARTIAL", "READY_FOR_REVIEW", "UNLOCKED"}
STATE_WEIGHT = {"LOCKED": 4000, "PARTIAL": 3000, "READY_FOR_REVIEW": 2000, "UNLOCKED": 1000}
REQUIREMENT_ORDER = [
    "EXECUTABLE_TRUTH_PROGRESS",
    "PATH_JOIN_PROGRESS",
    "MOS_PROGRESS",
    "DUST_REDUCTION",
]

UNLOCK_TRACKER_DOCS: dict[str, str] = {
    "UNLOCK_POLICY.md": """# Executable Unlock Policy

The executable unlock tracker records progress toward executable truth review.

- Advisory only.
- No runtime repository mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- No automatic unlock.
- Operator review is required for every unlock decision.
""",
    "PROGRESS_MODEL.md": """# Executable Unlock Progress Model

Tracked progress classes:

- `PATH_JOIN_PROGRESS`
- `MOS_PROGRESS`
- `DUST_REDUCTION`
- `EXECUTABLE_TRUTH_PROGRESS`

States:

- `LOCKED`: active blocker prevents review readiness.
- `PARTIAL`: some advisory evidence exists, but blocker remains.
- `READY_FOR_REVIEW`: operator may review evidence; no approval is implied.
- `UNLOCKED`: operator explicitly accepted unlock criteria.
""",
    "UNLOCK_CRITERIA.md": """# Executable Unlock Criteria

Unlock requires operator action and accepted evidence.

- Path joins must be present and lineage-reviewed.
- MOS assumptions and executable scope must be defined.
- Dust/minimum-size rejection must not invalidate the evidence window.
- Runtime truth and executable PnL evidence must be accepted without replay or bot execution.

Meeting criteria permits review only. It does not approve execution or promote truth.
""",
}

UNLOCK_REQUIREMENTS: list[dict[str, Any]] = [
    {
        "requirement_id": "EXECUTABLE_TRUTH_PROGRESS",
        "progress_class": "EXECUTABLE_TRUTH_PROGRESS",
        "state": "LOCKED",
        "source": "EXECUTABLE_OBSERVATORY.md; executable blocker registry",
        "blocked_by": ["EXECUTABLE_PNL_BLOCKED", "RUNTIME_TRUTH_UNKNOWN"],
        "unlock_condition": "Operator accepts runtime truth and non-N/A executable PnL evidence.",
        "operator_action": "Operator must keep executable truth locked until runtime truth and executable PnL are reviewed.",
    },
    {
        "requirement_id": "PATH_JOIN_PROGRESS",
        "progress_class": "PATH_JOIN_PROGRESS",
        "state": "LOCKED",
        "source": "EXECUTABLE_COGNITION_NOTIFICATIONS.md; PATH_JOIN_PROGRESS",
        "blocked_by": ["PATH_JOIN_0_77"],
        "unlock_condition": "Operator accepts positive path joins with traceable executable lineage.",
        "operator_action": "Operator must review path joins before executable unlock can be considered.",
    },
    {
        "requirement_id": "MOS_PROGRESS",
        "progress_class": "MOS_PROGRESS",
        "state": "LOCKED",
        "source": "EXECUTABLE_COGNITION_NOTIFICATIONS.md; MOS_PROGRESS",
        "blocked_by": ["MOS_UNKNOWN"],
        "unlock_condition": "Operator defines MOS assumptions and minimum executable scope.",
        "operator_action": "Operator must define MOS boundaries before evidence can move to review.",
    },
    {
        "requirement_id": "DUST_REDUCTION",
        "progress_class": "DUST_REDUCTION",
        "state": "LOCKED",
        "source": "EXECUTABLE_COGNITION_NOTIFICATIONS.md; DUST_CLUSTER",
        "blocked_by": ["DUST_CLUSTER_77_CLOSES"],
        "unlock_condition": "Operator accepts that dust/minimum-size rejection no longer blocks the evidence window.",
        "operator_action": "Operator must review dust reduction evidence as blocker context only.",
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


def ensure_executable_unlock_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / UNLOCK_TRACKER_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in UNLOCK_TRACKER_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _sort_requirements(requirements: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        requirements,
        key=lambda item: (
            -STATE_WEIGHT.get(str(item.get("state", "LOCKED")).upper(), STATE_WEIGHT["LOCKED"]),
            REQUIREMENT_ORDER.index(item["requirement_id"])
            if item.get("requirement_id") in REQUIREMENT_ORDER
            else 999,
            str(item.get("requirement_id", "")),
        ),
    )


def _overall_unlock_state(requirements: list[dict[str, Any]], active_blockers: int) -> str:
    if active_blockers > 0 or any(item.get("state") == "LOCKED" for item in requirements):
        return "LOCKED"
    if any(item.get("state") == "PARTIAL" for item in requirements):
        return "PARTIAL"
    if any(item.get("state") == "READY_FOR_REVIEW" for item in requirements):
        return "READY_FOR_REVIEW"
    return "UNLOCKED"


def build_executable_unlock_tracker(
    vault_dir: Path | None = None,
    queue_output_dir: Path | None = None,
    gate_output_dir: Path | None = None,
    blocker_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_unlock_docs(vault_dir)
    blocker_registry = build_executable_blocker_registry(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        output_dir=blocker_output_dir,
    )

    active_blocker_ids = {
        item.get("blocker_id")
        for item in blocker_registry.get("blockers", [])
        if item.get("state") == "ACTIVE"
    }
    requirements = []
    for requirement in UNLOCK_REQUIREMENTS:
        item = dict(requirement)
        if any(blocker in active_blocker_ids for blocker in item.get("blocked_by", [])):
            item["state"] = "LOCKED"
        requirements.append(item)
    requirements = _sort_requirements(requirements)

    generated_at = _now_iso()
    top_requirement = requirements[0] if requirements else {}
    unlock_state = _overall_unlock_state(requirements, int(blocker_registry.get("active_count", 0)))
    result = {
        "status": "READY",
        "generated_at": generated_at,
        "unlock_state": unlock_state,
        "progress_count": len(requirements),
        "blocked_count": sum(1 for item in requirements if item.get("state") == "LOCKED"),
        "ready_for_review_count": sum(1 for item in requirements if item.get("state") == "READY_FOR_REVIEW"),
        "partial_count": sum(1 for item in requirements if item.get("state") == "PARTIAL"),
        "unlocked_count": sum(1 for item in requirements if item.get("state") == "UNLOCKED"),
        "top_unlock_requirement": top_requirement,
        "operator_action": (
            "Operator review required; unlock progress remains advisory and cannot approve execution "
            "or promote truth."
        ),
        "blocker_active_count": blocker_registry.get("active_count", 0),
        "approval_gate_status": blocker_registry.get("approval_gate_status", "BLOCKED"),
        "requirements": requirements,
        "policy_docs": docs,
        "outputs": {
            "executable_unlock_tracker": str(out / "executable_unlock_tracker.json"),
            "executable_unlock_status": str(out / "executable_unlock_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "unlock_state": unlock_state,
        "progress_count": result["progress_count"],
        "blocked_count": result["blocked_count"],
        "ready_for_review_count": result["ready_for_review_count"],
        "top_unlock_requirement": top_requirement,
        "operator_action": result["operator_action"],
        "blocker_active_count": result["blocker_active_count"],
        "approval_gate_status": result["approval_gate_status"],
        "safety": _safety(),
    }
    _write_json(out / "executable_unlock_tracker.json", result)
    _write_json(out / "executable_unlock_status.json", status)
    return result


def executable_unlock_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "executable_unlock_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "unlock_state": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "generated_at": data.get("generated_at", ""),
        "unlock_state": data.get("unlock_state", "LOCKED"),
        "progress_count": data.get("progress_count", 0),
        "blocked_count": data.get("blocked_count", 0),
        "ready_for_review_count": data.get("ready_for_review_count", 0),
        "top_unlock_requirement": data.get("top_unlock_requirement", {}),
        "operator_action": data.get("operator_action", ""),
        "blocker_active_count": data.get("blocker_active_count", 0),
        "approval_gate_status": data.get("approval_gate_status", "BLOCKED"),
        "safety": data.get("safety", _safety()),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_executable_unlock_tracker(), indent=2))
