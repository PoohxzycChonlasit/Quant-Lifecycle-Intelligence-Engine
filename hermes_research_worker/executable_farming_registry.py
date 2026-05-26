"""Phase 66B: Executable evidence farming target registry.

Persistent research-layer registry for executable evidence farming targets.
This module does not mutate runtime repositories, run replay, run bots,
approve executable evidence, promote truth, or automatically unlock targets.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from executable_evidence_farming import TARGET_ORDER, build_executable_farming_observatory


OUTPUT_DIR = HERMES / "outputs" / "executable_farming_registry"
FARMING_REGISTRY_REL = "93_EXECUTABLE_FARMING_REGISTRY"

TARGET_STATES = {"SEEDING", "GROWING", "PARTIAL", "READY_FOR_REVIEW", "UNLOCKED", "ARCHIVED"}
PRIORITY_WEIGHT = {"CRITICAL": 4000, "HIGH": 3000, "MEDIUM": 2000, "LOW": 1000}

FARMING_REGISTRY_DOCS: dict[str, str] = {
    "TARGET_REGISTRY_POLICY.md": """# Executable Farming Target Registry Policy

The target registry persists executable evidence farming targets for operator review.

- Research layer only.
- No runtime repository mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- No automatic unlock.
- Operator review is required for target lifecycle changes.
""",
    "TARGET_LIFECYCLE.md": """# Executable Farming Target Lifecycle

Allowed target states:

- `SEEDING`
- `GROWING`
- `PARTIAL`
- `READY_FOR_REVIEW`
- `UNLOCKED`
- `ARCHIVED`

Targets start in `SEEDING`. No lifecycle transition is automatic.
""",
    "UNLOCK_RELATIONSHIP.md": """# Unlock Relationship

Farming targets map to executable truth blockers and unlock requirements.

- `EXECUTABLE_PNL_DISCOVERY` relates to `EXECUTABLE_PNL_BLOCKED`.
- `PATH_JOIN_PROGRESS` relates to `PATH_JOIN_0_77`.
- `MOS_DISCOVERY` relates to `MOS_UNKNOWN`.
- `DUST_REDUCTION` relates to `DUST_CLUSTER_77_CLOSES`.
- `RUNTIME_TRUTH_DISCOVERY` relates to `RUNTIME_TRUTH_UNKNOWN`.

A target reaching review readiness does not approve execution and does not promote truth.
""",
}

TARGET_REGISTRY_DEFAULTS: dict[str, dict[str, str]] = {
    "EXECUTABLE_PNL_DISCOVERY": {
        "priority": "CRITICAL",
        "blocking_relation": "blocked_by: EXECUTABLE_PNL_BLOCKED",
        "unlock_condition": "Operator accepts scoped non-N/A executable PnL evidence.",
    },
    "RUNTIME_TRUTH_DISCOVERY": {
        "priority": "HIGH",
        "blocking_relation": "blocked_by: RUNTIME_TRUTH_UNKNOWN",
        "unlock_condition": "Operator accepts read-only runtime truth source boundaries.",
    },
    "PATH_JOIN_PROGRESS": {
        "priority": "HIGH",
        "blocking_relation": "blocked_by: PATH_JOIN_0_77",
        "unlock_condition": "Operator accepts positive path joins with traceable lineage.",
    },
    "MOS_DISCOVERY": {
        "priority": "HIGH",
        "blocking_relation": "blocked_by: MOS_UNKNOWN",
        "unlock_condition": "Operator defines MOS assumptions and minimum executable scope.",
    },
    "DUST_REDUCTION": {
        "priority": "MEDIUM",
        "blocking_relation": "blocked_by: DUST_CLUSTER_77_CLOSES",
        "unlock_condition": "Operator accepts dust/minimum-size rejection no longer blocks the evidence window.",
    },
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


def ensure_executable_farming_registry_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / FARMING_REGISTRY_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in FARMING_REGISTRY_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _sort_targets(targets: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        targets,
        key=lambda target: (
            -PRIORITY_WEIGHT.get(str(target.get("priority", "LOW")), PRIORITY_WEIGHT["LOW"]),
            TARGET_ORDER.index(target["target_id"]) if target.get("target_id") in TARGET_ORDER else 999,
            str(target.get("target_id", "")),
        ),
    )


def _registry_targets(farming: dict[str, Any]) -> list[dict[str, Any]]:
    targets: list[dict[str, Any]] = []
    for target in farming.get("targets", []):
        target_id = str(target.get("target_id", ""))
        defaults = TARGET_REGISTRY_DEFAULTS.get(target_id, {})
        targets.append({
            "target_id": target_id,
            "state": target.get("state", "SEEDING"),
            "priority": defaults.get("priority", "LOW"),
            "blocking_relation": defaults.get("blocking_relation", f"blocked_by: {target.get('blocked_by', 'UNKNOWN')}"),
            "unlock_condition": defaults.get("unlock_condition", target.get("evidence_goal", "")),
            "operator_action": target.get("operator_action", "Operator review required."),
            "source": target.get("source", ""),
        })
    return _sort_targets(targets)


def build_executable_farming_registry(
    vault_dir: Path | None = None,
    queue_output_dir: Path | None = None,
    gate_output_dir: Path | None = None,
    blocker_output_dir: Path | None = None,
    unlock_output_dir: Path | None = None,
    dashboard_output_dir: Path | None = None,
    review_output_dir: Path | None = None,
    farming_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_farming_registry_docs(vault_dir)
    farming = build_executable_farming_observatory(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        blocker_output_dir=blocker_output_dir,
        unlock_output_dir=unlock_output_dir,
        dashboard_output_dir=dashboard_output_dir,
        review_output_dir=review_output_dir,
        output_dir=farming_output_dir,
    )

    targets = _registry_targets(farming)
    top_target = targets[0] if targets else {}
    generated_at = _now_iso()
    result = {
        "status": "READY",
        "generated_at": generated_at,
        "target_count": len(targets),
        "top_target": top_target,
        "seeding_count": sum(1 for target in targets if target.get("state") == "SEEDING"),
        "growing_count": sum(1 for target in targets if target.get("state") == "GROWING"),
        "partial_count": sum(1 for target in targets if target.get("state") == "PARTIAL"),
        "ready_for_review_count": sum(1 for target in targets if target.get("state") == "READY_FOR_REVIEW"),
        "unlocked_count": sum(1 for target in targets if target.get("state") == "UNLOCKED"),
        "archived_count": sum(1 for target in targets if target.get("state") == "ARCHIVED"),
        "operator_action": "Operator review required; target registry is research-only and cannot unlock or approve execution.",
        "targets": targets,
        "policy_docs": docs,
        "outputs": {
            "executable_farming_registry": str(out / "executable_farming_registry.json"),
            "executable_farming_target_status": str(out / "executable_farming_target_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "target_count": result["target_count"],
        "top_target": top_target,
        "seeding_count": result["seeding_count"],
        "ready_for_review_count": result["ready_for_review_count"],
        "unlocked_count": result["unlocked_count"],
        "operator_action": result["operator_action"],
        "safety": _safety(),
    }
    _write_json(out / "executable_farming_registry.json", result)
    _write_json(out / "executable_farming_target_status.json", status)
    return result


def executable_farming_target_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "executable_farming_target_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "target_count": 0, "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "generated_at": data.get("generated_at", ""),
        "target_count": data.get("target_count", 0),
        "top_target": data.get("top_target", {}),
        "seeding_count": data.get("seeding_count", 0),
        "ready_for_review_count": data.get("ready_for_review_count", 0),
        "unlocked_count": data.get("unlocked_count", 0),
        "operator_action": data.get("operator_action", ""),
        "safety": data.get("safety", _safety()),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_executable_farming_registry(), indent=2))
