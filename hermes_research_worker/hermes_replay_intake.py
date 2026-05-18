"""
Hermes replay evidence result intake v1.

Research result intake only. This module indexes manually dropped replay result
files and bounded source reports referenced by the replay collection queue. It
never executes replay jobs, never modifies runtime or source-project files,
never promotes facts, and never reads files larger than the size cap fully.
"""

from __future__ import annotations

import csv
import datetime
import json
import re
from dataclasses import dataclass
from pathlib import Path

from hermes_paths import OBSIDIAN_VAULT, SOURCE_PROJECT
from hermes_utf8_guard import guard_text

REPLAY_DIR = OBSIDIAN_VAULT / "04_REPLAY"
OPERATOR_DIR = OBSIDIAN_VAULT / "09_OPERATOR"
MANUAL_RESULTS_DIR = REPLAY_DIR / "manual_results"

SUPPORTED_SUFFIXES = {".md", ".json", ".csv", ".txt"}
SIZE_CAP_BYTES = 2 * 1024 * 1024

INPUT_FILES = {
    "approval_status": OPERATOR_DIR / "OPERATOR_APPROVAL_STATUS.md",
    "command_plan": REPLAY_DIR / "REPLAY_COMMAND_PLAN.md",
    "collection_queue": OPERATOR_DIR / "REPLAY_COLLECTION_QUEUE.md",
}

OUTPUT_FILES = {
    "intake": REPLAY_DIR / "REPLAY_RESULT_INTAKE.md",
    "index": REPLAY_DIR / "REPLAY_RESULT_INDEX.md",
    "classification": REPLAY_DIR / "REPLAY_EVIDENCE_CLASSIFICATION.md",
    "review_queue": OPERATOR_DIR / "REPLAY_RESULT_REVIEW_QUEUE.md",
}


@dataclass(frozen=True)
class ResultRecord:
    """One replay result intake record."""

    result_id: str
    path: str
    source_kind: str
    size_bytes: int
    plan_id: str
    weak_signal_id: str
    related_entity: str
    evidence_type: str
    support: str
    read_status: str
    summary: str
    next_action: str


def _read(path: Path) -> str:
    try:
        return guard_text(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""


def _safe_rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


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
                "weak_signal_id": cells[0],
                "entity": cells[1],
                "report_names": _split_cell(cells[5]),
            }
        )
    return rows


def _plan_rows(markdown: str) -> dict[str, str]:
    weak_to_plan: dict[str, str] = {}
    for line in markdown.splitlines():
        if not line.startswith("| ") or line.startswith("| plan_id ") or line.startswith("|---"):
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in line.strip("|").split("|")]
        if len(cells) >= 2:
            weak_to_plan[cells[1]] = cells[0]
    return weak_to_plan


def ensure_manual_results_dir() -> None:
    """Create manual result drop folder and a small tracked placeholder."""
    MANUAL_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    keep = MANUAL_RESULTS_DIR / ".gitkeep"
    if not keep.exists():
        keep.write_text("Manual replay result drop folder. Do not store secrets here.\n", encoding="utf-8")


def _manual_files() -> list[Path]:
    ensure_manual_results_dir()
    return sorted(
        path
        for path in MANUAL_RESULTS_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES
    )


def _bounded_source_files(queue_rows: list[dict[str, object]]) -> list[Path]:
    """Return report files explicitly referenced by the replay collection queue."""
    seen: dict[str, Path] = {}
    for row in queue_rows:
        for report_name in row["report_names"]:
            path = SOURCE_PROJECT / str(report_name)
            if path.exists() and path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES:
                seen[str(path).lower()] = path
    return sorted(seen.values(), key=lambda item: str(item).lower())


def _read_sample(path: Path, size: int) -> tuple[str, str]:
    if size > SIZE_CAP_BYTES:
        return "", "TOO_LARGE_NEEDS_MANUAL_SUMMARY"
    try:
        if path.suffix.lower() == ".json":
            raw = path.read_text(encoding="utf-8", errors="replace")
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                preview = json.dumps(parsed, ensure_ascii=True, sort_keys=True)[:20000]
            else:
                preview = json.dumps(parsed, ensure_ascii=True)[:20000]
            return guard_text(preview), "READ_SMALL_FILE"
        if path.suffix.lower() == ".csv":
            rows = []
            with path.open("r", encoding="utf-8", errors="replace", newline="") as handle:
                reader = csv.reader(handle)
                for idx, row in enumerate(reader):
                    rows.append(",".join(row))
                    if idx >= 40:
                        break
            return guard_text("\n".join(rows)), "READ_SMALL_FILE"
        return guard_text(path.read_text(encoding="utf-8", errors="replace")[:20000]), "READ_SMALL_FILE"
    except Exception as exc:
        return f"READ_ERROR: {exc}", "NEEDS_REVIEW"


def _detect_plan_id(text: str, filename: str, fallback: str) -> str:
    match = re.search(r"\bRP-\d{3}-WS-\d{3}\b", text + "\n" + filename)
    if match:
        return match.group(0)
    return fallback or "NEEDS_REVIEW"


def _detect_weak_signal_id(text: str, filename: str, fallback: str) -> str:
    match = re.search(r"\bWS-\d{3}\b", text + "\n" + filename)
    if match:
        return match.group(0)
    return fallback or "NEEDS_REVIEW"


def _evidence_type(text: str, filename: str) -> str:
    lower = f"{filename}\n{text}".lower()
    if "oos" in lower or "out-of-sample" in lower:
        return "OOS_RESULT"
    if "replay" in lower or "backtest" in lower or "lifecycle_truth" in lower:
        return "REPLAY_RESULT"
    if any(token in lower for token in ("diagnostic", "probe", "quality", "no_entry", "readiness", "observability")):
        return "DIAGNOSTIC"
    return "UNKNOWN"


def _support(text: str, read_status: str) -> str:
    if read_status == "TOO_LARGE_NEEDS_MANUAL_SUMMARY":
        return "NEEDS_REVIEW"
    lower = text.lower()
    contradict_terms = ("contradicts", "not supported", "invalid", "failed", "reject", "no edge")
    support_terms = ("supports", "validated", "confirmed", "passed", "positive evidence")
    inconclusive_terms = ("inconclusive", "insufficient", "needs evidence", "missing", "unknown")
    if any(term in lower for term in contradict_terms):
        return "CONTRADICTS"
    if any(term in lower for term in support_terms):
        return "SUPPORTS"
    if any(term in lower for term in inconclusive_terms):
        return "INCONCLUSIVE"
    return "NEEDS_REVIEW"


def _source_mapping(queue_rows: list[dict[str, object]], weak_to_plan: dict[str, str]) -> dict[str, dict[str, str]]:
    mapping: dict[str, dict[str, str]] = {}
    for row in queue_rows:
        weak_signal = str(row["weak_signal_id"])
        for report_name in row["report_names"]:
            mapping[str((SOURCE_PROJECT / str(report_name))).lower()] = {
                "weak_signal_id": weak_signal,
                "plan_id": weak_to_plan.get(weak_signal, "NEEDS_REVIEW"),
                "entity": str(row["entity"]),
            }
    return mapping


def build_replay_result_intake() -> dict[str, object]:
    """Index and classify replay result files from bounded intake sources."""
    ensure_manual_results_dir()
    queue_rows = _queue_rows(_read(INPUT_FILES["collection_queue"]))
    weak_to_plan = _plan_rows(_read(INPUT_FILES["command_plan"]))
    source_map = _source_mapping(queue_rows, weak_to_plan)

    candidates: list[tuple[Path, str]] = [(path, "manual_results") for path in _manual_files()]
    candidates.extend((path, "bounded_source_report") for path in _bounded_source_files(queue_rows))

    records: list[ResultRecord] = []
    for idx, (path, source_kind) in enumerate(candidates, 1):
        size = path.stat().st_size
        text, read_status = _read_sample(path, size)
        mapped = source_map.get(str(path).lower(), {})
        filename = path.name
        plan_id = _detect_plan_id(text, filename, mapped.get("plan_id", ""))
        weak_signal_id = _detect_weak_signal_id(text, filename, mapped.get("weak_signal_id", ""))
        related_entity = mapped.get("entity", "NEEDS_REVIEW")
        evidence_type = _evidence_type(text, filename)
        support = _support(text, read_status)
        if read_status == "TOO_LARGE_NEEDS_MANUAL_SUMMARY":
            summary = "File exceeds 2 MB size cap and needs manual summary."
            next_action = "Create a small manual summary in manual_results before classification."
        else:
            summary = f"{evidence_type} / {support}; no fact promotion performed."
            next_action = "Operator should review result and decide whether it can support a future evidence-promotion phase."
        records.append(
            ResultRecord(
                result_id=f"RR-{idx:03d}",
                path=_safe_rel(path, OBSIDIAN_VAULT if source_kind == "manual_results" else SOURCE_PROJECT),
                source_kind=source_kind,
                size_bytes=size,
                plan_id=plan_id,
                weak_signal_id=weak_signal_id,
                related_entity=related_entity,
                evidence_type=evidence_type,
                support=support,
                read_status=read_status,
                summary=summary,
                next_action=next_action,
            )
        )

    classified = [item for item in records if item.evidence_type != "UNKNOWN" and item.read_status != "TOO_LARGE_NEEDS_MANUAL_SUMMARY"]
    supports = [item for item in records if item.support == "SUPPORTS"]
    contradicts = [item for item in records if item.support == "CONTRADICTS"]
    inconclusive = [item for item in records if item.support == "INCONCLUSIVE"]
    needs_review = [item for item in records if item.support == "NEEDS_REVIEW"]
    next_review = records[0] if records else None
    next_result_review = (
        f"Review {next_review.result_id}: {next_review.path}"
        if next_review
        else "No replay result files found. Drop reviewed results into 04_REPLAY/manual_results."
    )

    return {
        "records": records,
        "result_files_found": len(records),
        "classified_results": len(classified),
        "supports_count": len(supports),
        "contradicts_count": len(contradicts),
        "inconclusive_count": len(inconclusive),
        "needs_review_count": len(needs_review),
        "next_result_review": next_result_review,
        "manual_results_dir": str(MANUAL_RESULTS_DIR),
        "commands_executed": False,
        "replay_jobs_executed": False,
        "source_project_modified": False,
        "facts_updated": False,
        "model_called": False,
    }


def _write(path: Path, title: str, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join([f"# {title}", "", *lines, ""]), encoding="utf-8")


def _record_table(records: list[ResultRecord]) -> list[str]:
    lines = [
        "| result_id | path | source_kind | size_bytes | plan_id | weak_signal_id | related_entity | evidence_type | support | read_status | summary | next_action |",
        "|---|---|---|---:|---|---|---|---|---|---|---|---|",
    ]
    for item in records:
        cells = [
            item.result_id,
            item.path,
            item.source_kind,
            str(item.size_bytes),
            item.plan_id,
            item.weak_signal_id,
            item.related_entity,
            item.evidence_type,
            item.support,
            item.read_status,
            item.summary,
            item.next_action,
        ]
        cells = [cell.replace("|", "\\|") for cell in cells]
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def write_replay_result_outputs(summary: dict[str, object] | None = None) -> dict[str, object]:
    """Write replay result intake/index/classification/review queue outputs."""
    summary = summary if summary is not None else build_replay_result_intake()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    records: list[ResultRecord] = summary["records"]
    review_records = [item for item in records if item.support in {"NEEDS_REVIEW", "INCONCLUSIVE", "CONTRADICTS"}]

    common = [
        "## Evidence / Source",
        "",
        "- `09_OPERATOR/OPERATOR_APPROVAL_STATUS.md`",
        "- `04_REPLAY/REPLAY_COMMAND_PLAN.md`",
        "- `09_OPERATOR/REPLAY_COLLECTION_QUEUE.md`",
        "- `04_REPLAY/manual_results`",
        "- Bounded source reports referenced by replay collection queue.",
        "",
        "## Safety Status",
        "",
        "- Replay commands executed: No.",
        "- Replay jobs executed: No.",
        "- Source project modified: No.",
        "- Runtime behavior changed: No.",
        "- Replay logic changed: No.",
        "- FACTS.md updated: No.",
        "- Model called: No.",
        "- Files over 2 MB read fully: No.",
        "",
    ]

    intake_lines = [
        "## Purpose",
        "",
        "Index and classify replay result files produced externally or manually.",
        "",
        "## Manual Drop Folder",
        "",
        f"- `{summary['manual_results_dir']}`",
        "",
        "## Summary",
        "",
        f"- Generated: {ts}",
        f"- result_files_found: {summary['result_files_found']}",
        f"- classified_results: {summary['classified_results']}",
        f"- supports_count: {summary['supports_count']}",
        f"- contradicts_count: {summary['contradicts_count']}",
        f"- inconclusive_count: {summary['inconclusive_count']}",
        f"- needs_review_count: {summary['needs_review_count']}",
        f"- next_result_review: {summary['next_result_review']}",
        "",
        "## Intake Records",
        "",
        *_record_table(records),
        "",
        *common,
    ]
    _write(OUTPUT_FILES["intake"], "Replay Result Intake", intake_lines)

    index_lines = [
        "## Replay Result Index",
        "",
        *_record_table(records),
        "",
        *common,
    ]
    _write(OUTPUT_FILES["index"], "Replay Result Index", index_lines)

    classification_lines = [
        "## Replay Evidence Classification",
        "",
        "Evidence support labels are conservative and do not promote facts automatically.",
        "",
        *_record_table(records),
        "",
        *common,
    ]
    _write(OUTPUT_FILES["classification"], "Replay Evidence Classification", classification_lines)

    review_lines = [
        "## Replay Result Review Queue",
        "",
        f"- queue_count: {len(review_records)}",
        "",
        *_record_table(review_records),
        "",
        "## Rule",
        "",
        "Review queue items require operator review before any future evidence-promotion phase.",
        "",
        *common,
    ]
    _write(OUTPUT_FILES["review_queue"], "Replay Result Review Queue", review_lines)

    summary["output_files"] = {name: str(path) for name, path in OUTPUT_FILES.items()}
    return summary


def run_replay_result_intake(write_outputs: bool = True) -> dict[str, object]:
    """Run replay result intake and optionally write reports."""
    summary = build_replay_result_intake()
    if write_outputs:
        summary = write_replay_result_outputs(summary)
    return summary
