"""
Hermes memory layer v1.

This module checks a fixed set of starter Obsidian memory files and writes one
dashboard report. It does not scan the vault broadly and does not persist
runtime, wallet, strategy, execution, or secret state.
"""

from __future__ import annotations

import datetime
from pathlib import Path

from hermes_paths import OBSIDIAN_VAULT
from hermes_utf8_guard import guard_text

REQUIRED_SECTIONS = (
    "## Purpose",
    "## Evidence / Source",
    "## Confidence",
    "## Uncertainty",
    "## Related Links",
    "## Next Action",
)

STARTER_MEMORY_FILES = (
    OBSIDIAN_VAULT / "00_DASHBOARD" / "OPERATOR_DASHBOARD.md",
    OBSIDIAN_VAULT / "01_FACTS" / "FACTS.md",
    OBSIDIAN_VAULT / "02_HYPOTHESES" / "HYPOTHESES.md",
    OBSIDIAN_VAULT / "03_NON_EDGE" / "NON_EDGE.md",
    OBSIDIAN_VAULT / "08_AI_WORKFLOW" / "AI_WORKFLOW_INDEX.md",
    OBSIDIAN_VAULT / "13_SKILLS" / "SKILLS_INDEX.md",
    OBSIDIAN_VAULT / "90_MASTER_INDEX" / "MASTER_QUANT_OS_INDEX.md",
    OBSIDIAN_VAULT / "90_MASTER_INDEX" / "QUANT_OS_COMPACT_STATE.md",
    OBSIDIAN_VAULT / "90_MASTER_INDEX" / "MODELS.md",
    OBSIDIAN_VAULT / "90_MASTER_INDEX" / "PLAYBOOK.md",
    OBSIDIAN_VAULT / "PHASE_2_REPORT.md",
)

MEMORY_HEALTH_REPORT = OBSIDIAN_VAULT / "00_DASHBOARD" / "MEMORY_HEALTH.md"


def _safe_read(path: Path) -> str:
    try:
        return guard_text(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return ""


def scan_allowed_memory_files(include_reports: bool = True) -> list[Path]:
    """
    Return the fixed allowed memory-file list.

    If include_reports is true, include top-level Markdown files in 10_REPORTS
    only. This is a bounded report folder check, not a broad vault scan.
    """
    files = list(STARTER_MEMORY_FILES)
    if MEMORY_HEALTH_REPORT.exists():
        files.append(MEMORY_HEALTH_REPORT)
    if include_reports:
        reports_dir = OBSIDIAN_VAULT / "10_REPORTS"
        if reports_dir.exists():
            files.extend(sorted(path for path in reports_dir.glob("*.md") if path.is_file()))
    return files


def detect_missing_required_sections(path: Path) -> list[str]:
    """Return required sections missing from one allowed memory file."""
    if not path.exists():
        return list(REQUIRED_SECTIONS)
    text = _safe_read(path)
    return [section for section in REQUIRED_SECTIONS if section not in text]


def memory_health_summary() -> dict[str, object]:
    """Return health data for the fixed allowed memory files."""
    files = scan_allowed_memory_files()
    rows: list[dict[str, object]] = []
    ok = caution = missing = 0
    for path in files:
        exists = path.exists()
        missing_sections = detect_missing_required_sections(path)
        if not exists:
            status = "MISSING"
            missing += 1
        elif missing_sections:
            status = "CAUTION"
            caution += 1
        else:
            status = "OK"
            ok += 1
        rows.append(
            {
                "path": str(path),
                "relative_path": str(path.relative_to(OBSIDIAN_VAULT)),
                "status": status,
                "missing_sections": missing_sections,
            }
        )
    return {
        "files_checked": len(rows),
        "ok": ok,
        "caution": caution,
        "missing": missing,
        "rows": rows,
        "broad_scan": False,
    }


def write_memory_health_report() -> dict[str, object]:
    """Write the bounded memory health report to 00_DASHBOARD/MEMORY_HEALTH.md."""
    summary = memory_health_summary()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# Memory Health",
        "",
        "## Purpose",
        "",
        "Report bounded Hermes memory health for starter Obsidian files and report notes.",
        "",
        "## Evidence / Source",
        "",
        "- Hermes memory layer v1 fixed file list.",
        "- No broad vault scan was performed.",
        "",
        "## Confidence",
        "",
        "Medium for file-section health. This report does not validate research truth.",
        "",
        "## Uncertainty",
        "",
        "- File existence and section checks do not prove claim correctness.",
        "- Runtime evidence remains outside this memory health report.",
        "",
        "## Related Links",
        "",
        "- [[OPERATOR_DASHBOARD]]",
        "- [[QUANT_OS_COMPACT_STATE]]",
        "- [[FACTS]]",
        "- [[HYPOTHESES]]",
        "- [[NON_EDGE]]",
        "",
        "## Health Summary",
        "",
        f"- Timestamp: {ts}",
        f"- Files checked: {summary['files_checked']}",
        f"- OK: {summary['ok']}",
        f"- Caution: {summary['caution']}",
        f"- Missing: {summary['missing']}",
        "- Broad vault scan: No",
        "",
        "## File Results",
        "",
        "| File | Status | Missing Sections |",
        "|---|---|---|",
    ]
    for row in summary["rows"]:
        missing_sections = ", ".join(row["missing_sections"]) if row["missing_sections"] else "-"
        lines.append(f"| `{row['relative_path']}` | {row['status']} | {missing_sections} |")
    lines.extend(
        [
            "",
            "## Next Action",
            "",
            "Review CAUTION or MISSING rows before relying on affected notes.",
            "",
        ]
    )
    MEMORY_HEALTH_REPORT.parent.mkdir(parents=True, exist_ok=True)
    MEMORY_HEALTH_REPORT.write_text("\n".join(lines), encoding="utf-8")
    summary["report_path"] = str(MEMORY_HEALTH_REPORT)
    return summary


def init_session() -> dict:
    """Initialize a lightweight in-session memory store."""
    return {"files_read": []}


def record_file_read(session: dict, path: str) -> None:
    """Record a file read in the provided in-memory session."""
    session.setdefault("files_read", []).append(path)


def get_context_budget_remaining(session: dict, budget: int) -> int:
    """Return remaining file budget for the in-memory session."""
    return max(0, budget - len(session.get("files_read", [])))


def clear_session(session: dict) -> None:
    """Clear the in-memory session store."""
    session.clear()
