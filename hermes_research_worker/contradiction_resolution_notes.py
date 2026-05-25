"""Phase 62G: Contradiction Resolution Decision Notes.

Creates governed operator decision notes when a contradiction leaves REVIEWING.
Advisory only: no truth promotion, no auto-resolution, no runtime/replay/trading.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from contradiction_graph import build_contradiction_graph


RESOLUTION_REL = "79_CONTRADICTION_RESOLUTION"
OUTPUT_DIR = HERMES / "outputs" / "contradiction_resolution"
STATUS_FILE = "contradiction_resolution_status.json"
SUMMARY_FILE = "contradiction_resolution_summary.json"

RESOLUTION_DOCS: dict[str, str] = {
    "RESOLUTION_NOTE_POLICY.md": """# Resolution Note Policy

Resolution notes are operator-authored governance artifacts for contradiction records that leave REVIEWING.

- Operator only.
- No automatic resolution.
- No truth promotion.
- Preserve the original contradiction record and audit trail.
- Preserve lineage to decisions, frontiers, and evidence.
- No runtime, replay, trading, execution, or risk authority.
""",
    "CONTRADICTION_LINEAGE_SCHEMA.md": """# Contradiction Lineage Schema

Required fields:

- contradiction_id
- previous_state
- new_state
- operator_reason
- linked_decisions
- linked_evidence
- linked_frontiers
- review_timestamp
- resolution_summary

Lineage is context only. It does not promote either claim as true.
""",
    "OPERATOR_DECISION_TEMPLATE.md": """# Operator Decision Template

contradiction_id:
previous_state:
new_state:
operator_reason:
linked_decisions:
linked_evidence:
linked_frontiers:
review_timestamp:
resolution_summary:

No truth promotion. No automatic resolution. No runtime, replay, or trading action.
""",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety(note_created: bool = False) -> dict[str, bool]:
    return {
        "advisory_only": True,
        "operator_only": True,
        "truth_promoted": False,
        "auto_resolved": False,
        "runtime_modified": False,
        "runtime_repo_modified": False,
        "replay_modified": False,
        "trading_modified": False,
        "audit_trail_preserved": True,
        "contradiction_record_preserved": True,
        "resolution_note_created": note_created,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False), encoding="utf-8")


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def ensure_resolution_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / RESOLUTION_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in RESOLUTION_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _as_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [part.strip() for part in value.split(";") if part.strip()]
    return []


def _parse_list_field(line_value: str) -> list[str]:
    value = line_value.strip()
    if not value:
        return []
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        return [part.strip() for part in value.split(";") if part.strip()]
    return _as_list(parsed)


def _scan_resolution_notes(vault_dir: Path) -> list[dict[str, Any]]:
    root = vault_dir / RESOLUTION_REL
    if not root.exists():
        return []
    notes: list[dict[str, Any]] = []
    for path in sorted(root.glob("CR-*.md")):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        data: dict[str, Any] = {"note_path": str(path)}
        for line in text.splitlines():
            if ": " not in line:
                continue
            key, value = line.split(": ", 1)
            if key in {
                "contradiction_id",
                "previous_state",
                "new_state",
                "operator_reason",
                "review_timestamp",
                "resolution_summary",
            }:
                data[key] = value.strip()
            elif key == "linked_decisions":
                data[key] = _parse_list_field(value)
            elif key == "linked_evidence":
                data[key] = _parse_list_field(value)
            elif key == "linked_frontiers":
                data[key] = _parse_list_field(value)
        notes.append(data)
    return notes


def _lineage_counts(notes: list[dict[str, Any]]) -> dict[str, int]:
    decision_count = sum(len(note.get("linked_decisions", [])) for note in notes)
    evidence_count = sum(len(note.get("linked_evidence", [])) for note in notes)
    frontier_count = sum(len(note.get("linked_frontiers", [])) for note in notes)
    return {
        "linked_decision_count": decision_count,
        "linked_evidence_count": evidence_count,
        "linked_frontier_count": frontier_count,
        "lineage_link_count": decision_count + evidence_count + frontier_count,
    }


def build_contradiction_resolution_status(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    vault = vault_dir or OBSIDIAN_VAULT
    out = output_dir or OUTPUT_DIR
    docs = ensure_resolution_docs(vault)
    notes = _scan_resolution_notes(vault)
    counts = _lineage_counts(notes)
    generated_at = _now_iso()
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "resolution_note_count": len(notes),
        **counts,
        "latest_notes": notes[-5:],
        "policy_docs": docs,
        "outputs": {
            "contradiction_resolution_status": str(out / STATUS_FILE),
            "contradiction_resolution_summary": str(out / SUMMARY_FILE),
        },
        "safety": _safety(),
    }
    summary = {
        "status": "READY",
        "generated_at": generated_at,
        "resolution_note_count": len(notes),
        **counts,
        "notes": notes,
        "safety": _safety(),
    }
    _write_json(out / STATUS_FILE, status)
    _write_json(out / SUMMARY_FILE, summary)
    return status


def contradiction_resolution_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / STATUS_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    data["vault_mutated"] = False
    return data


def contradiction_resolution_summary_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / SUMMARY_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "resolution_note_count": data.get("resolution_note_count", 0),
        "lineage_link_count": data.get("lineage_link_count", 0),
        "linked_decision_count": data.get("linked_decision_count", 0),
        "linked_evidence_count": data.get("linked_evidence_count", 0),
        "linked_frontier_count": data.get("linked_frontier_count", 0),
        "notes": data.get("notes", []),
        "safety": data.get("safety", _safety()),
        "generated_at": data.get("generated_at", ""),
        "vault_mutated": False,
    }


def _graph_node_for(contradiction_id: str, graph_output_dir: Path) -> dict[str, Any]:
    graph = _load_json(graph_output_dir / "contradiction_graph.json")
    for node in graph.get("nodes", []):
        if node.get("contradiction_id") == contradiction_id:
            return node
    return {}


def _json_list(items: list[str]) -> str:
    return json.dumps(items, ensure_ascii=False)


def create_resolution_note(
    contradiction_id: str,
    previous_state: str,
    new_state: str,
    operator_reason: str,
    contradiction_note_path: str,
    vault_dir: Path | None = None,
    graph_output_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    if str(previous_state).upper() != "REVIEWING":
        raise ValueError("resolution notes are created only for REVIEWING terminal transitions")
    if str(new_state).upper() not in {"RESOLVED", "INVALIDATED", "ARCHIVED"}:
        raise ValueError("resolution notes require RESOLVED, INVALIDATED, or ARCHIVED")
    if not str(operator_reason).strip():
        raise ValueError("operator_reason is required")

    vault = vault_dir or OBSIDIAN_VAULT
    graph_out = graph_output_dir or (HERMES / "outputs" / "contradiction_graph")
    build_contradiction_graph(vault_dir=vault, output_dir=graph_out)
    node = _graph_node_for(contradiction_id, graph_out)

    linked_decisions = _as_list(node.get("decision_memory_links", []))
    linked_evidence = _as_list(node.get("evidence_doc_links", []))
    linked_frontiers = _as_list(node.get("frontier_links", []))
    timestamp = _now_iso()
    summary = (
        f"Operator moved {contradiction_id} from {previous_state} to {new_state}: "
        f"{operator_reason.strip()}"
    )

    ensure_resolution_docs(vault)
    root = vault / RESOLUTION_REL
    root.mkdir(parents=True, exist_ok=True)
    note_path = root / f"CR-{contradiction_id}-{new_state}.md"
    note = "\n".join([
        f"# Contradiction Resolution Note - {contradiction_id}",
        "",
        f"contradiction_id: {contradiction_id}",
        f"previous_state: {str(previous_state).upper()}",
        f"new_state: {str(new_state).upper()}",
        f"operator_reason: {operator_reason.strip()}",
        f"linked_decisions: {_json_list(linked_decisions)}",
        f"linked_evidence: {_json_list(linked_evidence)}",
        f"linked_frontiers: {_json_list(linked_frontiers)}",
        f"review_timestamp: {timestamp}",
        f"resolution_summary: {summary}",
        "",
        "## Lineage",
        f"- contradiction_record: {contradiction_note_path}",
        f"- linked_decisions_count: {len(linked_decisions)}",
        f"- linked_evidence_count: {len(linked_evidence)}",
        f"- linked_frontiers_count: {len(linked_frontiers)}",
        "",
        "## Governance",
        "- Operator only.",
        "- No truth promotion.",
        "- No automatic resolution.",
        "- Original contradiction record and audit trail preserved.",
        "- No runtime, replay, or trading action.",
        "",
    ])
    note_path.write_text(note, encoding="utf-8")
    status = build_contradiction_resolution_status(vault_dir=vault, output_dir=output_dir)
    return {
        "status": "CREATED",
        "contradiction_id": contradiction_id,
        "previous_state": str(previous_state).upper(),
        "new_state": str(new_state).upper(),
        "operator_reason": operator_reason.strip(),
        "linked_decisions": linked_decisions,
        "linked_evidence": linked_evidence,
        "linked_frontiers": linked_frontiers,
        "lineage_link_count": len(linked_decisions) + len(linked_evidence) + len(linked_frontiers),
        "review_timestamp": timestamp,
        "resolution_summary": summary,
        "note_path": str(note_path),
        "resolution_status": status,
        "safety": _safety(note_created=True),
    }


if __name__ == "__main__":
    print(json.dumps(build_contradiction_resolution_status(), indent=2))
