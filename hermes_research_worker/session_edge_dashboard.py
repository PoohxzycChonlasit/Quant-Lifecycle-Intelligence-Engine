"""Phase 63I: Unified SESSION_EDGE review dashboard.

Dashboard-only aggregation for the SESSION_EDGE contradiction review. No runtime
reads, replay execution, contradiction resolution, or truth promotion.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from contradiction_governance_router import build_contradiction_governance_status
from session_edge_evidence_collector_plan import build_session_edge_collector_plan
from session_edge_evidence_intake import build_session_edge_intake_schema
from session_edge_review_plan import TARGET_CONTRADICTION_ID, build_session_edge_review_plan


DASHBOARD_REL = "85_SESSION_EDGE_DASHBOARD"
OUTPUT_DIR = HERMES / "outputs" / "session_edge_dashboard"
STATUS_FILE = "session_edge_dashboard_status.json"
DASHBOARD_FILE = "session_edge_dashboard.json"

DASHBOARD_DOCS: dict[str, str] = {
    "DASHBOARD_POLICY.md": """# Session Edge Dashboard Policy

The session edge dashboard aggregates review-plan, collector-plan, intake-schema, and contradiction governance status.

- Dashboard only.
- No runtime reads.
- No replay execution.
- No contradiction resolution.
- No truth promotion.
""",
    "REVIEW_FLOW.md": """# Session Edge Review Flow

1. Keep CM-20260525-CA5703 in REVIEWING.
2. Use the review plan to define evidence requirements.
3. Use the collector plan to define metrics.
4. Use the intake schema to normalize future evidence.
5. Operator decides any future resolution only after evidence review.
""",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "dashboard_only": True,
        "runtime_read": False,
        "runtime_modified": False,
        "runtime_repo_mutated": False,
        "replay_executed": False,
        "contradiction_resolved": False,
        "truth_promoted": False,
        "trading_modified": False,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False), encoding="utf-8")


def ensure_dashboard_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / DASHBOARD_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in DASHBOARD_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def build_session_edge_dashboard(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
    review_output_dir: Path | None = None,
    collector_output_dir: Path | None = None,
    intake_output_dir: Path | None = None,
) -> dict[str, Any]:
    vault = vault_dir or OBSIDIAN_VAULT
    out = output_dir or OUTPUT_DIR
    docs = ensure_dashboard_docs(vault)

    review = build_session_edge_review_plan(vault_dir=vault, output_dir=review_output_dir)
    collector = build_session_edge_collector_plan(vault_dir=vault, output_dir=collector_output_dir)
    intake = build_session_edge_intake_schema(vault_dir=vault, output_dir=intake_output_dir)
    governance = build_contradiction_governance_status(vault_dir=vault)

    generated_at = _now_iso()
    result = {
        "status": "READY",
        "generated_at": generated_at,
        "contradiction_id": TARGET_CONTRADICTION_ID,
        "contradiction_state": review.get("contradiction_state", "UNKNOWN"),
        "evidence_requirement_count": len(review.get("evidence_requirements", [])),
        "collector_metric_count": collector.get("metric_count", 0),
        "intake_field_count": intake.get("field_count", 0),
        "resolution_allowed": bool(review.get("resolution_allowed", False)),
        "recommended_next_action": review.get("recommended_next_action", ""),
        "governance_pressure": governance.get("governance_pressure", "UNKNOWN"),
        "review_status": review.get("contradiction_state", "UNKNOWN"),
        "operator_action": (
            "Collect session-edge evidence and keep contradiction under operator review; "
            "do not resolve automatically."
        ),
        "policy_docs": docs,
        "outputs": {
            "session_edge_dashboard": str(out / DASHBOARD_FILE),
            "session_edge_dashboard_status": str(out / STATUS_FILE),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "contradiction_id": TARGET_CONTRADICTION_ID,
        "contradiction_state": result["contradiction_state"],
        "evidence_requirement_count": result["evidence_requirement_count"],
        "collector_metric_count": result["collector_metric_count"],
        "intake_field_count": result["intake_field_count"],
        "resolution_allowed": result["resolution_allowed"],
        "recommended_next_action": result["recommended_next_action"],
        "governance_pressure": result["governance_pressure"],
        "review_status": result["review_status"],
        "safety": _safety(),
    }
    _write_json(out / DASHBOARD_FILE, result)
    _write_json(out / STATUS_FILE, status)
    return result


if __name__ == "__main__":
    print(json.dumps(build_session_edge_dashboard(), indent=2))
