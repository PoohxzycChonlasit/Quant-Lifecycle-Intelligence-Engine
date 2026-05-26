"""Phase 66E: Executable farming unlock pressure monitor.

Research-only pressure monitor for executable evidence farming. This module
does not mutate runtime repositories, run replay, run bots, approve executable
evidence, promote truth, or automatically unlock targets.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from executable_farming_dashboard import build_executable_farming_dashboard


OUTPUT_DIR = HERMES / "outputs" / "executable_unlock_pressure"
UNLOCK_PRESSURE_REL = "96_EXECUTABLE_UNLOCK_PRESSURE"

PRESSURE_STATES = {"LOW", "MEDIUM", "HIGH", "FRONTIER"}
PRESSURE_ORDER = [
    "EXECUTABLE_PNL_PRESSURE",
    "RUNTIME_TRUTH_PRESSURE",
    "PATH_JOIN_PRESSURE",
    "MOS_PRESSURE",
    "DUST_PRESSURE",
]

UNLOCK_PRESSURE_DOCS: dict[str, str] = {
    "PRESSURE_POLICY.md": """# Executable Unlock Pressure Policy

The unlock pressure monitor tracks research-only pressure across executable farming targets.

- Research layer only.
- No runtime repository mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- No automatic unlock.
- Operator review is required before pressure can affect target state.
""",
    "PRESSURE_MODEL.md": """# Unlock Pressure Model

Pressure states:

- `LOW`
- `MEDIUM`
- `HIGH`
- `FRONTIER`

Initial pressure is `LOW` while farming is `SEEDING`, unlock candidates are zero, and executable truth remains `LOCKED`.
""",
    "FRONTIER_RELATIONSHIP.md": """# Frontier Relationship

Unlock pressure can become `FRONTIER` only when evidence targets are ready for operator review.

Current pressure targets:

- `EXECUTABLE_PNL_PRESSURE`
- `PATH_JOIN_PRESSURE`
- `MOS_PRESSURE`
- `DUST_PRESSURE`
- `RUNTIME_TRUTH_PRESSURE`

Pressure does not approve execution, promote truth, or unlock blockers.
""",
}

PRESSURE_TARGETS: list[dict[str, str]] = [
    {
        "pressure_id": "EXECUTABLE_PNL_PRESSURE",
        "linked_target": "EXECUTABLE_PNL_DISCOVERY",
        "pressure_reason": "Executable PnL remains blocked and evidence farming is still seeding.",
    },
    {
        "pressure_id": "RUNTIME_TRUTH_PRESSURE",
        "linked_target": "RUNTIME_TRUTH_DISCOVERY",
        "pressure_reason": "Runtime truth source remains unknown and no review-ready evidence exists.",
    },
    {
        "pressure_id": "PATH_JOIN_PRESSURE",
        "linked_target": "PATH_JOIN_PROGRESS",
        "pressure_reason": "Path join progress remains seeded and non-reviewable.",
    },
    {
        "pressure_id": "MOS_PRESSURE",
        "linked_target": "MOS_DISCOVERY",
        "pressure_reason": "MOS discovery remains seeded and requires operator scope.",
    },
    {
        "pressure_id": "DUST_PRESSURE",
        "linked_target": "DUST_REDUCTION",
        "pressure_reason": "Dust reduction remains seeded and blocker-only.",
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


def ensure_executable_unlock_pressure_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / UNLOCK_PRESSURE_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in UNLOCK_PRESSURE_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _pressure_state(dashboard: dict[str, Any]) -> str:
    if int(dashboard.get("unlock_candidates", 0)) > 0 or int(dashboard.get("ready_count", 0)) > 0:
        return "FRONTIER"
    if int(dashboard.get("growing_count", 0)) > 0:
        return "MEDIUM"
    return "LOW"


def _pressure_targets(state: str, unlock_readiness: str) -> list[dict[str, Any]]:
    return [
        {
            "pressure_id": target["pressure_id"],
            "linked_target": target["linked_target"],
            "state": state,
            "unlock_readiness": unlock_readiness,
            "pressure_reason": target["pressure_reason"],
            "operator_action": "Operator review required; pressure is advisory only.",
        }
        for target in PRESSURE_TARGETS
    ]


def build_executable_unlock_pressure(
    vault_dir: Path | None = None,
    queue_output_dir: Path | None = None,
    gate_output_dir: Path | None = None,
    blocker_output_dir: Path | None = None,
    unlock_output_dir: Path | None = None,
    executable_dashboard_output_dir: Path | None = None,
    review_output_dir: Path | None = None,
    farming_output_dir: Path | None = None,
    registry_output_dir: Path | None = None,
    progress_output_dir: Path | None = None,
    farming_dashboard_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_unlock_pressure_docs(vault_dir)
    dashboard = build_executable_farming_dashboard(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        blocker_output_dir=blocker_output_dir,
        unlock_output_dir=unlock_output_dir,
        executable_dashboard_output_dir=executable_dashboard_output_dir,
        review_output_dir=review_output_dir,
        farming_output_dir=farming_output_dir,
        registry_output_dir=registry_output_dir,
        progress_output_dir=progress_output_dir,
        output_dir=farming_dashboard_output_dir,
    )

    state = _pressure_state(dashboard)
    unlock_readiness = dashboard.get("executable_truth_state", "LOCKED")
    pressure_targets = _pressure_targets(state, unlock_readiness)
    top_pressure_target = pressure_targets[0] if pressure_targets else {}
    generated_at = _now_iso()
    result = {
        "status": "READY",
        "generated_at": generated_at,
        "pressure_state": state,
        "target_count": len(pressure_targets),
        "frontier_count": sum(1 for target in pressure_targets if target.get("state") == "FRONTIER"),
        "top_pressure_target": top_pressure_target,
        "unlock_readiness": unlock_readiness,
        "operator_action": "Operator review required; unlock pressure is research-only and cannot unlock or approve execution.",
        "pressure_targets": pressure_targets,
        "policy_docs": docs,
        "outputs": {
            "executable_unlock_pressure": str(out / "executable_unlock_pressure.json"),
            "executable_unlock_pressure_status": str(out / "executable_unlock_pressure_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "pressure_state": state,
        "target_count": len(pressure_targets),
        "frontier_count": result["frontier_count"],
        "top_pressure_target": top_pressure_target,
        "unlock_readiness": unlock_readiness,
        "operator_action": result["operator_action"],
        "safety": _safety(),
    }
    _write_json(out / "executable_unlock_pressure.json", result)
    _write_json(out / "executable_unlock_pressure_status.json", status)
    return result


def executable_unlock_pressure_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "executable_unlock_pressure_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "pressure_state": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "generated_at": data.get("generated_at", ""),
        "pressure_state": data.get("pressure_state", "LOW"),
        "target_count": data.get("target_count", 0),
        "frontier_count": data.get("frontier_count", 0),
        "top_pressure_target": data.get("top_pressure_target", {}),
        "unlock_readiness": data.get("unlock_readiness", "LOCKED"),
        "operator_action": data.get("operator_action", ""),
        "safety": data.get("safety", _safety()),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_executable_unlock_pressure(), indent=2))
