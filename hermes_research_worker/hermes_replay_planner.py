"""
Hermes replay collection planner v1.

Research planning only. This module reads Phase 11 replay mapping outputs and
turns them into operator-reviewed command plans. It never executes replay jobs,
never modifies the source project, never calls a model, and never creates live
trading, wallet, strategy, or runtime-execution commands.
"""

from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from pathlib import Path

from hermes_paths import OBSIDIAN_VAULT, SOURCE_PROJECT
from hermes_utf8_guard import guard_text

REPLAY_DIR = OBSIDIAN_VAULT / "04_REPLAY"
OPERATOR_DIR = OBSIDIAN_VAULT / "09_OPERATOR"

INPUT_FILES = {
    "evidence_map": REPLAY_DIR / "REPLAY_EVIDENCE_MAP.md",
    "requirements": REPLAY_DIR / "WEAK_SIGNAL_REPLAY_REQUIREMENTS.md",
    "collection_queue": OPERATOR_DIR / "REPLAY_COLLECTION_QUEUE.md",
}

OUTPUT_FILES = {
    "command_plan": REPLAY_DIR / "REPLAY_COMMAND_PLAN.md",
    "checklist": REPLAY_DIR / "REPLAY_COLLECTION_CHECKLIST.md",
    "next_action": OPERATOR_DIR / "NEXT_REPLAY_ACTION.md",
    "review_queue": OPERATOR_DIR / "REPLAY_PLAN_REVIEW_QUEUE.md",
}

PROHIBITED_COMMAND_TOKENS = (
    "--mode live",
    "--mode paper",
    "main.py",
    "hft",
    "live_runner",
    ".env",
    "wallet",
    "private",
    "secret",
    "strategy",
    "risk",
    "execution",
)


@dataclass(frozen=True)
class ReplayPlan:
    """Operator-reviewed replay collection command plan."""

    plan_id: str
    weak_signal_id: str
    related_entity: str
    objective: str
    candidate_command: str
    command_confidence: str
    expected_output: str
    evidence_quality_target: str
    risk_level: str
    review_status: str
    blockers: tuple[str, ...]
    next_operator_action: str
    source_files: tuple[str, ...]
    tool_names: tuple[str, ...]
    failure_modes: tuple[str, ...]


def _read(path: Path) -> str:
    try:
        return guard_text(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""


def _split_cell(cell: str) -> tuple[str, ...]:
    if not cell or cell == "NEEDS_EVIDENCE":
        return ()
    return tuple(part.strip() for part in cell.split("<br>") if part.strip())


def _queue_rows(markdown: str) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for line in markdown.splitlines():
        if not line.startswith("| ") or line.startswith("| signal_id ") or line.startswith("|---"):
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in line.strip("|").split("|")]
        if len(cells) < 11:
            continue
        rows.append(
            {
                "signal_id": cells[0],
                "entity": cells[1],
                "priority": int(cells[2]) if cells[2].isdigit() else 0,
                "needed_evidence_type": cells[3],
                "source_folders": _split_cell(cells[4]),
                "report_names": _split_cell(cells[5]),
                "tool_names": _split_cell(cells[6]),
                "test_names": _split_cell(cells[7]),
                "missing_evidence": cells[8],
                "safe_suggestion": cells[9],
                "source": cells[10],
            }
        )
    return rows


def _requirements_claims(markdown: str) -> dict[str, str]:
    claims: dict[str, str] = {}
    current = ""
    for line in markdown.splitlines():
        header = re.match(r"^## (WS-\d+) - ", line)
        if header:
            current = header.group(1)
            continue
        if current and line.startswith("- Claim: "):
            claims[current] = line.replace("- Claim: ", "", 1).strip()
    return claims


def load_replay_queue() -> list[dict[str, object]]:
    """Load replay collection rows from the fixed Phase 11 queue."""
    rows = _queue_rows(_read(INPUT_FILES["collection_queue"]))
    claims = _requirements_claims(_read(INPUT_FILES["requirements"]))
    for row in rows:
        row["claim"] = claims.get(row["signal_id"], "Claim text not found in requirements note.")
    return rows


def _primary_tool(row: dict[str, object]) -> str:
    tools = row.get("tool_names", ())
    if tools:
        return str(tools[0])
    return "NEEDS_OPERATOR_REVIEW"


def _candidate_command(row: dict[str, object]) -> tuple[str, str, str]:
    """Return candidate command, confidence, and expected output."""
    tool = _primary_tool(row)
    if tool == "NEEDS_OPERATOR_REVIEW":
        return (
            "NEEDS_OPERATOR_REVIEW",
            "NEEDS_OPERATOR_REVIEW",
            "Operator must identify the correct offline evidence tool before planning output.",
        )

    # This is a review command, not a replay job. It lets the operator confirm
    # arguments before any evidence-producing command is approved.
    command = (
        f'cd "{SOURCE_PROJECT}" ; '
        f'python "tools\\{tool}" --help'
    )
    expected = (
        "Help/usage text only; after review, operator may approve a separate "
        f"evidence-producing output under runtime/reports or docs/research for {row['signal_id']}."
    )
    return command, "MEDIUM_REVIEW_COMMAND_ONLY", expected


def _risk_level(row: dict[str, object]) -> str:
    command, _, _ = _candidate_command(row)
    lowered = command.lower()
    if any(token in lowered for token in PROHIBITED_COMMAND_TOKENS):
        return "BLOCKED"
    if row.get("entity") in {"NON_EDGE", "NEEDS_ENTITY_REVIEW", "PLAYBOOK"}:
        return "LOW_REVIEW_REQUIRED"
    return "LOW"


def _blockers(row: dict[str, object], command: str) -> tuple[str, ...]:
    blockers = [
        "Replay evidence is missing.",
        "Operator review is required before any evidence-producing command is run.",
        "Exact tool arguments and input files are not confirmed by Hermes.",
    ]
    lowered = command.lower()
    if command == "NEEDS_OPERATOR_REVIEW":
        blockers.append("No safe candidate command could be inferred from mapped tool names.")
    if any(token in lowered for token in PROHIBITED_COMMAND_TOKENS):
        blockers.append("Candidate command contains prohibited runtime/live/secret/risk/strategy token.")
    return tuple(blockers)


def _quality_target(row: dict[str, object]) -> str:
    return (
        "Evidence must cite source reports, selected input files, tool name, run/session identifier, "
        "and explain why the claim remains WEAK_SIGNAL or can move to replay review."
    )


def _objective(row: dict[str, object]) -> str:
    claim = str(row.get("claim", "weak signal"))
    evidence = str(row.get("needed_evidence_type", "replay evidence"))
    return f"Collect operator-approved replay evidence for {row['signal_id']}: {evidence}. Claim: {claim}"


def _failure_modes(row: dict[str, object]) -> tuple[str, ...]:
    return (
        "Command syntax is guessed instead of reviewed.",
        "Evidence-producing replay is run before operator approval.",
        "Raw JSONL/log files are read in bulk.",
        "Runtime, strategy, wallet, risk, or execution code is modified.",
        "Weak signal is treated as validated before evidence review.",
    )


def build_replay_plans() -> dict[str, object]:
    """Build deterministic review-required replay collection plans."""
    rows = load_replay_queue()
    plans: list[ReplayPlan] = []
    for idx, row in enumerate(rows, 1):
        command, confidence, expected = _candidate_command(row)
        risk = _risk_level(row)
        review_status = "BLOCKED" if risk == "BLOCKED" else "REVIEW_REQUIRED"
        next_action = "Review candidate command and mapped files; approve or revise before any replay job."
        if confidence == "NEEDS_OPERATOR_REVIEW":
            next_action = "Operator must identify the correct offline tool and arguments before any command is planned."
        plans.append(
            ReplayPlan(
                plan_id=f"RP-{idx:03d}-{row['signal_id']}",
                weak_signal_id=str(row["signal_id"]),
                related_entity=str(row["entity"]),
                objective=_objective(row),
                candidate_command=command,
                command_confidence=confidence,
                expected_output=expected,
                evidence_quality_target=_quality_target(row),
                risk_level=risk,
                review_status=review_status,
                blockers=_blockers(row, command),
                next_operator_action=next_action,
                source_files=tuple(row.get("report_names", ())),
                tool_names=tuple(row.get("tool_names", ())),
                failure_modes=_failure_modes(row),
            )
        )

    review_required = [plan for plan in plans if plan.review_status == "REVIEW_REQUIRED"]
    high_confidence = [plan for plan in plans if plan.command_confidence == "HIGH"]
    blocked = [plan for plan in plans if plan.review_status == "BLOCKED"]
    next_plan = review_required[0] if review_required else plans[0] if plans else None
    next_action = (
        f"Review {next_plan.plan_id} for {next_plan.weak_signal_id}: {next_plan.next_operator_action}"
        if next_plan
        else "No replay plan is available."
    )
    return {
        "plans": plans,
        "plans_created": len(plans),
        "review_required_count": len(review_required),
        "high_confidence_commands": len(high_confidence),
        "blocked_plans": len(blocked),
        "next_plan": next_plan,
        "next_replay_action": next_action,
        "commands_executed": False,
        "replay_jobs_executed": False,
        "source_project_modified": False,
        "model_called": False,
    }


def _write(path: Path, title: str, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join([f"# {title}", "", *lines, ""]), encoding="utf-8")


def _join(items: tuple[str, ...], empty: str = "NEEDS_OPERATOR_REVIEW") -> str:
    return "<br>".join(items) if items else empty


def _plan_table(plans: list[ReplayPlan]) -> list[str]:
    lines = [
        "| plan_id | weak_signal_id | related_entity | objective | candidate_command | command_confidence | expected_output | evidence_quality_target | risk_level | review_status | blockers | next_operator_action |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for plan in plans:
        cells = [
            plan.plan_id,
            plan.weak_signal_id,
            plan.related_entity,
            plan.objective,
            plan.candidate_command,
            plan.command_confidence,
            plan.expected_output,
            plan.evidence_quality_target,
            plan.risk_level,
            plan.review_status,
            _join(plan.blockers),
            plan.next_operator_action,
        ]
        cells = [cell.replace("|", "\\|") for cell in cells]
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def write_replay_plan_outputs(summary: dict[str, object] | None = None) -> dict[str, object]:
    """Write replay command plan, checklist, next action, and review queue."""
    summary = summary if summary is not None else build_replay_plans()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    plans: list[ReplayPlan] = summary["plans"]
    next_plan: ReplayPlan | None = summary["next_plan"]

    common = [
        "## Evidence / Source",
        "",
        "- `04_REPLAY/REPLAY_EVIDENCE_MAP.md`",
        "- `04_REPLAY/WEAK_SIGNAL_REPLAY_REQUIREMENTS.md`",
        "- `09_OPERATOR/REPLAY_COLLECTION_QUEUE.md`",
        "",
        "## Safety Status",
        "",
        "- Commands executed: No.",
        "- Replay jobs executed: No.",
        "- Source project modified: No.",
        "- Runtime behavior changed: No.",
        "- Replay logic changed: No.",
        "- Model called: No.",
        "- Broad drive scan: No.",
        "",
    ]

    plan_lines = [
        "## Purpose",
        "",
        "Operator-reviewed command planning for replay evidence collection.",
        "",
        "## Summary",
        "",
        f"- Generated: {ts}",
        f"- plans_created: {summary['plans_created']}",
        f"- review_required_count: {summary['review_required_count']}",
        f"- high_confidence_commands: {summary['high_confidence_commands']}",
        f"- blocked_plans: {summary['blocked_plans']}",
        f"- next_replay_action: {summary['next_replay_action']}",
        "",
        "## Command Plan",
        "",
        *_plan_table(plans),
        "",
        "## Rule",
        "",
        "All candidate commands are plans only. REVIEW_REQUIRED means do not run until the operator approves exact arguments and input files.",
        "",
        *common,
    ]
    _write(OUTPUT_FILES["command_plan"], "Replay Command Plan", plan_lines)

    checklist_lines = [
        "## Replay Collection Checklist",
        "",
        "- Confirm the weak signal and objective.",
        "- Confirm source reports or input files.",
        "- Confirm the offline tool and exact arguments.",
        "- Confirm no command uses live, paper runtime, wallet, secret, strategy, risk, or execution paths.",
        "- Confirm expected output location and filename.",
        "- Run only after operator approval.",
        "- Attach produced evidence back to the vault before promotion review.",
        "",
        "## Per-Plan Checklist",
        "",
    ]
    for plan in plans:
        checklist_lines.extend(
            [
                f"### {plan.plan_id}",
                "",
                f"- Weak signal: {plan.weak_signal_id}",
                f"- Review status: {plan.review_status}",
                f"- Candidate command reviewed: No",
                f"- Source files reviewed: No",
                f"- Expected output confirmed: No",
                f"- Operator approved: No",
                "",
            ]
        )
    checklist_lines.extend(common)
    _write(OUTPUT_FILES["checklist"], "Replay Collection Checklist", checklist_lines)

    next_lines = [
        "## Next Replay Action",
        "",
        f"- {summary['next_replay_action']}",
        "",
        "## Next Plan",
        "",
    ]
    if next_plan:
        next_lines.extend(
            [
                f"- plan_id: {next_plan.plan_id}",
                f"- weak_signal_id: {next_plan.weak_signal_id}",
                f"- related_entity: {next_plan.related_entity}",
                f"- command_confidence: {next_plan.command_confidence}",
                f"- review_status: {next_plan.review_status}",
                f"- candidate_command: `{next_plan.candidate_command}`",
                f"- expected_output: {next_plan.expected_output}",
            ]
        )
    else:
        next_lines.append("- No replay plan is available.")
    next_lines.extend(["", *common])
    _write(OUTPUT_FILES["next_action"], "Next Replay Action", next_lines)

    review_lines = [
        "## Replay Plan Review Queue",
        "",
        "Plans are sorted by the Phase 11 replay collection queue order. Every plan requires operator review before execution.",
        "",
        *_plan_table(plans),
        "",
        *common,
    ]
    _write(OUTPUT_FILES["review_queue"], "Replay Plan Review Queue", review_lines)

    summary["output_files"] = {name: str(path) for name, path in OUTPUT_FILES.items()}
    return summary


def run_replay_planner(write_outputs: bool = True) -> dict[str, object]:
    """Build replay collection plans and optionally write outputs."""
    summary = build_replay_plans()
    if write_outputs:
        summary = write_replay_plan_outputs(summary)
    return summary
