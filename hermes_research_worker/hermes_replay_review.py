"""
Hermes replay plan review and operator approval gate v1.

Research approval planning only. This module classifies replay command plans for
operator review, but it never approves commands automatically, never executes
commands, never runs replay jobs, never calls a model, and never modifies the
source project.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from pathlib import Path

from hermes_paths import OBSIDIAN_VAULT
from hermes_utf8_guard import guard_text

REPLAY_DIR = OBSIDIAN_VAULT / "04_REPLAY"
OPERATOR_DIR = OBSIDIAN_VAULT / "09_OPERATOR"

INPUT_FILES = {
    "command_plan": REPLAY_DIR / "REPLAY_COMMAND_PLAN.md",
    "review_queue": OPERATOR_DIR / "REPLAY_PLAN_REVIEW_QUEUE.md",
    "next_action": OPERATOR_DIR / "NEXT_REPLAY_ACTION.md",
}

OUTPUT_FILES = {
    "dashboard": OPERATOR_DIR / "REPLAY_APPROVAL_DASHBOARD.md",
    "approved": OPERATOR_DIR / "APPROVED_REPLAY_PLANS.md",
    "rejected": OPERATOR_DIR / "REJECTED_REPLAY_PLANS.md",
    "risk_review": OPERATOR_DIR / "REPLAY_PLAN_RISK_REVIEW.md",
}

BLOCK_PATTERNS = {
    "live trading command": ("--mode live", "live_runner.py", "crypto_scalper/live_runner.py", "python -m hft.main"),
    "wallet/secret touching": (".env", "wallet", "private", "secret", "token", "key"),
    "strategy mutation": ("strategy", "threshold", "mutate", "optimize bankroll", "risk sizing"),
    "runtime write": ("> runtime", "set-content", "out-file", "write_text", "runtime\\quant_data", "runtime/quant_data"),
    "replay logic modification": ("apply_patch", " tools\\", " tools/", "set-content", "remove-item", "move-item"),
    "source project write": ("git add", "git commit", "copy-item", "new-item", "remove-item", "move-item"),
}

HEAVY_HINTS = (
    "multi_session_runner.py",
    "markov_backtest.py",
    "backtest",
    "full",
    "--all",
    "--days",
    "--recursive",
)


@dataclass(frozen=True)
class ReplayApprovalReview:
    """Operator-facing replay plan approval review record."""

    plan_id: str
    weak_signal_id: str
    candidate_command: str
    risk_level: str
    risk_reasons: tuple[str, ...]
    classification: str
    approval_status: str
    operator_action_needed: str
    evidence_target: str
    expected_output: str
    blockers: tuple[str, ...]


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
        if len(cells) < 12:
            continue
        rows.append(
            {
                "plan_id": cells[0],
                "weak_signal_id": cells[1],
                "related_entity": cells[2],
                "objective": cells[3],
                "candidate_command": cells[4],
                "command_confidence": cells[5],
                "expected_output": cells[6],
                "evidence_quality_target": cells[7],
                "risk_level": cells[8],
                "review_status": cells[9],
                "blockers": _split_cell(cells[10]),
                "next_operator_action": cells[11],
            }
        )
    return rows


def _operator_marker(plan_id: str, text: str) -> bool:
    patterns = [
        rf"{re.escape(plan_id)}\s*[:|-]\s*APPROVED_BY_OPERATOR:\s*YES",
        rf"APPROVED_BY_OPERATOR:\s*YES\s*[:|-]\s*{re.escape(plan_id)}",
    ]
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns)


def _risk_reasons(command: str) -> tuple[str, ...]:
    lower = command.lower()
    reasons: list[str] = []
    for label, patterns in BLOCK_PATTERNS.items():
        for pattern in patterns:
            if pattern.lower() in lower:
                # `tools/foo.py --help` is a read-only review command; do not
                # treat a tools path as replay logic modification by itself.
                if label == "replay logic modification" and "--help" in lower and "python \"tools\\" in lower:
                    continue
                reasons.append(label)
                break
    if any(hint in lower for hint in HEAVY_HINTS) and "--help" not in lower:
        reasons.append("heavy job risk")
    if "--help" in lower and "python" in lower:
        reasons.append("read-only evidence command")
    return tuple(dict.fromkeys(reasons))


def _classification(command: str, reasons: tuple[str, ...], row: dict[str, object]) -> str:
    blocking = {
        "live trading command",
        "wallet/secret touching",
        "strategy mutation",
        "runtime write",
        "replay logic modification",
        "source project write",
    }
    if any(reason in blocking for reason in reasons):
        if "read-only evidence command" in reasons and len(reasons) == 1:
            return "SAFE_TO_REVIEW"
        return "BLOCKED"
    if "NEEDS_OPERATOR_REVIEW" in command:
        return "NEEDS_MORE_CONTEXT"
    if "heavy job risk" in reasons:
        return "NEEDS_MORE_CONTEXT"
    if "read-only evidence command" in reasons:
        return "SAFE_TO_REVIEW"
    if row.get("command_confidence") == "MEDIUM_REVIEW_COMMAND_ONLY":
        return "SAFE_TO_REVIEW"
    return "NEEDS_MORE_CONTEXT"


def _approval_status(plan_id: str, input_text: str) -> str:
    if _operator_marker(plan_id, input_text):
        return "APPROVED_BY_OPERATOR"
    return "NOT_APPROVED"


def _operator_action(classification: str, approval_status: str) -> str:
    if approval_status == "APPROVED_BY_OPERATOR":
        return "Operator approval marker found; still verify exact inputs before any separate execution step."
    if classification == "SAFE_TO_REVIEW":
        return "Review the command, mapped files, and expected output; add APPROVED_BY_OPERATOR: YES only if acceptable."
    if classification == "NEEDS_MORE_CONTEXT":
        return "Add missing context or exact arguments before approval can be considered."
    if classification == "BLOCKED":
        return "Do not run. Remove prohibited behavior or reject the plan."
    return "Reject unless the operator rewrites the plan."


def review_replay_plans() -> dict[str, object]:
    """Classify replay plans without approving or executing anything."""
    command_plan_text = _read(INPUT_FILES["command_plan"])
    review_queue_text = _read(INPUT_FILES["review_queue"])
    next_action_text = _read(INPUT_FILES["next_action"])
    input_text = "\n".join([command_plan_text, review_queue_text, next_action_text])
    rows = _plan_rows(command_plan_text)
    reviews: list[ReplayApprovalReview] = []

    for row in rows:
        command = str(row["candidate_command"])
        reasons = _risk_reasons(command)
        classification = _classification(command, reasons, row)
        approval_status = _approval_status(str(row["plan_id"]), input_text)
        # Never promote to approved classification automatically; approval is
        # represented only in approval_status and requires an explicit marker.
        blockers = tuple(row.get("blockers", ()))
        if approval_status != "APPROVED_BY_OPERATOR":
            blockers = blockers + ("No APPROVED_BY_OPERATOR: YES marker found.",)
        reviews.append(
            ReplayApprovalReview(
                plan_id=str(row["plan_id"]),
                weak_signal_id=str(row["weak_signal_id"]),
                candidate_command=command,
                risk_level=str(row["risk_level"]),
                risk_reasons=reasons or ("No explicit risk reason detected.",),
                classification=classification,
                approval_status=approval_status,
                operator_action_needed=_operator_action(classification, approval_status),
                evidence_target=str(row["evidence_quality_target"]),
                expected_output=str(row["expected_output"]),
                blockers=blockers,
            )
        )

    safe = [item for item in reviews if item.classification == "SAFE_TO_REVIEW"]
    needs = [item for item in reviews if item.classification == "NEEDS_MORE_CONTEXT"]
    blocked = [item for item in reviews if item.classification == "BLOCKED"]
    rejected = [item for item in reviews if item.classification == "REJECT_CANDIDATE"]
    approved = [item for item in reviews if item.approval_status == "APPROVED_BY_OPERATOR"]
    next_review = safe[0] if safe else needs[0] if needs else blocked[0] if blocked else None
    next_operator_review = (
        f"Review {next_review.plan_id} for {next_review.weak_signal_id}; approval status is {next_review.approval_status}."
        if next_review
        else "No replay plans found for review."
    )

    return {
        "reviews": reviews,
        "safe_to_review_items": safe,
        "needs_more_context_items": needs,
        "blocked_items": blocked,
        "rejected_items": rejected,
        "approved_items": approved,
        "plans_reviewed": len(reviews),
        "safe_to_review": len(safe),
        "needs_more_context": len(needs),
        "blocked": len(blocked),
        "rejected": len(rejected),
        "approved_by_operator": len(approved),
        "next_operator_review": next_operator_review,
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


def _review_table(items: list[ReplayApprovalReview]) -> list[str]:
    lines = [
        "| plan_id | weak_signal_id | candidate_command | risk_level | risk_reasons | classification | approval_status | operator_action_needed | evidence_target | expected_output | blockers |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for item in items:
        cells = [
            item.plan_id,
            item.weak_signal_id,
            item.candidate_command,
            item.risk_level,
            _join(item.risk_reasons),
            item.classification,
            item.approval_status,
            item.operator_action_needed,
            item.evidence_target,
            item.expected_output,
            _join(item.blockers),
        ]
        cells = [cell.replace("|", "\\|") for cell in cells]
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def write_replay_review_outputs(summary: dict[str, object] | None = None) -> dict[str, object]:
    """Write replay approval dashboard, approved/rejected lists, and risk review."""
    summary = summary if summary is not None else review_replay_plans()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    reviews: list[ReplayApprovalReview] = summary["reviews"]

    common = [
        "## Evidence / Source",
        "",
        "- `04_REPLAY/REPLAY_COMMAND_PLAN.md`",
        "- `09_OPERATOR/REPLAY_PLAN_REVIEW_QUEUE.md`",
        "- `09_OPERATOR/NEXT_REPLAY_ACTION.md`",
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
        "- Broad drive scan: No.",
        "",
    ]

    dashboard_lines = [
        "## Purpose",
        "",
        "Operator approval gate for replay command plans.",
        "",
        "## Summary",
        "",
        f"- Generated: {ts}",
        f"- plans_reviewed: {summary['plans_reviewed']}",
        f"- safe_to_review: {summary['safe_to_review']}",
        f"- needs_more_context: {summary['needs_more_context']}",
        f"- blocked: {summary['blocked']}",
        f"- rejected: {summary['rejected']}",
        f"- approved_by_operator: {summary['approved_by_operator']}",
        f"- next_operator_review: {summary['next_operator_review']}",
        "",
        "## Approval Rule",
        "",
        "- Hermes never classifies a replay plan as approved automatically.",
        "- Approval requires explicit marker: `APPROVED_BY_OPERATOR: YES`.",
        "",
        "## Review Table",
        "",
        *_review_table(reviews),
        "",
        *common,
    ]
    _write(OUTPUT_FILES["dashboard"], "Replay Approval Dashboard", dashboard_lines)

    approved_lines = [
        "## Approved Replay Plans",
        "",
        "Approval requires explicit marker: `APPROVED_BY_OPERATOR: YES`.",
        "",
    ]
    approved = summary["approved_items"]
    if approved:
        approved_lines.extend(_review_table(approved))
    else:
        approved_lines.append("- No replay plans are approved by operator marker.")
    approved_lines.extend(["", *common])
    _write(OUTPUT_FILES["approved"], "Approved Replay Plans", approved_lines)

    rejected_lines = [
        "## Rejected Replay Plans",
        "",
        "Plans appear here only when classified `REJECT_CANDIDATE` or `BLOCKED`.",
        "",
    ]
    rejected_or_blocked = summary["rejected_items"] + summary["blocked_items"]
    if rejected_or_blocked:
        rejected_lines.extend(_review_table(rejected_or_blocked))
    else:
        rejected_lines.append("- No replay plans are rejected or blocked.")
    rejected_lines.extend(["", *common])
    _write(OUTPUT_FILES["rejected"], "Rejected Replay Plans", rejected_lines)

    risk_lines = [
        "## Risk Review Checks",
        "",
        "- live trading command: block",
        "- wallet/secret touching: block",
        "- strategy mutation: block",
        "- runtime write: block",
        "- replay logic modification: block",
        "- heavy job risk: needs review",
        "- source project write: block",
        "- read-only evidence command: safe to review",
        "",
        "## Risk Review Table",
        "",
        *_review_table(reviews),
        "",
        *common,
    ]
    _write(OUTPUT_FILES["risk_review"], "Replay Plan Risk Review", risk_lines)

    summary["output_files"] = {name: str(path) for name, path in OUTPUT_FILES.items()}
    return summary


def run_replay_review(write_outputs: bool = True) -> dict[str, object]:
    """Review replay plans and optionally write operator dashboard outputs."""
    summary = review_replay_plans()
    if write_outputs:
        summary = write_replay_review_outputs(summary)
    return summary
