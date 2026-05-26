"""Phase 66D: Executable evidence farming dashboard.

Unified research-layer dashboard for executable evidence farming. This module
does not mutate runtime repositories, run replay, run bots, approve executable
evidence, promote truth, or automatically unlock targets.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from executable_dashboard import build_executable_dashboard
from executable_evidence_farming import build_executable_farming_observatory
from executable_farming_registry import build_executable_farming_registry
from executable_farming_progress import build_executable_farming_progress


OUTPUT_DIR = HERMES / "outputs" / "executable_farming_dashboard"
FARMING_DASHBOARD_REL = "95_EXECUTABLE_FARMING_DASHBOARD"

FARMING_DASHBOARD_DOCS: dict[str, str] = {
    "DASHBOARD_POLICY.md": """# Executable Farming Dashboard Policy

The executable farming dashboard summarizes research-only evidence farming status.

- Research layer only.
- No runtime repository mutation.
- No replay execution.
- No bot execution.
- No executable approval.
- No truth promotion.
- No automatic unlock.
- Operator review is required before any evidence can affect blockers.
""",
    "SUMMARY_MODEL.md": """# Executable Farming Dashboard Summary Model

Dashboard fields:

- `farming_state`
- `target_count`
- `seeding_count`
- `growing_count`
- `ready_count`
- `unlock_candidates`
- `top_target`
- `top_progress_target`
- `executable_truth_state`
- `operator_action`
""",
    "REVIEW_FLOW.md": """# Executable Farming Dashboard Review Flow

Review flow:

1. Inspect farming state.
2. Inspect target registry counts.
3. Inspect progress tracker counts.
4. Compare against executable truth state.
5. Operator decides the next research-only evidence action.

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
        "auto_unblocked": False,
        "auto_unlocked": False,
        "operator_required": True,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def ensure_executable_farming_dashboard_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / FARMING_DASHBOARD_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in FARMING_DASHBOARD_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def build_executable_farming_dashboard(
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
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    docs = ensure_executable_farming_dashboard_docs(vault_dir)

    executable_dashboard = build_executable_dashboard(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        blocker_output_dir=blocker_output_dir,
        unlock_output_dir=unlock_output_dir,
        output_dir=executable_dashboard_output_dir,
    )
    farming = build_executable_farming_observatory(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        blocker_output_dir=blocker_output_dir,
        unlock_output_dir=unlock_output_dir,
        dashboard_output_dir=executable_dashboard_output_dir,
        review_output_dir=review_output_dir,
        output_dir=farming_output_dir,
    )
    registry = build_executable_farming_registry(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        blocker_output_dir=blocker_output_dir,
        unlock_output_dir=unlock_output_dir,
        dashboard_output_dir=executable_dashboard_output_dir,
        review_output_dir=review_output_dir,
        farming_output_dir=farming_output_dir,
        output_dir=registry_output_dir,
    )
    progress = build_executable_farming_progress(
        vault_dir=vault_dir,
        queue_output_dir=queue_output_dir,
        gate_output_dir=gate_output_dir,
        blocker_output_dir=blocker_output_dir,
        unlock_output_dir=unlock_output_dir,
        dashboard_output_dir=executable_dashboard_output_dir,
        review_output_dir=review_output_dir,
        farming_output_dir=farming_output_dir,
        registry_output_dir=registry_output_dir,
        output_dir=progress_output_dir,
    )

    generated_at = _now_iso()
    result = {
        "status": "READY",
        "generated_at": generated_at,
        "farming_state": farming.get("farming_state", "SEEDING"),
        "target_count": registry.get("target_count", 0),
        "seeding_count": registry.get("seeding_count", 0),
        "growing_count": progress.get("growing_count", 0),
        "ready_count": progress.get("ready_count", 0),
        "unlock_candidates": farming.get("unlock_candidate_count", 0),
        "top_target": registry.get("top_target", {}),
        "top_progress_target": progress.get("top_progress_target", {}),
        "executable_truth_state": executable_dashboard.get("executable_truth_state", "LOCKED"),
        "operator_action": "Operator review required; farming dashboard is research-only and cannot unlock or approve execution.",
        "policy_docs": docs,
        "outputs": {
            "executable_farming_dashboard": str(out / "executable_farming_dashboard.json"),
            "executable_farming_dashboard_status": str(out / "executable_farming_dashboard_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "farming_state": result["farming_state"],
        "target_count": result["target_count"],
        "seeding_count": result["seeding_count"],
        "growing_count": result["growing_count"],
        "ready_count": result["ready_count"],
        "unlock_candidates": result["unlock_candidates"],
        "top_target": result["top_target"],
        "top_progress_target": result["top_progress_target"],
        "executable_truth_state": result["executable_truth_state"],
        "operator_action": result["operator_action"],
        "safety": _safety(),
    }
    _write_json(out / "executable_farming_dashboard.json", result)
    _write_json(out / "executable_farming_dashboard_status.json", status)
    return result


def format_executable_farming_dashboard_card(result: dict[str, Any]) -> str:
    top_target = result.get("top_target", {}) or {}
    top_progress = result.get("top_progress_target", {}) or {}
    return "\n".join([
        f"Farming State: {result.get('farming_state', 'UNKNOWN')}",
        f"Executable Truth: {result.get('executable_truth_state', 'UNKNOWN')}",
        f"Targets: {result.get('target_count', 0)}",
        f"Seeding: {result.get('seeding_count', 0)}",
        f"Growing: {result.get('growing_count', 0)}",
        f"Ready: {result.get('ready_count', 0)}",
        f"Unlock Candidates: {result.get('unlock_candidates', 0)}",
        f"Top Target: {top_target.get('target_id', 'NONE')}",
        f"Top Progress: {top_progress.get('progress_id', 'NONE')}",
        f"Action: {result.get('operator_action', 'operator review required')}",
    ])


if __name__ == "__main__":
    print(json.dumps(build_executable_farming_dashboard(), indent=2))
