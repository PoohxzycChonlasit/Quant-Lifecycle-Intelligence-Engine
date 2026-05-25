"""Phase 62A: Contradiction Memory Layer.

Advisory-only capture for conflicting research claims, decisions, and frontier
hypotheses. No truth promotion, no runtime authority, and no auto-resolution.
"""
from __future__ import annotations

import datetime
import json
import uuid
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT

CONTRADICTION_MEMORY_REL = "76_CONTRADICTION_MEMORY"
CONTRADICTION_MEMORY_DIR = OBSIDIAN_VAULT / CONTRADICTION_MEMORY_REL
OUTPUT_DIR = HERMES / "outputs" / "contradiction_memory"
STATUS_FILE = "contradiction_status.json"
SUMMARY_FILE = "contradiction_summary.json"

VALID_STATES = frozenset({"OPEN", "REVIEWING", "RESOLVED", "INVALIDATED", "ARCHIVED"})
VALID_SEVERITIES = frozenset({"LOW", "MEDIUM", "HIGH", "CRITICAL"})
TERMINAL_STATES = frozenset({"RESOLVED", "INVALIDATED", "ARCHIVED"})
VALID_TRANSITIONS = {
    "OPEN": frozenset({"REVIEWING"}),
    "REVIEWING": TERMINAL_STATES,
}

CONTRADICTION_DOCS: dict[str, str] = {
    "CONTRADICTION_MEMORY_POLICY.md": """# Contradiction Memory Policy

Contradiction memory records conflicts between research claims, decisions, and frontier hypotheses.

- Advisory only.
- No truth promotion.
- No runtime repo access or modification.
- No replay, trading, execution, or risk authority.
- No automatic resolution.
- Operator review is required before any downstream interpretation.
""",
    "CONTRADICTION_SCHEMA.md": """# Contradiction Schema

Required fields:

- contradiction_id
- claim_a
- claim_b
- source_a
- source_b
- conflict_type
- severity
- state
- operator_review_required

Valid states: OPEN, REVIEWING, RESOLVED, INVALIDATED, ARCHIVED.
""",
    "CONTRADICTION_REVIEW_WORKFLOW.md": """# Contradiction Review Workflow

1. Capture the conflict as OPEN.
2. Move to REVIEWING only when an operator starts review.
3. Compare sources and note uncertainty without promoting truth.
4. Resolve, invalidate, or archive only by explicit operator action.
5. Leave runtime, replay, trading, and execution systems untouched.
""",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safe_id() -> str:
    return f"CM-{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"


def _safety(vault_note_created: bool = False) -> dict[str, bool]:
    return {
        "advisory_only": True,
        "truth_promoted": False,
        "runtime_modified": False,
        "runtime_repo_modified": False,
        "replay_modified": False,
        "trading_modified": False,
        "auto_resolved": False,
        "vault_note_created": vault_note_created,
    }


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}


def _replace_field_line(text: str, key: str, value: str) -> str:
    lines = text.splitlines()
    replaced = False
    for idx, line in enumerate(lines):
        if line.startswith(f"{key}: "):
            lines[idx] = f"{key}: {value}"
            replaced = True
            break
    if not replaced:
        lines.insert(1, f"{key}: {value}")
    return "\n".join(lines) + "\n"


def _find_contradiction_note(contradiction_id: str, vault_dir: Path) -> Path:
    root = vault_dir / CONTRADICTION_MEMORY_REL
    if not root.exists():
        raise FileNotFoundError(f"contradiction memory directory not found: {root}")
    matches = sorted(root.rglob(f"{contradiction_id}.md"))
    if not matches:
        raise FileNotFoundError(f"contradiction_id not found: {contradiction_id}")
    return matches[0]


def _append_audit_trail(text: str, previous_state: str, new_state: str, reason: str) -> str:
    audit = [
        "",
        "## Review Audit Trail",
        f"- {_now_iso()} | {previous_state} -> {new_state} | reason: {reason or 'operator_started_review'} | no_truth_promotion: true | auto_resolution: false",
    ]
    if "## Review Audit Trail" in text:
        return text.rstrip() + "\n" + audit[-1] + "\n"
    return text.rstrip() + "\n" + "\n".join(audit) + "\n"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def ensure_contradiction_docs(vault_dir: Path | None = None) -> list[str]:
    vault = vault_dir or OBSIDIAN_VAULT
    root = vault / CONTRADICTION_MEMORY_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in CONTRADICTION_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def build_contradiction_record(
    claim_a: str,
    claim_b: str,
    source_a: str,
    source_b: str,
    conflict_type: str,
    severity: str,
    state: str = "OPEN",
    operator_review_required: bool = True,
) -> dict[str, Any]:
    fields = {
        "claim_a": claim_a,
        "claim_b": claim_b,
        "source_a": source_a,
        "source_b": source_b,
        "conflict_type": conflict_type,
        "severity": severity,
        "state": state,
    }
    for name, value in fields.items():
        if not str(value).strip():
            raise ValueError(f"{name} must not be empty")
    severity = severity.upper()
    state = state.upper()
    if severity not in VALID_SEVERITIES:
        raise ValueError(f"severity must be one of {sorted(VALID_SEVERITIES)}")
    if state not in VALID_STATES:
        raise ValueError(f"state must be one of {sorted(VALID_STATES)}")
    now = _now_iso()
    return {
        "contradiction_id": _safe_id(),
        "claim_a": claim_a.strip(),
        "claim_b": claim_b.strip(),
        "source_a": source_a.strip(),
        "source_b": source_b.strip(),
        "conflict_type": conflict_type.strip().upper(),
        "severity": severity,
        "state": state,
        "operator_review_required": bool(operator_review_required),
        "created_at": now,
        "updated_at": now,
        "safety": _safety(),
    }


def render_contradiction_markdown(record: dict[str, Any]) -> str:
    return "\n".join([
        f"# {record['contradiction_id']}",
        "",
        f"contradiction_id: {record['contradiction_id']}",
        f"claim_a: {record['claim_a']}",
        f"claim_b: {record['claim_b']}",
        f"source_a: {record['source_a']}",
        f"source_b: {record['source_b']}",
        f"conflict_type: {record['conflict_type']}",
        f"severity: {record['severity']}",
        f"state: {record['state']}",
        f"operator_review_required: {str(record['operator_review_required']).lower()}",
        f"created_at: {record['created_at']}",
        f"updated_at: {record['updated_at']}",
        "no_truth_promotion: true",
        "auto_resolution: false",
        "",
        "## Claim A",
        record["claim_a"],
        "",
        "## Claim B",
        record["claim_b"],
        "",
        "## Sources",
        f"- A: {record['source_a']}",
        f"- B: {record['source_b']}",
        "",
        "## Safety",
        "- Advisory only.",
        "- No truth promotion.",
        "- No runtime, replay, trading, or execution authority.",
        "- No automatic resolution.",
        "",
    ])


def _parse_record(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = {"path": str(path)}
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if ": " not in line:
            continue
        key, value = line.split(": ", 1)
        if key in {
            "contradiction_id", "claim_a", "claim_b", "source_a", "source_b",
            "conflict_type", "severity", "state", "operator_review_required",
            "created_at", "updated_at",
        }:
            data[key] = value
    if "operator_review_required" in data:
        data["operator_review_required"] = str(data["operator_review_required"]).lower() == "true"
    return data


def scan_contradictions(vault_dir: Path | None = None) -> list[dict[str, Any]]:
    vault = vault_dir or OBSIDIAN_VAULT
    root = vault / CONTRADICTION_MEMORY_REL
    if not root.exists():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(root.rglob("CM-*.md")):
        records.append(_parse_record(path))
    return records


def build_contradiction_status(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    docs = ensure_contradiction_docs(vault_dir)
    records = scan_contradictions(vault_dir)
    state_counts = {s: 0 for s in sorted(VALID_STATES)}
    severity_counts = {s: 0 for s in sorted(VALID_SEVERITIES)}
    for rec in records:
        state_counts[rec.get("state", "OPEN")] = state_counts.get(rec.get("state", "OPEN"), 0) + 1
        severity_counts[rec.get("severity", "LOW")] = severity_counts.get(rec.get("severity", "LOW"), 0) + 1
    status = {
        "status": "READY",
        "generated_at": _now_iso(),
        "total_contradictions": len(records),
        "open_count": state_counts.get("OPEN", 0),
        "operator_review_required_count": sum(1 for r in records if r.get("operator_review_required")),
        "state_counts": state_counts,
        "severity_counts": severity_counts,
        "policy_docs": docs,
        "safety": _safety(),
    }
    summary = {
        "status": "READY",
        "generated_at": status["generated_at"],
        "total_contradictions": len(records),
        "open_count": status["open_count"],
        "state_counts": state_counts,
        "severity_counts": severity_counts,
        "top_open": [r for r in records if r.get("state") == "OPEN"][:20],
        "safety": _safety(),
    }
    _write_json(out / STATUS_FILE, status)
    _write_json(out / SUMMARY_FILE, summary)
    return status


def create_contradiction(
    claim_a: str,
    claim_b: str,
    source_a: str,
    source_b: str,
    conflict_type: str,
    severity: str,
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    vault = vault_dir or OBSIDIAN_VAULT
    ensure_contradiction_docs(vault)
    record = build_contradiction_record(claim_a, claim_b, source_a, source_b, conflict_type, severity)
    note_dir = vault / CONTRADICTION_MEMORY_REL / record["state"]
    note_dir.mkdir(parents=True, exist_ok=True)
    note_path = note_dir / f"{record['contradiction_id']}.md"
    note_path.write_text(render_contradiction_markdown(record), encoding="utf-8")
    build_contradiction_status(vault, output_dir)
    result = dict(record)
    result["note_path"] = str(note_path)
    result["safety"] = _safety(vault_note_created=True)
    return result


def transition_contradiction_state(
    contradiction_id: str,
    new_state: str,
    reason: str = "",
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
    review_queue_output_dir: Path | None = None,
    graph_output_dir: Path | None = None,
    resolution_output_dir: Path | None = None,
) -> dict[str, Any]:
    """Move a contradiction through operator-reviewed states.

    Explicit operator action only. No truth promotion and no automatic
    resolution. Refreshes contradiction summary and review queue outputs.
    """
    vault = vault_dir or OBSIDIAN_VAULT
    derived_graph_output_dir = graph_output_dir
    derived_review_queue_output_dir = review_queue_output_dir
    derived_resolution_output_dir = resolution_output_dir
    if output_dir is not None:
        output_parent = Path(output_dir).parent
        if derived_graph_output_dir is None:
            derived_graph_output_dir = output_parent / "contradiction_graph"
        if derived_review_queue_output_dir is None:
            derived_review_queue_output_dir = output_parent / "contradiction_review_queue"
        if derived_resolution_output_dir is None:
            derived_resolution_output_dir = output_parent / "contradiction_resolution"
    target_state = str(new_state).strip().upper()
    if target_state not in VALID_STATES:
        raise ValueError(f"new_state must be one of {sorted(VALID_STATES)}")
    if target_state in TERMINAL_STATES and not str(reason).strip():
        raise ValueError(f"reason is required when marking {target_state}")

    note_path = _find_contradiction_note(contradiction_id, vault)
    text = note_path.read_text(encoding="utf-8", errors="ignore")
    record = _parse_record(note_path)
    previous_state = str(record.get("state", note_path.parent.name)).upper()
    allowed = VALID_TRANSITIONS.get(previous_state, frozenset())
    if target_state not in allowed:
        raise ValueError(f"invalid transition: {previous_state} -> {target_state}")

    now = _now_iso()
    updated = _replace_field_line(text, "state", target_state)
    updated = _replace_field_line(updated, "updated_at", now)
    if target_state in TERMINAL_STATES:
        updated = _replace_field_line(updated, "operator_review_required", "false")
    updated = _append_audit_trail(updated, previous_state, target_state, reason)

    target_dir = vault / CONTRADICTION_MEMORY_REL / target_state
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / note_path.name
    if target_path != note_path:
        note_path.replace(target_path)
    target_path.write_text(updated, encoding="utf-8")

    status = build_contradiction_status(vault, output_dir)
    queue_status: dict[str, Any] = {}
    try:
        from contradiction_review_queue import build_contradiction_review_queue
        queue_status = build_contradiction_review_queue(
            vault_dir=vault,
            graph_output_dir=derived_graph_output_dir,
            output_dir=derived_review_queue_output_dir,
        )
    except Exception as exc:  # pragma: no cover - defensive; transition already persisted.
        queue_status = {"status": "REFRESH_FAILED", "error": str(exc)}

    resolution_note: dict[str, Any] | None = None
    if target_state in TERMINAL_STATES:
        from contradiction_resolution_notes import create_resolution_note
        resolution_note = create_resolution_note(
            contradiction_id=contradiction_id,
            previous_state=previous_state,
            new_state=target_state,
            operator_reason=reason,
            contradiction_note_path=str(target_path),
            vault_dir=vault,
            graph_output_dir=derived_graph_output_dir,
            output_dir=derived_resolution_output_dir,
        )

    return {
        "status": "UPDATED",
        "contradiction_id": contradiction_id,
        "previous_state": previous_state,
        "new_state": target_state,
        "reason": reason,
        "note_path": str(target_path),
        "contradiction_status": status,
        "review_queue_status": queue_status,
        "resolution_note": resolution_note,
        "safety": _safety(),
    }


def contradiction_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / STATUS_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "total_contradictions": data.get("total_contradictions", 0),
        "open_count": data.get("open_count", 0),
        "operator_review_required_count": data.get("operator_review_required_count", 0),
        "state_counts": data.get("state_counts", {}),
        "severity_counts": data.get("severity_counts", {}),
        "generated_at": data.get("generated_at", ""),
        "vault_mutated": False,
    }


def contradiction_summary_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / SUMMARY_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    return {
        "status": data.get("status", "READY"),
        "total_contradictions": data.get("total_contradictions", 0),
        "open_count": data.get("open_count", 0),
        "state_counts": data.get("state_counts", {}),
        "severity_counts": data.get("severity_counts", {}),
        "top_open": data.get("top_open", [])[:20],
        "generated_at": data.get("generated_at", ""),
        "vault_mutated": False,
    }
