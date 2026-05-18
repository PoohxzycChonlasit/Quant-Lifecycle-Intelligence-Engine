"""
Hermes research task queue engine v1.

Advisory research planning only. This module reads fixed dashboard and evidence
summary files, derives deterministic task priorities, and writes operator
dashboard notes. It does not scan the vault broadly, call a model, modify
runtime files, or create runtime instructions.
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
    "research_state": OBSIDIAN_VAULT / "00_DASHBOARD" / "RESEARCH_STATE.md",
    "next_actions": OBSIDIAN_VAULT / "00_DASHBOARD" / "NEXT_BEST_RESEARCH_ACTIONS.md",
    "evidence_summary": OBSIDIAN_VAULT / "11_EVIDENCE_PROMOTION" / "evidence_maturity_summary.md",
}

OUTPUT_FILES = {
    "queue": OPERATOR_DIR / "RESEARCH_TASK_QUEUE.md",
    "scorecard": OPERATOR_DIR / "TASK_UTILITY_SCORECARD.md",
    "blocked": OPERATOR_DIR / "BLOCKED_TASKS.md",
    "completed": OPERATOR_DIR / "COMPLETED_TASKS.md",
    "next_operator_action": OPERATOR_DIR / "NEXT_OPERATOR_ACTION.md",
}

TASK_CATEGORIES = (
    "REPLAY_COLLECTION",
    "OOS_VALIDATION",
    "CONTRADICTION_REVIEW",
    "KNOWLEDGE_CURATION",
    "SEMANTIC_LINKING",
    "MARKET_MEMORY_EXTRACTION",
    "RUNTIME_EVIDENCE_MAPPING",
    "OPERATOR_REVIEW",
)


@dataclass(frozen=True)
class ResearchTask:
    """Advisory research task record."""

    task_id: str
    title: str
    category: str
    related_entity: str
    reason: str
    utility_score: int
    safety_relevance: int
    evidence_needed: str
    dependencies: tuple[str, ...]
    status: str
    next_action: str
    source: str

    def as_dict(self) -> dict[str, object]:
        return {
            "task_id": self.task_id,
            "title": self.title,
            "category": self.category,
            "related_entity": self.related_entity,
            "reason": self.reason,
            "utility_score": self.utility_score,
            "safety_relevance": self.safety_relevance,
            "evidence_needed": self.evidence_needed,
            "dependencies": list(self.dependencies),
            "status": self.status,
            "next_action": self.next_action,
            "source": self.source,
        }


def _read(path: Path) -> str:
    try:
        return guard_text(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""


def _metric(text: str, name: str, default: int = 0) -> int:
    patterns = [
        rf"- \*\*{re.escape(name)}\*\*: ([0-9]+)",
        rf"- {re.escape(name)}: ([0-9]+)",
        rf"- {re.escape(name.replace('_', ' '))}: ([0-9]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))
    return default


def _claim_rows(markdown: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for line in markdown.splitlines():
        if not line.startswith("| ") or line.startswith("| claim ") or line.startswith("|---"):
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in line.strip("|").split("|")]
        if len(cells) < 11:
            continue
        rows.append(
            {
                "claim": cells[0],
                "entity": cells[1],
                "stage": cells[2],
                "score": cells[3],
                "replay": cells[4],
                "oos": cells[5],
                "contradictions": cells[6],
                "confidence": cells[7],
                "next_validation_step": cells[8],
                "uncertainty": cells[9],
                "source_notes": cells[10],
            }
        )
    return rows


def _slug(value: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", value.upper()).strip("_")
    return slug[:32] or "NEEDS_REVIEW"


def _short_claim(claim: str, max_len: int = 96) -> str:
    claim = " ".join(claim.split())
    if len(claim) <= max_len:
        return claim
    return claim[: max_len - 3].rstrip() + "..."


def _score(
    *,
    evidence_value: int,
    safety_relevance: int,
    blocker_severity: int,
    promotion_potential: int,
    contradiction_pressure: int,
    task_age: int,
    dependency_status: int,
    expected_research_impact: int,
    low_risk_high_value: int,
) -> int:
    raw = (
        evidence_value * 2
        + safety_relevance
        + blocker_severity
        + promotion_potential
        + contradiction_pressure
        + task_age
        + dependency_status
        + expected_research_impact * 2
        + low_risk_high_value
    )
    return max(0, min(100, raw))


def collect_task_inputs() -> dict[str, object]:
    """Read fixed Phase 10 inputs and parse deterministic counts."""
    texts = {name: _read(path) for name, path in INPUT_FILES.items()}
    missing_inputs = [name for name, path in INPUT_FILES.items() if not path.exists() or not texts[name]]
    research_state = texts["research_state"]
    evidence_summary = texts["evidence_summary"]
    claims = _claim_rows(evidence_summary)
    weak_claims = [row for row in claims if row["stage"] == "WEAK_SIGNAL"]
    replay_validated = [row for row in claims if row["stage"] == "REPLAY_VALIDATED"]
    fact_candidates = [row for row in claims if row["stage"] == "FACT_CANDIDATE"]
    contradictions = [
        row for row in claims if int(row.get("contradictions", "0") or 0) > 0
    ]

    return {
        "texts": texts,
        "missing_inputs": missing_inputs,
        "claims": claims,
        "weak_claims": weak_claims,
        "replay_validated": replay_validated,
        "fact_candidates": fact_candidates,
        "contradictions": contradictions,
        "fact_count": _metric(research_state, "FACT"),
        "weak_signal_count": _metric(research_state, "WEAK_SIGNAL", len(weak_claims)),
        "oos_needed_count": _metric(research_state, "OOS needed", len(replay_validated)),
    }


def _claim_task_id(prefix: str, row: dict[str, str], idx: int) -> str:
    return f"{prefix}-{idx:03d}-{_slug(row.get('entity', 'ENTITY'))}"


def build_task_queue() -> dict[str, object]:
    """Build deterministic advisory task queue from fixed research inputs."""
    data = collect_task_inputs()
    tasks: list[ResearchTask] = []

    if data["weak_claims"]:
        tasks.append(
            ResearchTask(
                task_id="TQ-REPLAY-000-WEAK-SIGNALS",
                title=f"Collect replay evidence for {len(data['weak_claims'])} weak signals",
                category="REPLAY_COLLECTION",
                related_entity="RESEARCH_OS",
                reason="All current claims are weak signals and cannot mature without replay-backed evidence.",
                utility_score=100,
                safety_relevance=10,
                evidence_needed="Replay-backed evidence summaries tied to each weak-signal claim.",
                dependencies=("Bounded offline replay evidence",),
                status="READY",
                next_action=f"Collect replay evidence for the {len(data['weak_claims'])} weak signals before any promotion.",
                source="RESEARCH_STATE.md; evidence_maturity_summary.md",
            )
        )

    for idx, row in enumerate(data["weak_claims"], 1):
        entity = row.get("entity", "NEEDS_ENTITY_REVIEW")
        claim = row.get("claim", "NEEDS_EVIDENCE")
        category = "REPLAY_COLLECTION"
        if "markov" in claim.lower():
            category = "MARKET_MEMORY_EXTRACTION"
        elif entity in {"NON_EDGE", "NEEDS_ENTITY_REVIEW", "PLAYBOOK"}:
            category = "RUNTIME_EVIDENCE_MAPPING"
        score = min(92, _score(
            evidence_value=18,
            safety_relevance=10 if category == "RUNTIME_EVIDENCE_MAPPING" else 8,
            blocker_severity=12,
            promotion_potential=10,
            contradiction_pressure=0,
            task_age=4,
            dependency_status=10,
            expected_research_impact=16,
            low_risk_high_value=10,
        ))
        tasks.append(
            ResearchTask(
                task_id=_claim_task_id("TQ-REPLAY", row, idx),
                title=f"Collect replay evidence: {_short_claim(claim)}",
                category=category,
                related_entity=entity,
                reason="Claim is a weak signal and cannot be promoted without replay evidence.",
                utility_score=score,
                safety_relevance=10 if category == "RUNTIME_EVIDENCE_MAPPING" else 8,
                evidence_needed="Replay-backed evidence with source path and session/report reference.",
                dependencies=("Bounded offline replay evidence",),
                status="READY",
                next_action="Create or attach replay evidence summary; keep all outputs research-only.",
                source=row.get("source_notes", "evidence_maturity_summary.md"),
            )
        )

    if data["weak_claims"]:
        tasks.append(
            ResearchTask(
                task_id="TQ-KNOWLEDGE-001",
                title="Curate weak-signal evidence notes before promotion review",
                category="KNOWLEDGE_CURATION",
                related_entity="RESEARCH_OS",
                reason="Weak-signal claims need organized evidence references before they can mature.",
                utility_score=_score(
                    evidence_value=12,
                    safety_relevance=7,
                    blocker_severity=8,
                    promotion_potential=7,
                    contradiction_pressure=0,
                    task_age=3,
                    dependency_status=8,
                    expected_research_impact=10,
                    low_risk_high_value=9,
                ),
                safety_relevance=7,
                evidence_needed="Traceable links from weak signals to replay reports or source notes.",
                dependencies=("At least one replay evidence note",),
                status="PENDING",
                next_action="After replay collection, update knowledge notes without promoting facts.",
                source="RESEARCH_STATE.md; NEXT_BEST_RESEARCH_ACTIONS.md",
            )
        )

    if data["replay_validated"]:
        for idx, row in enumerate(data["replay_validated"], 1):
            tasks.append(
                ResearchTask(
                    task_id=_claim_task_id("TQ-OOS", row, idx),
                    title=f"Run OOS validation: {_short_claim(row.get('claim', 'NEEDS_OOS'))}",
                    category="OOS_VALIDATION",
                    related_entity=row.get("entity", "NEEDS_ENTITY_REVIEW"),
                    reason="Replay support exists; OOS validation is required before fact-candidate review.",
                    utility_score=_score(
                        evidence_value=20,
                        safety_relevance=10,
                        blocker_severity=14,
                        promotion_potential=16,
                        contradiction_pressure=0,
                        task_age=5,
                        dependency_status=10,
                        expected_research_impact=18,
                        low_risk_high_value=8,
                    ),
                    safety_relevance=10,
                    evidence_needed="Out-of-sample validation report with replay source linkage.",
                    dependencies=("Replay-validated claim",),
                    status="READY",
                    next_action="Prepare OOS validation report for operator review.",
                    source=row.get("source_notes", "evidence_maturity_summary.md"),
                )
            )
    else:
        tasks.append(
            ResearchTask(
                task_id="TQ-OOS-001",
                title="Prepare OOS validation only after replay validation exists",
                category="OOS_VALIDATION",
                related_entity="RESEARCH_OS",
                reason="No replay-validated claims exist, so OOS validation would be premature.",
                utility_score=30,
                safety_relevance=9,
                evidence_needed="At least one REPLAY_VALIDATED claim.",
                dependencies=("Replay validation",),
                status="BLOCKED",
                next_action="Wait for replay validation before creating OOS tasks.",
                source="RESEARCH_STATE.md; evidence_maturity_summary.md",
            )
        )

    if data["contradictions"]:
        for idx, row in enumerate(data["contradictions"], 1):
            tasks.append(
                ResearchTask(
                    task_id=_claim_task_id("TQ-CONTRA", row, idx),
                    title=f"Review contradiction: {_short_claim(row.get('claim', 'CONTRADICTION'))}",
                    category="CONTRADICTION_REVIEW",
                    related_entity=row.get("entity", "NEEDS_ENTITY_REVIEW"),
                    reason="Contradictions reduce maturity and block promotion.",
                    utility_score=88,
                    safety_relevance=10,
                    evidence_needed="Contradiction resolution note with cited sources.",
                    dependencies=("Conflicting evidence source",),
                    status="READY",
                    next_action="Write contradiction review in the approved vault area.",
                    source=row.get("source_notes", "evidence_maturity_summary.md"),
                )
            )
    else:
        tasks.append(
            ResearchTask(
                task_id="TQ-CONTRA-001",
                title="Open contradiction review when conflicting evidence appears",
                category="CONTRADICTION_REVIEW",
                related_entity="RESEARCH_OS",
                reason="No contradiction rows are currently present.",
                utility_score=22,
                safety_relevance=8,
                evidence_needed="Contradictory evidence source.",
                dependencies=("Detected contradiction",),
                status="BLOCKED",
                next_action="Monitor future evidence reports for contradictions.",
                source="evidence_maturity_summary.md",
            )
        )

    tasks.extend(
        [
            ResearchTask(
                task_id="TQ-SEMANTIC-001",
                title="Refresh semantic link health after new evidence notes",
                category="SEMANTIC_LINKING",
                related_entity="RESEARCH_OS",
                reason="New evidence notes should remain discoverable without a broad vault scan.",
                utility_score=58,
                safety_relevance=6,
                evidence_needed="New or changed allowed starter/dashboard/evidence notes.",
                dependencies=("New research notes",),
                status="PENDING",
                next_action="Run bounded semantic health after evidence notes are added.",
                source="NEXT_BEST_RESEARCH_ACTIONS.md",
            ),
            ResearchTask(
                task_id="TQ-OPERATOR-001",
                title="Operator review after replay evidence is attached",
                category="OPERATOR_REVIEW",
                related_entity="RESEARCH_OS",
                reason="Promotion gates require operator review before fact movement.",
                utility_score=48,
                safety_relevance=10,
                evidence_needed="Replay/OOS evidence and fact-candidate report.",
                dependencies=("Replay evidence", "OOS evidence for fact candidates"),
                status="BLOCKED" if not data["fact_candidates"] else "NEEDS_REVIEW",
                next_action="Review fact candidates only after strict gates pass.",
                source="RESEARCH_STATE.md",
            ),
        ]
    )

    tasks = sorted(
        tasks,
        key=lambda task: (
            0 if task.status == "READY" else 1 if task.status == "PENDING" else 2,
            -task.utility_score,
            task.task_id,
        ),
    )

    ready = [task for task in tasks if task.status == "READY"]
    blocked = [task for task in tasks if task.status == "BLOCKED"]
    completed = [task for task in tasks if task.status == "DONE"]
    highest = ready[0] if ready else tasks[0] if tasks else None
    next_action = highest.next_action if highest else "No advisory task is available."

    return {
        "tasks": tasks,
        "ready_tasks": ready,
        "blocked_tasks": blocked,
        "completed_tasks": completed,
        "highest_utility_task": highest,
        "next_operator_action": next_action,
        "total_tasks": len(tasks),
        "missing_inputs": data["missing_inputs"],
        "broad_scan": False,
        "model_called": False,
        "runtime_instructions_created": False,
    }


def _write(path: Path, title: str, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join([f"# {title}", "", *lines, ""]), encoding="utf-8")


def _task_table(tasks: list[ResearchTask]) -> list[str]:
    lines = [
        "| task_id | title | category | related_entity | utility_score | safety_relevance | status | evidence_needed | dependencies | next_action | source |",
        "|---|---|---|---|---:|---:|---|---|---|---|---|",
    ]
    for task in tasks:
        deps = ", ".join(task.dependencies) if task.dependencies else "None"
        safe_cells = [
            task.task_id,
            task.title,
            task.category,
            task.related_entity,
            str(task.utility_score),
            str(task.safety_relevance),
            task.status,
            task.evidence_needed,
            deps,
            task.next_action,
            task.source,
        ]
        safe_cells = [cell.replace("|", "\\|") for cell in safe_cells]
        lines.append("| " + " | ".join(safe_cells) + " |")
    return lines


def write_task_queue_outputs(queue: dict[str, object] | None = None) -> dict[str, object]:
    """Write operator dashboard queue outputs."""
    queue = queue if queue is not None else build_task_queue()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    tasks: list[ResearchTask] = queue["tasks"]
    ready: list[ResearchTask] = queue["ready_tasks"]
    blocked: list[ResearchTask] = queue["blocked_tasks"]
    completed: list[ResearchTask] = queue["completed_tasks"]
    highest: ResearchTask | None = queue["highest_utility_task"]

    common = [
        "## Evidence / Source",
        "",
        "- `00_DASHBOARD/RESEARCH_STATE.md`",
        "- `00_DASHBOARD/NEXT_BEST_RESEARCH_ACTIONS.md`",
        "- `11_EVIDENCE_PROMOTION/evidence_maturity_summary.md`",
        "",
        "## Safety Status",
        "",
        "- Queue authority: advisory only.",
        "- Runtime behavior changed: No.",
        "- Live behavior changed: No.",
        "- Model called: No.",
        "- Broad vault scan: No.",
        "- Runtime instructions created: No.",
        "",
    ]

    queue_lines = [
        "## Purpose",
        "",
        "Deterministic advisory task queue for operator research planning.",
        "",
        "## Summary",
        "",
        f"- Generated: {ts}",
        f"- total_tasks: {queue['total_tasks']}",
        f"- ready_tasks: {len(ready)}",
        f"- blocked_tasks: {len(blocked)}",
        f"- completed_tasks: {len(completed)}",
        f"- highest_utility_task: {highest.task_id if highest else 'NONE'}",
        f"- next_operator_action: {queue['next_operator_action']}",
        "",
        "## Queue",
        "",
        *_task_table(tasks),
        "",
        *common,
    ]
    _write(OUTPUT_FILES["queue"], "Research Task Queue", queue_lines)

    scorecard_lines = [
        "## Utility Scoring Inputs",
        "",
        "- evidence value",
        "- safety relevance",
        "- blocker severity",
        "- promotion potential",
        "- contradiction pressure",
        "- task age",
        "- dependency status",
        "- expected research impact",
        "- low-risk/high-value preference",
        "",
        "## Scorecard",
        "",
        *_task_table(tasks),
        "",
        "## Interpretation",
        "",
        "Higher scores indicate advisory research tasks with stronger evidence value, safety relevance, and promotion-gate utility.",
        "",
        *common,
    ]
    _write(OUTPUT_FILES["scorecard"], "Task Utility Scorecard", scorecard_lines)

    blocked_lines = [
        "## Blocked Tasks",
        "",
        *_task_table(blocked),
        "",
        "## Rule",
        "",
        "Tasks are blocked when required evidence or dependencies are missing.",
        "",
        *common,
    ]
    _write(OUTPUT_FILES["blocked"], "Blocked Tasks", blocked_lines)

    completed_lines = [
        "## Completed Tasks",
        "",
    ]
    if completed:
        completed_lines.extend(_task_table(completed))
    else:
        completed_lines.append("- No tasks are marked DONE because no completion evidence/source was supplied.")
    completed_lines.extend(["", "## Rule", "", "Never mark a task complete without evidence/source.", "", *common])
    _write(OUTPUT_FILES["completed"], "Completed Tasks", completed_lines)

    next_lines = [
        "## Next Operator Action",
        "",
        f"- {queue['next_operator_action']}",
        "",
        "## Highest Utility Task",
        "",
    ]
    if highest:
        next_lines.extend(
            [
                f"- task_id: {highest.task_id}",
                f"- title: {highest.title}",
                f"- category: {highest.category}",
                f"- utility_score: {highest.utility_score}",
                f"- status: {highest.status}",
                f"- evidence_needed: {highest.evidence_needed}",
                f"- source: {highest.source}",
            ]
        )
    else:
        next_lines.append("- NONE")
    next_lines.extend(["", *common])
    _write(OUTPUT_FILES["next_operator_action"], "Next Operator Action", next_lines)

    queue["output_files"] = {name: str(path) for name, path in OUTPUT_FILES.items()}
    return queue


def run_task_queue(write_outputs: bool = True) -> dict[str, object]:
    """Build advisory task queue and optionally write operator dashboards."""
    queue = build_task_queue()
    if write_outputs:
        queue = write_task_queue_outputs(queue)
    return queue
