"""Phase 62D: Contradiction Operator Review Queue.

Prioritizes OPEN contradictions for operator review from contradiction memory
and contradiction graph links. Advisory only: no truth promotion, no automatic
resolution, no runtime, no replay, and no trading authority.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from contradiction_graph import build_contradiction_graph


OUTPUT_DIR = HERMES / "outputs" / "contradiction_review_queue"
GRAPH_OUTPUT_DIR = HERMES / "outputs" / "contradiction_graph"
REVIEW_QUEUE_REL = "78_CONTRADICTION_REVIEW_QUEUE"

REVIEW_QUEUE_DOCS: dict[str, str] = {
    "REVIEW_QUEUE_POLICY.md": """# Contradiction Review Queue Policy

The contradiction review queue prioritizes OPEN contradiction memory for operator review.

- Advisory only.
- No automatic resolution.
- No truth promotion.
- No runtime repo access or mutation.
- No replay, trading, execution, or risk authority.
- Queue position does not change contradiction state.
""",
    "PRIORITY_MODEL.md": """# Priority Model

Base severity order dominates:

CRITICAL > HIGH > MEDIUM > LOW.

Within a severity band:

- More graph links increase priority.
- Executable/runtime evidence increases priority.
- Decision-memory links increase priority.

All scores are advisory review-order hints only.
""",
    "OPERATOR_REVIEW_TEMPLATE.md": """# Operator Review Template

contradiction_id:
reviewer:
review_started_at:
sources_checked:
decision_memory_checked:
frontiers_checked:
evidence_docs_checked:
operator_notes:
next_action:

Safety:

- No truth promotion.
- No automatic resolution.
- No runtime, replay, trading, or execution change.
""",
}

SEVERITY_WEIGHT = {
    "CRITICAL": 4000,
    "HIGH": 3000,
    "MEDIUM": 2000,
    "LOW": 1000,
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "advisory_only": True,
        "truth_promoted": False,
        "auto_resolved": False,
        "open_contradictions_preserved": True,
        "runtime_modified": False,
        "runtime_repo_modified": False,
        "replay_modified": False,
        "trading_modified": False,
        "protected_runtime_repo_scanned": False,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def ensure_review_queue_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / REVIEW_QUEUE_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in REVIEW_QUEUE_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _has_executable_runtime_evidence(node: dict[str, Any]) -> bool:
    haystack = " ".join([
        str(node.get("conflict_type", "")),
        str(node.get("claim_a", "")),
        str(node.get("claim_b", "")),
        " ".join(node.get("evidence_doc_links", [])),
    ]).lower()
    return any(term in haystack for term in ("executable", "runtime", "signal_mode", "signal-mode"))


def _score_node(node: dict[str, Any]) -> tuple[int, list[str]]:
    severity = str(node.get("severity", "LOW")).upper()
    total_links = int(node.get("total_links", 0) or 0)
    decision_links = len(node.get("decision_memory_links", []) or [])
    frontier_links = len(node.get("frontier_links", []) or [])
    evidence_links = len(node.get("evidence_doc_links", []) or [])

    score = SEVERITY_WEIGHT.get(severity, SEVERITY_WEIGHT["LOW"])
    reasons = [f"severity:{severity}"]

    if total_links:
        link_points = min(total_links * 5, 400)
        score += link_points
        reasons.append(f"graph_links:{total_links}")
    if decision_links:
        score += 75
        reasons.append("decision_linked")
    if frontier_links:
        reasons.append(f"frontier_links:{frontier_links}")
    if evidence_links:
        reasons.append(f"evidence_docs:{evidence_links}")
    if _has_executable_runtime_evidence(node):
        score += 125
        reasons.append("executable_runtime_evidence")

    return score, reasons


def _queue_item(node: dict[str, Any]) -> dict[str, Any]:
    score, reasons = _score_node(node)
    return {
        "contradiction_id": node.get("contradiction_id", ""),
        "state": node.get("state", "OPEN"),
        "severity": node.get("severity", ""),
        "conflict_type": node.get("conflict_type", ""),
        "claim_a": node.get("claim_a", ""),
        "claim_b": node.get("claim_b", ""),
        "priority_score": score,
        "priority_reasons": reasons,
        "graph_link_count": node.get("total_links", 0),
        "decision_link_count": len(node.get("decision_memory_links", []) or []),
        "frontier_link_count": len(node.get("frontier_links", []) or []),
        "evidence_doc_count": len(node.get("evidence_doc_links", []) or []),
        "note_path": node.get("note_path", ""),
        "operator_action": "Review evidence manually; do not resolve automatically.",
    }


def build_contradiction_review_queue(
    vault_dir: Path | None = None,
    graph_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    vault = vault_dir or OBSIDIAN_VAULT
    graph_out = graph_output_dir or GRAPH_OUTPUT_DIR
    out = output_dir or OUTPUT_DIR
    out.mkdir(parents=True, exist_ok=True)

    docs = ensure_review_queue_docs(vault)
    build_contradiction_graph(vault_dir=vault, output_dir=graph_out)
    graph = _load_json(graph_out / "contradiction_graph.json")

    open_nodes = [node for node in graph.get("nodes", []) if node.get("state") == "OPEN"]
    items = sorted(
        (_queue_item(node) for node in open_nodes),
        key=lambda item: (-item["priority_score"], item["contradiction_id"]),
    )
    top = items[0] if items else {}
    queue = {
        "status": "READY",
        "generated_at": _now_iso(),
        "queue_count": len(items),
        "top_priority_contradiction": top,
        "items": items,
        "policy_docs": docs,
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": queue["generated_at"],
        "queue_count": len(items),
        "top_priority_contradiction": top,
        "outputs": {
            "contradiction_review_queue": str(out / "contradiction_review_queue.json"),
            "contradiction_review_status": str(out / "contradiction_review_status.json"),
        },
        "safety": _safety(),
    }
    _write_json(out / "contradiction_review_queue.json", queue)
    _write_json(out / "contradiction_review_status.json", status)
    return status


def contradiction_review_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / "contradiction_review_status.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "queue_count": data.get("queue_count", 0),
        "top_priority_contradiction": data.get("top_priority_contradiction", {}),
        "generated_at": data.get("generated_at", ""),
        "safety": data.get("safety", _safety()),
        "vault_mutated": False,
    }


if __name__ == "__main__":
    print(json.dumps(build_contradiction_review_queue(), indent=2))
