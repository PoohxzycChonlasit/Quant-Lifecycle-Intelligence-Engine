"""
decision_memory_capture.py — Phase 58A: Decision Memory Capture Layer.

Offline-only. No runtime integration. No replay authority. No trading authority.
No fact promotion. No autonomous governance mutation.

Captures, governs, and tracks research decision records inside the vault's
57_DECISION_MEMORY folder. All captured records are DRAFT until an operator
explicitly advances the lifecycle state.
"""

from __future__ import annotations

import datetime
import json
import re
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from hermes_utf8_guard import guard_text

# ---------------------------------------------------------------------------
# Path constants
# ---------------------------------------------------------------------------
DECISION_MEMORY_DIR = OBSIDIAN_VAULT / "57_DECISION_MEMORY"
CAPTURED_PROPOSALS_DIR = DECISION_MEMORY_DIR / "CAPTURED_PROPOSALS"
ACCEPTED_DIR = DECISION_MEMORY_DIR / "ACCEPTED"
REJECTED_DIR = DECISION_MEMORY_DIR / "REJECTED"
INVALIDATED_DIR = DECISION_MEMORY_DIR / "INVALIDATED"
ARCHIVED_DIR = DECISION_MEMORY_DIR / "ARCHIVED"
OPERATOR_DECISIONS_DIR = DECISION_MEMORY_DIR / "OPERATOR_DECISIONS"
PROPOSAL_STATUS_MATRIX = DECISION_MEMORY_DIR / "PROPOSAL_STATUS_MATRIX.md"

OUTPUT_DIR = HERMES / "outputs" / "decision_memory"
STATUS_JSON = OUTPUT_DIR / "decision_memory_status.json"
CAPTURE_MAP_JSON = OUTPUT_DIR / "decision_capture_map.json"

# ---------------------------------------------------------------------------
# Decision states and transition matrix
# ---------------------------------------------------------------------------
VALID_STATES = frozenset(
    {"DRAFT", "PROPOSED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "INVALIDATED", "ARCHIVED"}
)

TERMINAL_STATES = frozenset({"REJECTED", "INVALIDATED", "ARCHIVED"})

OPERATOR_REQUIRED_STATES = frozenset({"ACCEPTED", "REJECTED", "INVALIDATED"})

TRANSITION_MATRIX: dict[str, frozenset[str]] = {
    "DRAFT":        frozenset({"PROPOSED", "REJECTED", "ARCHIVED"}),
    "PROPOSED":     frozenset({"UNDER_REVIEW", "REJECTED", "ARCHIVED"}),
    "UNDER_REVIEW": frozenset({"ACCEPTED", "REJECTED", "INVALIDATED", "ARCHIVED"}),
    "ACCEPTED":     frozenset({"INVALIDATED", "ARCHIVED"}),
    "REJECTED":     frozenset({"ARCHIVED"}),
    "INVALIDATED":  frozenset({"ARCHIVED"}),
    "ARCHIVED":     frozenset(),
}

STATE_TO_FOLDER: dict[str, Path] = {
    "DRAFT":        CAPTURED_PROPOSALS_DIR,
    "PROPOSED":     CAPTURED_PROPOSALS_DIR,
    "UNDER_REVIEW": CAPTURED_PROPOSALS_DIR,
    "ACCEPTED":     ACCEPTED_DIR,
    "REJECTED":     REJECTED_DIR,
    "INVALIDATED":  INVALIDATED_DIR,
    "ARCHIVED":     ARCHIVED_DIR,
}

VALID_OPERATOR_REVIEW_STATUSES = frozenset(
    {"PENDING", "UNDER_REVIEW", "REVIEWED", "DEFERRED"}
)

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class DecisionRecord:
    decision_id: str
    title: str
    state: str
    source_links: list[str]
    reason: str
    uncertainty: str
    operator_review_status: str
    safety_flags: list[str]
    created_at: str
    updated_at: str
    phase: str
    author: str
    linked_proposals: list[str] = field(default_factory=list)
    linked_entities: list[str] = field(default_factory=list)
    operator_notes: str = ""
    invalidation_reason: str = ""
    archive_reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# ---------------------------------------------------------------------------
# ID generation
# ---------------------------------------------------------------------------

def _generate_decision_id(date_str: str | None = None) -> str:
    """Generate a unique decision ID in format DM-YYYYMMDD-NNNN."""
    if date_str is None:
        date_str = datetime.datetime.utcnow().strftime("%Y%m%d")
    suffix = uuid.uuid4().hex[:4].upper()
    return f"DM-{date_str}-{suffix}"


def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# Core functions
# ---------------------------------------------------------------------------

def build_decision_record(
    title: str,
    source_links: list[str],
    reason: str,
    uncertainty: str = "",
    safety_flags: list[str] | None = None,
    phase: str = "58A",
    author: str = "decision_memory_capture",
    linked_proposals: list[str] | None = None,
    linked_entities: list[str] | None = None,
    operator_notes: str = "",
) -> DecisionRecord:
    """Build a new DRAFT decision record.

    Always creates DRAFT state. Only operators may advance the lifecycle.
    No runtime calls, no vault writes — caller must call write_proposal() to persist.
    """
    if not title or not title.strip():
        raise ValueError("title must not be empty")
    if not reason or not reason.strip():
        raise ValueError("reason must not be empty")
    if not source_links:
        raise ValueError("source_links must contain at least one entry")

    now = _now_iso()
    return DecisionRecord(
        decision_id=_generate_decision_id(),
        title=title.strip(),
        state="DRAFT",
        source_links=[str(s).strip() for s in source_links if str(s).strip()],
        reason=reason.strip(),
        uncertainty=uncertainty.strip() if uncertainty else "Not assessed",
        operator_review_status="PENDING",
        safety_flags=list(safety_flags) if safety_flags else [],
        created_at=now,
        updated_at=now,
        phase=phase,
        author=author,
        linked_proposals=list(linked_proposals) if linked_proposals else [],
        linked_entities=list(linked_entities) if linked_entities else [],
        operator_notes=operator_notes,
    )


def _record_to_markdown(record: DecisionRecord) -> str:
    """Render a DecisionRecord as a vault-compatible markdown note."""
    source_links_md = "\n".join(f"- {s}" for s in record.source_links)
    safety_flags_md = "\n".join(f"- {f}" for f in record.safety_flags) or "- None"
    linked_proposals_md = "\n".join(f"- {p}" for p in record.linked_proposals) or "- None"
    linked_entities_md = "\n".join(f"- {e}" for e in record.linked_entities) or "- None"

    lines = [
        f"# {record.title}",
        "",
        f"decision_id: {record.decision_id}",
        f"state: {record.state}",
        f"phase: {record.phase}",
        f"author: {record.author}",
        f"operator_review_status: {record.operator_review_status}",
        f"created_at: {record.created_at}",
        f"updated_at: {record.updated_at}",
        "",
        "## Source Links",
        "",
        source_links_md,
        "",
        "## Reason",
        "",
        record.reason,
        "",
        "## Uncertainty",
        "",
        record.uncertainty,
        "",
        "## Safety Flags",
        "",
        safety_flags_md,
        "",
        "## Linked Proposals",
        "",
        linked_proposals_md,
        "",
        "## Linked Entities",
        "",
        linked_entities_md,
        "",
    ]

    if record.operator_notes:
        lines += ["## Operator Notes", "", record.operator_notes, ""]
    if record.invalidation_reason:
        lines += ["## Invalidation Reason", "", record.invalidation_reason, ""]
    if record.archive_reason:
        lines += ["## Archive Reason", "", record.archive_reason, ""]

    lines += [
        "## Safety",
        "",
        "- Runtime behavior changed: No",
        "- Trading runtime modified: No",
        "- Replay logic modified: No",
        "- Runtime repo modified: No",
        "- Truth promoted: No",
        "",
    ]

    return "\n".join(lines)


def write_proposal(
    record: DecisionRecord,
    output_dir: Path | None = None,
    vault_proposals_dir: Path | None = None,
) -> dict[str, Any]:
    """Write a decision record as a vault note and update the capture map.

    Writes to CAPTURED_PROPOSALS/ (or the provided override). Updates
    decision_capture_map.json. Returns a result dict.

    Only writes DRAFT / PROPOSED / UNDER_REVIEW records via this function.
    Terminal records are moved by move_decision_state().
    """
    if record.state not in ("DRAFT", "PROPOSED", "UNDER_REVIEW"):
        raise ValueError(
            f"write_proposal only accepts DRAFT/PROPOSED/UNDER_REVIEW records, got {record.state}"
        )

    proposals_dir = vault_proposals_dir or CAPTURED_PROPOSALS_DIR
    proposals_dir.mkdir(parents=True, exist_ok=True)

    safe_title = re.sub(r"[^\w\-]", "_", record.title)[:60]
    filename = f"{record.decision_id}_{safe_title}.md"
    note_path = proposals_dir / filename

    content = _record_to_markdown(record)
    note_path.write_text(content, encoding="utf-8")

    out_dir = output_dir or OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    capture_map = _load_capture_map(out_dir)
    capture_map[record.decision_id] = {
        "decision_id": record.decision_id,
        "title": record.title,
        "state": record.state,
        "phase": record.phase,
        "note_path": str(note_path),
        "created_at": record.created_at,
        "updated_at": record.updated_at,
        "operator_review_status": record.operator_review_status,
    }
    _save_capture_map(out_dir, capture_map)

    return {
        "decision_id": record.decision_id,
        "note_path": str(note_path),
        "state": record.state,
        "capture_map_updated": True,
        "runtime_modified": False,
        "trading_modified": False,
        "replay_modified": False,
    }


def move_decision_state(
    record: DecisionRecord,
    new_state: str,
    operator_notes: str = "",
    invalidation_reason: str = "",
    archive_reason: str = "",
    output_dir: Path | None = None,
    vault_dir: Path | None = None,
) -> tuple[DecisionRecord, dict[str, Any]]:
    """Move a decision record to a new lifecycle state.

    Validates the transition against TRANSITION_MATRIX. Moves the vault note
    to the correct folder. Updates the capture map. Returns (updated_record, result).

    Raises ValueError for invalid transitions.
    """
    if new_state not in VALID_STATES:
        raise ValueError(f"Unknown state: {new_state!r}. Valid: {sorted(VALID_STATES)}")

    allowed = TRANSITION_MATRIX.get(record.state, frozenset())
    if new_state not in allowed:
        raise ValueError(
            f"Invalid transition {record.state!r} -> {new_state!r}. "
            f"Allowed from {record.state!r}: {sorted(allowed)}"
        )

    if new_state == "INVALIDATED" and not invalidation_reason.strip():
        raise ValueError("invalidation_reason is required when moving to INVALIDATED")

    updated = DecisionRecord(
        decision_id=record.decision_id,
        title=record.title,
        state=new_state,
        source_links=record.source_links,
        reason=record.reason,
        uncertainty=record.uncertainty,
        operator_review_status=_derive_review_status(new_state),
        safety_flags=record.safety_flags,
        created_at=record.created_at,
        updated_at=_now_iso(),
        phase=record.phase,
        author=record.author,
        linked_proposals=record.linked_proposals,
        linked_entities=record.linked_entities,
        operator_notes=operator_notes or record.operator_notes,
        invalidation_reason=invalidation_reason or record.invalidation_reason,
        archive_reason=archive_reason or record.archive_reason,
    )

    base_vault = vault_dir or DECISION_MEMORY_DIR
    dest_dir = _state_folder(new_state, base_vault)
    dest_dir.mkdir(parents=True, exist_ok=True)

    safe_title = re.sub(r"[^\w\-]", "_", updated.title)[:60]
    filename = f"{updated.decision_id}_{safe_title}.md"
    new_note_path = dest_dir / filename
    new_note_path.write_text(_record_to_markdown(updated), encoding="utf-8")

    out_dir = output_dir or OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    capture_map = _load_capture_map(out_dir)
    if record.decision_id in capture_map:
        old_path_str = capture_map[record.decision_id].get("note_path", "")
        if old_path_str:
            old_path = Path(old_path_str)
            if old_path.exists() and old_path.resolve() != new_note_path.resolve():
                old_path.unlink(missing_ok=True)

    capture_map[updated.decision_id] = {
        "decision_id": updated.decision_id,
        "title": updated.title,
        "state": updated.state,
        "phase": updated.phase,
        "note_path": str(new_note_path),
        "created_at": updated.created_at,
        "updated_at": updated.updated_at,
        "operator_review_status": updated.operator_review_status,
    }
    _save_capture_map(out_dir, capture_map)

    return updated, {
        "decision_id": updated.decision_id,
        "previous_state": record.state,
        "new_state": updated.state,
        "note_path": str(new_note_path),
        "capture_map_updated": True,
        "runtime_modified": False,
        "trading_modified": False,
        "replay_modified": False,
    }


def build_operator_summary(
    output_dir: Path | None = None,
    vault_dir: Path | None = None,
) -> dict[str, Any]:
    """Scan captured proposals and build an operator-facing summary.

    Reads the capture map, scans vault folders, and writes:
    - decision_memory_status.json
    - Updated PROPOSAL_STATUS_MATRIX.md
    """
    out_dir = output_dir or OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    capture_map = _load_capture_map(out_dir)
    base_vault = vault_dir or DECISION_MEMORY_DIR

    state_counts: dict[str, int] = {s: 0 for s in VALID_STATES}
    records_needing_review: list[dict[str, Any]] = []
    all_entries: list[dict[str, Any]] = []

    for decision_id, entry in capture_map.items():
        state = entry.get("state", "DRAFT")
        state_counts[state] = state_counts.get(state, 0) + 1
        all_entries.append(entry)
        if state in ("PROPOSED", "UNDER_REVIEW"):
            records_needing_review.append(entry)

    pending_count = state_counts.get("PROPOSED", 0) + state_counts.get("UNDER_REVIEW", 0)
    ts = _now_iso()

    status: dict[str, Any] = {
        "generated_at": ts,
        "total_records": len(capture_map),
        "state_counts": state_counts,
        "records_needing_operator_attention": len(records_needing_review),
        "pending_review": records_needing_review,
        "next_operator_action": (
            f"{pending_count} record(s) need operator review."
            if pending_count
            else "No records currently require operator attention."
        ),
        "runtime_modified": False,
        "trading_modified": False,
        "replay_modified": False,
        "truth_promoted": False,
    }

    status_json = out_dir / "decision_memory_status.json"
    status_json.write_text(json.dumps(status, indent=2), encoding="utf-8")

    _write_proposal_status_matrix(all_entries, state_counts, ts, base_vault)

    return status


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _derive_review_status(state: str) -> str:
    return {
        "DRAFT":        "PENDING",
        "PROPOSED":     "PENDING",
        "UNDER_REVIEW": "UNDER_REVIEW",
        "ACCEPTED":     "REVIEWED",
        "REJECTED":     "REVIEWED",
        "INVALIDATED":  "REVIEWED",
        "ARCHIVED":     "REVIEWED",
    }.get(state, "PENDING")


def _state_folder(state: str, base: Path) -> Path:
    mapping = {
        "DRAFT":        "CAPTURED_PROPOSALS",
        "PROPOSED":     "CAPTURED_PROPOSALS",
        "UNDER_REVIEW": "CAPTURED_PROPOSALS",
        "ACCEPTED":     "ACCEPTED",
        "REJECTED":     "REJECTED",
        "INVALIDATED":  "INVALIDATED",
        "ARCHIVED":     "ARCHIVED",
    }
    return base / mapping.get(state, "CAPTURED_PROPOSALS")


def _load_capture_map(out_dir: Path) -> dict[str, Any]:
    path = out_dir / "decision_capture_map.json"
    if path.exists():
        try:
            raw = path.read_text(encoding="utf-8")
            return json.loads(raw)
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def _save_capture_map(out_dir: Path, capture_map: dict[str, Any]) -> None:
    path = out_dir / "decision_capture_map.json"
    path.write_text(json.dumps(capture_map, indent=2), encoding="utf-8")


def _write_proposal_status_matrix(
    entries: list[dict[str, Any]],
    state_counts: dict[str, int],
    ts: str,
    base_vault: Path,
) -> None:
    matrix_path = base_vault / "PROPOSAL_STATUS_MATRIX.md"
    matrix_path.parent.mkdir(parents=True, exist_ok=True)

    header_lines = [
        "# Proposal Status Matrix",
        "",
        "phase: 58A",
        "scope: research_only",
        "authority: advisory_only",
        "",
        f"_Last updated: {ts}_",
        "",
        "## Status Matrix",
        "",
        "| decision_id | title | state | operator_review_status | phase | created_at | updated_at |",
        "|---|---|---|---|---|---|---|",
    ]

    if entries:
        for e in sorted(entries, key=lambda x: x.get("created_at", "")):
            row = " | ".join([
                e.get("decision_id", ""),
                e.get("title", ""),
                e.get("state", ""),
                e.get("operator_review_status", ""),
                e.get("phase", ""),
                e.get("created_at", ""),
                e.get("updated_at", ""),
            ])
            header_lines.append(f"| {row} |")
    else:
        header_lines.append("| _(empty — no records captured yet)_ | | | | | | |")

    state_lines = [
        "",
        "## State Counts",
        "",
        "| State | Count |",
        "|---|---|",
    ]
    for state in ("DRAFT", "PROPOSED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "INVALIDATED", "ARCHIVED"):
        state_lines.append(f"| {state} | {state_counts.get(state, 0)} |")

    footer_lines = [
        "",
        "## Safety",
        "",
        "- Runtime behavior changed: No",
        "- Trading runtime modified: No",
        "- Replay logic modified: No",
        "- Runtime repo modified: No",
        "- Truth promoted: No",
        "",
    ]

    matrix_path.write_text(
        "\n".join(header_lines + state_lines + footer_lines),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Module-level run
# ---------------------------------------------------------------------------

def load_decision_record_from_map(
    decision_id: str,
    output_dir: Path | None = None,
) -> "DecisionRecord | None":
    """Load a minimal DecisionRecord from the capture map by decision_id.

    Used by CLI commands that need to reconstruct a record for state transitions.
    Fields not stored in the capture map default to safe empty values.
    Returns None if the decision_id is not found.
    """
    out_dir = output_dir or OUTPUT_DIR
    capture_map = _load_capture_map(out_dir)
    entry = capture_map.get(decision_id)
    if entry is None:
        return None
    return DecisionRecord(
        decision_id=entry["decision_id"],
        title=entry.get("title", ""),
        state=entry.get("state", "DRAFT"),
        source_links=["(loaded via CLI from capture map)"],
        reason="(see original capture note)",
        uncertainty="Not assessed",
        operator_review_status=entry.get("operator_review_status", "PENDING"),
        safety_flags=[],
        created_at=entry.get("created_at", ""),
        updated_at=entry.get("updated_at", ""),
        phase=entry.get("phase", "58B"),
        author="decision_memory_cli",
    )


def run_decision_memory_capture() -> dict[str, Any]:
    """Build operator summary and return status. No records created here."""
    return build_operator_summary()


if __name__ == "__main__":
    result = run_decision_memory_capture()
    print(json.dumps(result, indent=2))
