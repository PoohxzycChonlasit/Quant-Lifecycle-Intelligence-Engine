"""Phase 62I: Compact contradiction dashboard summary.

Aggregates contradiction memory, graph links, review queue, and resolution notes
for operator review. Advisory only: no truth promotion, no auto-resolution, no
runtime, replay, or trading authority.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from contradiction_graph import build_contradiction_graph
from contradiction_memory import VALID_STATES, build_contradiction_status
from contradiction_resolution_notes import build_contradiction_resolution_status
from contradiction_review_queue import build_contradiction_review_queue


DASHBOARD_REL = "80_CONTRADICTION_DASHBOARD"
OUTPUT_DIR = HERMES / "outputs" / "contradiction_dashboard"
GRAPH_OUTPUT_DIR = HERMES / "outputs" / "contradiction_graph"
QUEUE_OUTPUT_DIR = HERMES / "outputs" / "contradiction_review_queue"
RESOLUTION_OUTPUT_DIR = HERMES / "outputs" / "contradiction_resolution"

DASHBOARD_DOCS: dict[str, str] = {
    "CONTRADICTION_DASHBOARD_POLICY.md": """# Contradiction Dashboard Policy

The contradiction dashboard is a compact operator review surface.

- Advisory only.
- No automatic resolution.
- No truth promotion.
- No runtime, replay, trading, execution, or risk authority.
- Operator action remains manual review of OPEN contradictions and governed terminal transitions.
""",
    "REVIEW_STATUS_MODEL.md": """# Review Status Model

Dashboard fields:

- total contradictions
- open, reviewing, resolved, invalidated, archived
- severity counts
- queue count
- top priority open contradiction
- resolution note count
- frontier, decision, and evidence links
- operator action

Counts summarize governance state only and do not promote either side of a contradiction as true.
""",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "advisory_only": True,
        "truth_promoted": False,
        "auto_resolved": False,
        "runtime_modified": False,
        "runtime_repo_modified": False,
        "replay_modified": False,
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


def _state_counts(raw: dict[str, Any]) -> dict[str, int]:
    counts = {state: 0 for state in sorted(VALID_STATES)}
    counts.update({str(key): int(value or 0) for key, value in raw.items()})
    return counts


def _operator_action(queue_count: int, top: dict[str, Any], reviewing_count: int) -> str:
    if queue_count > 0 and top:
        return f"Review top OPEN contradiction manually: {top.get('contradiction_id', 'UNKNOWN')}."
    if reviewing_count > 0:
        return "Complete operator review for REVIEWING contradictions; do not auto-resolve."
    return "No OPEN contradiction review required; monitor for new conflicts."


def build_contradiction_dashboard(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
    graph_output_dir: Path | None = None,
    review_queue_output_dir: Path | None = None,
    resolution_output_dir: Path | None = None,
) -> dict[str, Any]:
    vault = vault_dir or OBSIDIAN_VAULT
    out = output_dir or OUTPUT_DIR
    graph_out = graph_output_dir or GRAPH_OUTPUT_DIR
    queue_out = review_queue_output_dir or QUEUE_OUTPUT_DIR
    resolution_out = resolution_output_dir or RESOLUTION_OUTPUT_DIR

    docs = ensure_dashboard_docs(vault)
    memory = build_contradiction_status(vault_dir=vault)
    graph = build_contradiction_graph(vault_dir=vault, output_dir=graph_out)
    queue = build_contradiction_review_queue(vault_dir=vault, graph_output_dir=graph_out, output_dir=queue_out)
    resolution = build_contradiction_resolution_status(vault_dir=vault, output_dir=resolution_out)

    states = _state_counts(memory.get("state_counts", {}))
    top = queue.get("top_priority_contradiction", {}) or {}
    dashboard = {
        "status": "READY",
        "generated_at": _now_iso(),
        "total_contradictions": int(memory.get("total_contradictions", 0) or 0),
        "state_counts": states,
        "open": states.get("OPEN", 0),
        "reviewing": states.get("REVIEWING", 0),
        "resolved": states.get("RESOLVED", 0),
        "invalidated": states.get("INVALIDATED", 0),
        "archived": states.get("ARCHIVED", 0),
        "severity_counts": memory.get("severity_counts", {}),
        "queue_count": int(queue.get("queue_count", 0) or 0),
        "top_priority_open_contradiction": top,
        "resolution_note_count": int(resolution.get("resolution_note_count", 0) or 0),
        "frontier_links": int(graph.get("frontier_link_count", 0) or 0),
        "decision_links": int(graph.get("decision_link_count", 0) or 0),
        "evidence_links": int(graph.get("evidence_doc_link_count", 0) or 0),
        "operator_action": _operator_action(int(queue.get("queue_count", 0) or 0), top, states.get("REVIEWING", 0)),
        "policy_docs": docs,
        "outputs": {
            "contradiction_dashboard": str(out / "contradiction_dashboard.json"),
            "contradiction_dashboard_status": str(out / "contradiction_dashboard_status.json"),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": dashboard["generated_at"],
        "total_contradictions": dashboard["total_contradictions"],
        "open": dashboard["open"],
        "reviewing": dashboard["reviewing"],
        "resolved": dashboard["resolved"],
        "invalidated": dashboard["invalidated"],
        "archived": dashboard["archived"],
        "queue_count": dashboard["queue_count"],
        "resolution_note_count": dashboard["resolution_note_count"],
        "frontier_links": dashboard["frontier_links"],
        "decision_links": dashboard["decision_links"],
        "evidence_links": dashboard["evidence_links"],
        "operator_action": dashboard["operator_action"],
        "safety": _safety(),
    }
    _write_json(out / "contradiction_dashboard.json", dashboard)
    _write_json(out / "contradiction_dashboard_status.json", status)
    return dashboard


if __name__ == "__main__":
    print(json.dumps(build_contradiction_dashboard(), indent=2))
