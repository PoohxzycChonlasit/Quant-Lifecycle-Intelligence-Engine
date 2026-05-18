"""
hermes_skill_audit.py - deterministic startup and skill usage compliance checks.

The audit is workflow-only. It reads a fixed list of bootstrap, skill, and
compact-state files. It does not scan the vault broadly, call models, or grant
runtime authority.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass
from pathlib import Path

from hermes_paths import BOOTSTRAP, HERMES, OBSIDIAN_VAULT
from hermes_skill_router import DEFAULT_SKILL, ROUTING_RULES


SKILLS_DIR = OBSIDIAN_VAULT / "13_SKILLS"
OPERATOR_DIR = OBSIDIAN_VAULT / "09_OPERATOR"
COMPACT_STATE = OBSIDIAN_VAULT / "90_MASTER_INDEX" / "QUANT_OS_COMPACT_STATE.md"

REQUIRED_STARTUP_FILES = [
    BOOTSTRAP / "START_HERE_FOR_ALL_AGENTS.md",
    BOOTSTRAP / "SKILL.md",
    COMPACT_STATE,
    OBSIDIAN_VAULT / "90_MASTER_INDEX" / "MASTER_QUANT_OS_INDEX.md",
]

STARTUP_PROTOCOL_FILES = [
    BOOTSTRAP / "START_HERE_FOR_ALL_AGENTS.md",
    BOOTSTRAP / "AGENT_STARTUP_PROTOCOL.md",
    BOOTSTRAP / "SKILL.md",
    BOOTSTRAP / "SKILL_ROUTING_PROTOCOL.md",
]

SKILL_FILES = [
    BOOTSTRAP / "SKILL.md",
    SKILLS_DIR / "SKILL.md",
    SKILLS_DIR / "RESEARCH_SKILLS_INDEX.md",
    *[SKILLS_DIR / rule.skill for rule in ROUTING_RULES],
    HERMES / "docs" / "SKILL_STARTUP_LAYER.md",
    HERMES / "docs" / "SKILL_ROUTER.md",
]

REQUIRED_SECTIONS = [
    "purpose",
    "activation trigger",
    "read-first files",
    "inputs",
    "workflow",
    "evidence requirements",
    "output format",
    "failure modes",
    "do-not-touch boundaries",
    "safety rules",
    "next action",
]

PROHIBITED_RUNTIME_CLAIMS = [
    "runtime authority: yes",
    "runtime_authority: true",
    "authorizes runtime changes",
    "authorizes live trading",
    "authorizes strategy mutation",
    "may modify runtime",
    "may modify strategy",
    "can modify runtime",
    "can enable live trading",
    "live trading authority: yes",
    "strategy mutation: yes",
]


@dataclass(frozen=True)
class SkillAuditRecord:
    """Audit result for a single skill file."""

    path: Path
    exists: bool
    missing_sections: tuple[str, ...]
    prohibited_claims: tuple[str, ...]

    @property
    def status(self) -> str:
        if not self.exists:
            return "MISSING"
        if self.missing_sections or self.prohibited_claims:
            return "CAUTION"
        return "OK"


def _read(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(OBSIDIAN_VAULT.parent))
    except ValueError:
        return str(path)


def _has_section(text: str, section: str) -> bool:
    needle = "## " + section.lower()
    return needle in text.lower()


def _prohibited_claims(text: str) -> tuple[str, ...]:
    lower = text.lower()
    return tuple(pattern for pattern in PROHIBITED_RUNTIME_CLAIMS if pattern in lower)


def audit_skill_file(path: Path) -> SkillAuditRecord:
    """Audit one fixed skill file for required sections and unsafe claims."""
    text = _read(path)
    if not text:
        return SkillAuditRecord(path=path, exists=False, missing_sections=tuple(REQUIRED_SECTIONS), prohibited_claims=())
    missing = tuple(section for section in REQUIRED_SECTIONS if not _has_section(text, section))
    prohibited = _prohibited_claims(text)
    return SkillAuditRecord(path=path, exists=True, missing_sections=missing, prohibited_claims=prohibited)


def run_skill_usage_audit(write_outputs: bool = True) -> dict[str, object]:
    """Run the deterministic skill/startup compliance audit."""
    skill_records = [audit_skill_file(path) for path in SKILL_FILES]
    startup_exists = {str(path): path.exists() for path in REQUIRED_STARTUP_FILES}
    bootstrap_skill_exists = (BOOTSTRAP / "SKILL.md").exists()
    obsidian_skill_exists = (SKILLS_DIR / "SKILL.md").exists()
    router_status_exists = (SKILLS_DIR / "SKILL_ROUTER_STATUS.md").exists()
    routing_table_exists = (SKILLS_DIR / "SKILL_ROUTING_TABLE.md").exists()
    compact_text = _read(COMPACT_STATE)
    compact_has_router_summary = "## Skill Router Summary" in compact_text
    startup_protocol_refs_skill = all(
        ("SKILL.md" in _read(path)) for path in STARTUP_PROTOCOL_FILES if path.exists()
    )
    default_skill_ok = DEFAULT_SKILL == "TASK_QUEUE_SKILL.md"

    skills_checked = len(skill_records)
    skills_ok = sum(1 for item in skill_records if item.status == "OK")
    cautions = sum(1 for item in skill_records if item.status == "CAUTION")
    missing = sum(1 for item in skill_records if item.status == "MISSING")

    hard_checks = [
        all(startup_exists.values()),
        bootstrap_skill_exists,
        obsidian_skill_exists,
        router_status_exists,
        routing_table_exists,
        compact_has_router_summary,
        startup_protocol_refs_skill,
        default_skill_ok,
        missing == 0,
        cautions == 0,
    ]
    compliance_status = "COMPLIANT" if all(hard_checks) else "NEEDS_REVIEW"
    next_action = (
        "Continue using deterministic skill routing before task-specific work."
        if compliance_status == "COMPLIANT"
        else "Review missing/caution items before assigning new AI workflow tasks."
    )

    summary: dict[str, object] = {
        "skills_checked": skills_checked,
        "skills_ok": skills_ok,
        "cautions": cautions,
        "missing": missing,
        "startup_compliance_status": compliance_status,
        "next_audit_action": next_action,
        "startup_files": startup_exists,
        "bootstrap_skill_exists": bootstrap_skill_exists,
        "obsidian_skill_exists": obsidian_skill_exists,
        "router_status_exists": router_status_exists,
        "routing_table_exists": routing_table_exists,
        "compact_has_skill_router_summary": compact_has_router_summary,
        "startup_protocol_refs_skill": startup_protocol_refs_skill,
        "default_skill_fallback": DEFAULT_SKILL,
        "default_skill_ok": default_skill_ok,
        "skill_records": skill_records,
        "safety": {
            "runtime_behavior_changed": False,
            "live_behavior_changed": False,
            "model_called": False,
            "broad_vault_scan": False,
            "autonomous_execution": False,
        },
    }
    if write_outputs:
        write_skill_audit_reports(summary)
    return summary


def _record_table(records: list[SkillAuditRecord]) -> list[str]:
    lines = [
        "| file | status | missing_sections | prohibited_claims |",
        "|---|---|---|---|",
    ]
    for item in records:
        missing = ", ".join(item.missing_sections) or "None"
        prohibited = ", ".join(item.prohibited_claims) or "None"
        lines.append(f"| `{_rel(item.path)}` | {item.status} | {missing} | {prohibited} |")
    return lines


def _write(path: Path, title: str, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# " + title + "\n\n" + "\n".join(lines).rstrip() + "\n", encoding="utf-8")


def write_skill_audit_reports(summary: dict[str, object]) -> dict[str, object]:
    """Write Obsidian/operator audit reports."""
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    records: list[SkillAuditRecord] = summary["skill_records"]  # type: ignore[assignment]
    common = [
        "## Safety Confirmation",
        "",
        "- Runtime behavior changed: No.",
        "- Live behavior changed: No.",
        "- Trading repo modified: No.",
        "- Model called: No.",
        "- Broad vault scan run: No.",
        "- Autonomous execution created: No.",
        "",
        "## Next Action",
        "",
        str(summary["next_audit_action"]),
    ]

    audit_lines = [
        "## Purpose",
        "",
        "Audit whether the AI skill startup layer follows required startup and routing discipline.",
        "",
        "## Summary",
        "",
        f"- Generated: {ts}",
        f"- skills_checked: {summary['skills_checked']}",
        f"- skills_ok: {summary['skills_ok']}",
        f"- cautions: {summary['cautions']}",
        f"- missing: {summary['missing']}",
        f"- startup_compliance_status: {summary['startup_compliance_status']}",
        f"- default_skill_fallback: {summary['default_skill_fallback']}",
        "",
        "## Skill File Audit",
        "",
        *_record_table(records),
        "",
        *common,
    ]
    _write(SKILLS_DIR / "SKILL_USAGE_AUDIT.md", "Skill Usage Audit", audit_lines)

    compliance_lines = [
        "## Startup Compliance Checks",
        "",
        f"- Required startup files exist: {'Yes' if all(summary['startup_files'].values()) else 'No'}",  # type: ignore[union-attr]
        f"- Bootstrap SKILL.md exists: {'Yes' if summary['bootstrap_skill_exists'] else 'No'}",
        f"- Obsidian SKILL.md exists: {'Yes' if summary['obsidian_skill_exists'] else 'No'}",
        f"- Skill router status exists: {'Yes' if summary['router_status_exists'] else 'No'}",
        f"- Skill routing table exists: {'Yes' if summary['routing_table_exists'] else 'No'}",
        f"- Compact state includes Skill Router Summary: {'Yes' if summary['compact_has_skill_router_summary'] else 'No'}",
        f"- Startup protocol references SKILL.md: {'Yes' if summary['startup_protocol_refs_skill'] else 'No'}",
        f"- Default fallback is TASK_QUEUE_SKILL.md: {'Yes' if summary['default_skill_ok'] else 'No'}",
        f"- Compliance status: {summary['startup_compliance_status']}",
        "",
        "## Required Startup Files",
        "",
    ]
    for path_str, exists in summary["startup_files"].items():  # type: ignore[union-attr]
        compliance_lines.append(f"- `{_rel(Path(path_str))}`: {'OK' if exists else 'MISSING'}")
    compliance_lines.extend(["", *common])
    _write(SKILLS_DIR / "STARTUP_COMPLIANCE_REPORT.md", "Startup Compliance Report", compliance_lines)

    operator_lines = [
        "## Operator View",
        "",
        f"- startup_compliance_status: {summary['startup_compliance_status']}",
        f"- skills_checked: {summary['skills_checked']}",
        f"- skills_ok: {summary['skills_ok']}",
        f"- cautions: {summary['cautions']}",
        f"- missing: {summary['missing']}",
        f"- next_audit_action: {summary['next_audit_action']}",
        "",
        "## Interpretation",
        "",
        "A compliant status means the documented startup and skill routing layer is present and does not claim runtime authority.",
        "",
        *common,
    ]
    _write(OPERATOR_DIR / "AI_WORKFLOW_COMPLIANCE.md", "AI Workflow Compliance", operator_lines)

    summary["output_files"] = {
        "skill_usage_audit": str(SKILLS_DIR / "SKILL_USAGE_AUDIT.md"),
        "startup_compliance_report": str(SKILLS_DIR / "STARTUP_COMPLIANCE_REPORT.md"),
        "ai_workflow_compliance": str(OPERATOR_DIR / "AI_WORKFLOW_COMPLIANCE.md"),
    }
    return summary


def run_startup_compliance(write_outputs: bool = True) -> dict[str, object]:
    """Alias for the same deterministic audit with startup-oriented output."""
    return run_skill_usage_audit(write_outputs=write_outputs)
