"""
Hermes operator approval marker parser v1.

Approval-state parsing only. This module detects exact human approval markers
in operator replay approval notes. It never executes commands, never approves
automatically, never calls a model, and never modifies the source project.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from pathlib import Path

from hermes_paths import OBSIDIAN_VAULT
from hermes_utf8_guard import guard_text

OPERATOR_DIR = OBSIDIAN_VAULT / "09_OPERATOR"

INPUT_FILES = {
    "approval_dashboard": OPERATOR_DIR / "REPLAY_APPROVAL_DASHBOARD.md",
    "risk_review": OPERATOR_DIR / "REPLAY_PLAN_RISK_REVIEW.md",
    "approved_plans": OPERATOR_DIR / "APPROVED_REPLAY_PLANS.md",
}

OUTPUT_FILES = {
    "status": OPERATOR_DIR / "OPERATOR_APPROVAL_STATUS.md",
    "guide": OPERATOR_DIR / "APPROVAL_MARKER_GUIDE.md",
}

REQUIRED_SCOPE = "replay-plan-only"
APPROVED_STATUS = "OPERATOR_APPROVED_FOR_REVIEWED_REPLAY_PLAN"

BLOCKED_CLASSIFICATIONS = {"BLOCKED", "REJECT_CANDIDATE"}
BLOCKED_RISK_REASONS = {
    "live trading command",
    "wallet/secret touching",
    "strategy mutation",
    "runtime write",
    "replay logic modification",
    "source project write",
}


@dataclass(frozen=True)
class ApprovalStatus:
    """Per-plan approval marker status."""

    plan_id: str
    approval_detected: bool
    approval_valid: bool
    approved_by: str
    approval_date: str
    approval_scope: str
    approval_notes: str
    effective_status: str
    blockers: tuple[str, ...]
    next_action: str


def _read(path: Path) -> str:
    try:
        return guard_text(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""


def _split_cell(cell: str) -> tuple[str, ...]:
    if not cell:
        return ()
    return tuple(part.strip() for part in cell.split("<br>") if part.strip())


def _plan_rows(markdown: str) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for line in markdown.splitlines():
        if not line.startswith("| ") or line.startswith("| plan_id ") or line.startswith("|---"):
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in line.strip("|").split("|")]
        if len(cells) < 11:
            continue
        rows.append(
            {
                "plan_id": cells[0],
                "weak_signal_id": cells[1],
                "candidate_command": cells[2],
                "risk_level": cells[3],
                "risk_reasons": _split_cell(cells[4]),
                "classification": cells[5],
                "approval_status": cells[6],
                "operator_action_needed": cells[7],
                "evidence_target": cells[8],
                "expected_output": cells[9],
                "blockers": _split_cell(cells[10]),
            }
        )
    return rows


def _exact_marker(pattern: str, text: str) -> str:
    match = re.search(pattern, text, flags=re.MULTILINE)
    if match:
        return match.group(1).strip()
    return ""


def _approval_window(plan_id: str, text: str) -> str:
    """Return text windows near a plan id, excluding generic guide-only text."""
    windows: list[str] = []
    for match in re.finditer(re.escape(plan_id), text):
        start = max(0, match.start() - 300)
        end = min(len(text), match.end() + 1200)
        windows.append(text[start:end])
    return "\n".join(windows)


def _markers_for_plan(plan_id: str, source_text: str) -> dict[str, str]:
    window = _approval_window(plan_id, source_text)
    return {
        "approved_by_operator": _exact_marker(r"^APPROVED_BY_OPERATOR:\s*(YES)\s*$", window),
        "approved_by": _exact_marker(r"^APPROVED_BY:\s*(.+?)\s*$", window),
        "approval_date": _exact_marker(r"^APPROVAL_DATE:\s*(\d{4}-\d{2}-\d{2})\s*$", window),
        "approval_scope": _exact_marker(r"^APPROVAL_SCOPE:\s*(.+?)\s*$", window),
        "approval_notes": _exact_marker(r"^APPROVAL_NOTES:\s*(.+?)\s*$", window),
    }


def _validate_markers(row: dict[str, object], markers: dict[str, str]) -> tuple[bool, tuple[str, ...]]:
    blockers: list[str] = []
    detected = bool(markers["approved_by_operator"])
    if not detected:
        blockers.append("No exact APPROVED_BY_OPERATOR: YES marker found for this plan.")
        return False, tuple(blockers)

    if markers["approved_by_operator"] != "YES":
        blockers.append("APPROVED_BY_OPERATOR marker is not exactly YES.")
    if not markers["approved_by"]:
        blockers.append("Missing APPROVED_BY marker.")
    if not markers["approval_date"]:
        blockers.append("Missing APPROVAL_DATE marker.")
    if markers["approval_scope"] != REQUIRED_SCOPE:
        blockers.append("APPROVAL_SCOPE must be replay-plan-only.")
    if not markers["approval_notes"]:
        blockers.append("Missing APPROVAL_NOTES marker.")

    classification = str(row.get("classification", ""))
    if classification in BLOCKED_CLASSIFICATIONS:
        blockers.append(f"Plan classification remains {classification}.")
    risky = sorted(set(row.get("risk_reasons", ())) & BLOCKED_RISK_REASONS)
    if risky:
        blockers.append("Risk reasons block approval: " + ", ".join(risky))

    return not blockers, tuple(blockers)


def parse_operator_approvals() -> dict[str, object]:
    """Parse approval markers and return per-plan approval status."""
    dashboard = _read(INPUT_FILES["approval_dashboard"])
    risk_review = _read(INPUT_FILES["risk_review"])
    approved = _read(INPUT_FILES["approved_plans"])
    source_text = "\n\n".join([dashboard, risk_review, approved])
    rows = _plan_rows(dashboard)
    statuses: list[ApprovalStatus] = []

    for row in rows:
        plan_id = str(row["plan_id"])
        markers = _markers_for_plan(plan_id, source_text)
        detected = markers["approved_by_operator"] == "YES"
        valid, blockers = _validate_markers(row, markers)
        if valid:
            effective_status = APPROVED_STATUS
            next_action = "Approval marker is valid; command still requires separate operator execution step."
        elif detected:
            effective_status = "NEEDS_REVIEW"
            next_action = "Fix invalid or missing approval fields before this plan can be approved for review."
        else:
            effective_status = "NOT_APPROVED"
            next_action = "Add exact approval marker block only after human review."

        statuses.append(
            ApprovalStatus(
                plan_id=plan_id,
                approval_detected=detected,
                approval_valid=valid,
                approved_by=markers["approved_by"] or "NEEDS_REVIEW",
                approval_date=markers["approval_date"] or "NEEDS_REVIEW",
                approval_scope=markers["approval_scope"] or "NEEDS_REVIEW",
                approval_notes=markers["approval_notes"] or "NEEDS_REVIEW",
                effective_status=effective_status,
                blockers=blockers,
                next_action=next_action,
            )
        )

    valid_count = sum(1 for item in statuses if item.approval_valid)
    detected_count = sum(1 for item in statuses if item.approval_detected)
    invalid_count = detected_count - valid_count
    next_action = "No approval markers detected. Add exact marker block only after operator review."
    if invalid_count:
        next_action = "Fix invalid approval markers before any plan is approved for review."
    if valid_count:
        next_action = "Valid approval marker detected; perform separate execution review before any command run."

    return {
        "statuses": statuses,
        "plans_checked": len(statuses),
        "valid_approvals": valid_count,
        "invalid_approvals": invalid_count,
        "approved_for_review_count": valid_count,
        "next_approval_action": next_action,
        "commands_executed": False,
        "replay_jobs_executed": False,
        "source_project_modified": False,
        "model_called": False,
    }


def _write(path: Path, title: str, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join([f"# {title}", "", *lines, ""]), encoding="utf-8")


def _join(items: tuple[str, ...], empty: str = "None") -> str:
    return "<br>".join(items) if items else empty


def _status_table(statuses: list[ApprovalStatus]) -> list[str]:
    lines = [
        "| plan_id | approval_detected | approval_valid | approved_by | approval_date | approval_scope | approval_notes | effective_status | blockers | next_action |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for item in statuses:
        cells = [
            item.plan_id,
            "YES" if item.approval_detected else "NO",
            "YES" if item.approval_valid else "NO",
            item.approved_by,
            item.approval_date,
            item.approval_scope,
            item.approval_notes,
            item.effective_status,
            _join(item.blockers),
            item.next_action,
        ]
        cells = [cell.replace("|", "\\|") for cell in cells]
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def write_operator_approval_outputs(summary: dict[str, object] | None = None) -> dict[str, object]:
    """Write operator approval status and marker guide."""
    summary = summary if summary is not None else parse_operator_approvals()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    statuses: list[ApprovalStatus] = summary["statuses"]

    common = [
        "## Evidence / Source",
        "",
        "- `09_OPERATOR/REPLAY_APPROVAL_DASHBOARD.md`",
        "- `09_OPERATOR/REPLAY_PLAN_RISK_REVIEW.md`",
        "- `09_OPERATOR/APPROVED_REPLAY_PLANS.md`",
        "",
        "## Safety Status",
        "",
        "- Commands executed: No.",
        "- Replay jobs executed: No.",
        "- Commands approved automatically: No.",
        "- Source project modified: No.",
        "- Runtime behavior changed: No.",
        "- Replay logic changed: No.",
        "- Model called: No.",
        "",
    ]

    status_lines = [
        "## Purpose",
        "",
        "Parse explicit operator approval markers for replay plans without executing commands.",
        "",
        "## Summary",
        "",
        f"- Generated: {ts}",
        f"- plans_checked: {summary['plans_checked']}",
        f"- valid_approvals: {summary['valid_approvals']}",
        f"- invalid_approvals: {summary['invalid_approvals']}",
        f"- approved_for_review_count: {summary['approved_for_review_count']}",
        f"- next_approval_action: {summary['next_approval_action']}",
        "",
        "## Approval Status",
        "",
        *_status_table(statuses),
        "",
        *common,
    ]
    _write(OUTPUT_FILES["status"], "Operator Approval Status", status_lines)

    guide_lines = [
        "## Approval Marker Format",
        "",
        "Place the marker block near the relevant `plan_id` after human review.",
        "",
        "```text",
        "APPROVED_BY_OPERATOR: YES",
        "APPROVED_BY: POOHXYZ",
        "APPROVAL_DATE: YYYY-MM-DD",
        "APPROVAL_SCOPE: replay-plan-only",
        "APPROVAL_NOTES: text",
        "```",
        "",
        "## Rules",
        "",
        "- Approval marker must be exact.",
        "- `APPROVAL_SCOPE` must be `replay-plan-only`.",
        "- Missing approval date means `NEEDS_REVIEW`.",
        "- Missing approved_by means `NEEDS_REVIEW`.",
        "- Risky commands remain blocked even if a marker exists.",
        "- Approval does not execute a command.",
        f"- Valid approval only changes status to `{APPROVED_STATUS}`.",
        "",
        *common,
    ]
    _write(OUTPUT_FILES["guide"], "Approval Marker Guide", guide_lines)

    summary["output_files"] = {name: str(path) for name, path in OUTPUT_FILES.items()}
    return summary


def run_operator_approval(write_outputs: bool = True) -> dict[str, object]:
    """Parse operator approvals and optionally write outputs."""
    summary = parse_operator_approvals()
    if write_outputs:
        summary = write_operator_approval_outputs(summary)
    return summary
