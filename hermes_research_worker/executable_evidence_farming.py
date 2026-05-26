"""Phase 66A: Executable evidence farming observatory.

Research-only observatory for executable truth evidence farming progress. This
module does not mutate runtime repositories, run replay, run bots, approve
executable evidence, promote truth, or automatically unlock blockers.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from executable_operator_review import build_executable_operator_review


OUTPUT_DIR = HERMES / "outputs" / "executable_evidence_farming"
EVIDENCE_FARMING_REL = "92_EXECUTABLE_EVIDENCE_FARMING"

FARMING_STATES = {"SEEDING", "GROWING", "PARTIAL", "READY_FOR_REVIEW"}
TARGET_ORDER = [
    "EXECUTABLE_PNL_DISCOVERY",
    "RUNTIME_TRUTH_DISCOVERY",
    "PATH_JOIN_PROGRESS",
    "MOS_DISCOVERY",
    "DUST_REDUCTION",
]

EXECUTABLE_FARMING_DOCS: dict[str, str] = {
    "EVIDENCE_FARMING_POLICY.md": """# Executable Evidence Farming Policy

Executable evidence farming tracks research-only progress toward executable truth review.

- Advisory only.
- No runtime repository mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- No automatic unlock.
- Operator review is required before any evidence can affect blockers.
""",
    "FARMING_PROGRESS_MODEL.md": """# Farming Progress Model

Tracked targets:

- `PATH_JOIN_PROGRESS`
- `MOS_DISCOVERY`
- `DUST_REDUCTION`
- `RUNTIME_TRUTH_DISCOVERY`
- `EXECUTABLE_PNL_DISCOVERY`

States:

- `SEEDING`: target exists but no accepted farming evidence is ready.
- `GROWING`: research-only evidence is being gathered.
- `PARTIAL`: evidence exists but cannot clear blockers.
- `READY_FOR_REVIEW`: operator may review evidence; no approval is implied.
""",
    "UNLOCK_TARGETS.md": """# Unlock Targets

Initial executable truth blockers map to farming targets:

- `EXECUTABLE_PNL_BLOCKED` -> `EXECUTABLE_PNL_DISCOVERY`
- `DUST_CLUSTER_77_CLOSES` -> `DUST_REDUCTION`
- `PATH_JOIN_0_77` -> `PATH_JOIN_PROGRESS`
- `MOS_UNKNOWN` -> `MOS_DISCOVERY`
- `RUNTIME_TRUTH_UNKNOWN` -> `RUNTIME_TRUTH_DISCOVERY`

Unlock target readiness does not approve execution and does not promote truth.
""",
}

DEFAULT_TARGETS: list[dict[str, Any]] = [
    {
        "target_id": "EXECUTABLE_PNL_DISCOVERY",
        "state": "SEEDING",
        "blocked_by": "EXECUTABLE_PNL_BLOCKED",
        "source": "PH65 blocker registry; PH65 operator review",
        "evidence_goal": "Identify operator-approved evidence path for non-N/A executable PnL.",
        "operator_action": "Operator must define scope before executable PnL evidence farming can advance.",
    },
    {
        "target_id": "RUNTIME_TRUTH_DISCOVERY",
        "state": "SEEDING",
        "blocked_by": "RUNTIME_TRUTH_UNKNOWN",
        "source": "PH65 blocker registry; runtime truth requirements",
        "evidence_goal": "Find read-only runtime-truth source candidates without runtime mutation.",
        "operator_action": "Operator must approve read-only source boundaries before review.",
    },
    {
        "target_id": "PATH_JOIN_PROGRESS",
        "state": "SEEDING",
        "blocked_by": "PATH_JOIN_0_77",
        "source": "EXECUTABLE_COGNITION_NOTIFICATIONS.md; executable unlock tracker",
        "evidence_goal": "Track evidence that path joins can become traceable and nonzero.",
        "operator_action": "Operator must review path lineage evidence before unlock review.",
    },
    {
        "target_id": "MOS_DISCOVERY",
        "state": "SEEDING",
        "blocked_by": "MOS_UNKNOWN",
        "source": "EXECUTABLE_OBSERVATORY.md; MOS progress",
        "evidence_goal": "Define MOS assumptions and minimum executable scope evidence.",
        "operator_action": "Operator must define MOS boundaries before farming can progress.",
    },
    {
        "target_id": "DUST_REDUCTION",
        "state": "SEEDING",
        "blocked_by": "DUST_CLUSTER_77_CLOSES",
        "source": "EXECUTABLE_COGNITION_NOTIFICATIONS.md; dust cluster findings",
        "evidence_goal": "Track evidence that dust/minimum-size rejection no longer blocks the target window.",
        "operator_action": "Operator must review dust evidence as blocker context only.",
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


def ensure_executable_farming_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / EVIDENCE_FARMING_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in EXECUTABLE_FARMING_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _sort_targets(targets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        targets,
        key=lambda target: (
            TARGET_ORDER.index(target["target_id"]) if target.get("target_id") in TARGET_ORDER else 999,
            str(target.get("target_id", "")),
        ),
    )


def _farming_state(targets: list[dict[str, Any]]) -> str:
    if any(target.get("state") == "READY_FOR_REVIEW" for target in targets):
        return "READY_FOR_REVIEW"
    if any(target.get("state") == "PARTIAL" for target in targets):
        return "PARTIAL"
    if any(target.get("state") == "GROWING" for target in targets):
        return "GROWING"
    return "SEEDING"


def build_executable_farming_observatory(
    vault_dir: Path | None = None,
    queue_output_dir: Path | None = None,
    gate_output_dir: Path | None = None,
    blocker_output_dir: Path | None = None,
    unlock_output_dir: Path | None = None,
    dashboard_output_dir: Path | None = None,
    review_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_farming_docs(vault_dir)
    review = build_executable_operator_review(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        blocker_output_dir=blocker_output_dir,
        unlock_output_dir=unlock_output_dir,
        dashboard_output_dir=dashboard_output_dir,
        output_dir=review_output_dir,
    )

    targets = _sort_targets([dict(target) for target in DEFAULT_TARGETS])
    unlock_candidates = [target for target in targets if target.get("state") == "READY_FOR_REVIEW"]
    farming_state = _farming_state(targets)
    top_target = targets[0] if targets else {}
    generated_at = _now_iso()

    result = {
        "status": "READY",
        "generated_at": generated_at,
        "farming_state": farming_state,
        "target_count": len(targets),
        "unlock_candidates": unlock_candidates,
        "unlock_candidate_count": len(unlock_candidates),
        "top_target": top_target,
        "operator_action": (
            "Operator review required; evidence farming remains research-only and cannot unlock, "
            "approve execution, or promote truth."
        ),
        "operator_default_decision": review.get("default_decision", "KEEP_BLOCKED"),
        "dashboard_state": review.get("dashboard_state", "LOCKED"),
        "targets": targets,
        "policy_docs": docs,
        "outputs": {
            "executable_evidence_farming": str(out / "executable_evidence_farming.json"),
            "executable_farming_status": str(out / "executable_farming_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "farming_state": farming_state,
        "target_count": len(targets),
        "unlock_candidate_count": len(unlock_candidates),
        "top_target": top_target,
        "operator_action": result["operator_action"],
        "operator_default_decision": result["operator_default_decision"],
        "dashboard_state": result["dashboard_state"],
        "safety": _safety(),
    }
    _write_json(out / "executable_evidence_farming.json", result)
    _write_json(out / "executable_farming_status.json", status)
    return result


def executable_farming_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "executable_farming_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "farming_state": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "generated_at": data.get("generated_at", ""),
        "farming_state": data.get("farming_state", "SEEDING"),
        "target_count": data.get("target_count", 0),
        "unlock_candidate_count": data.get("unlock_candidate_count", 0),
        "top_target": data.get("top_target", {}),
        "operator_action": data.get("operator_action", ""),
        "operator_default_decision": data.get("operator_default_decision", "KEEP_BLOCKED"),
        "dashboard_state": data.get("dashboard_state", "LOCKED"),
        "safety": data.get("safety", _safety()),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_executable_farming_observatory(), indent=2))
