"""
hermes_compact_state.py — Read and light-update for QUANT_OS_COMPACT_STATE.md.

The only file this module is permitted to write is:
    obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md

It adds or replaces a section titled exactly:
    ## Last Hermes Scaffold Dry-Run

No update is performed during import or dry-run unless --update-compact-state
is explicitly passed on the CLI.
"""

import datetime
from pathlib import Path

from hermes_paths import COMPACT_STATE_FILE
from hermes_utf8_guard import guard_text

# Section heading that Hermes owns in the compact state file.
_HERMES_SECTION_HEADING = "## Last Hermes Scaffold Dry-Run"
_KNOWLEDGE_SECTION_HEADING = "## Knowledge Summary"
_MEMORY_SECTION_HEADING = "## Memory Health Summary"
_SEMANTIC_SECTION_HEADING = "## Semantic Linking Summary"
_EVIDENCE_SECTION_HEADING = "## Evidence Promotion Summary"
_RESEARCH_STATE_SECTION_HEADING = "## Research State Summary"
_TASK_QUEUE_SECTION_HEADING = "## Task Queue Summary"
_REPLAY_EVIDENCE_SECTION_HEADING = "## Replay Evidence Mapping Summary"
_REPLAY_PLAN_SECTION_HEADING = "## Replay Collection Plan Summary"
_REPLAY_APPROVAL_SECTION_HEADING = "## Replay Approval Summary"
_OPERATOR_APPROVAL_SECTION_HEADING = "## Operator Approval Summary"
_REPLAY_RESULT_INTAKE_SECTION_HEADING = "## Replay Result Intake Summary"
_SKILL_ROUTER_SECTION_HEADING = "## Skill Router Summary"
_SKILL_AUDIT_SECTION_HEADING = "## Skill Audit Summary"


def read_compact_state() -> str:
    """
    Read QUANT_OS_COMPACT_STATE.md and return its contents as a string.

    Returns an empty string if the file does not exist or cannot be read.
    """
    path: Path = COMPACT_STATE_FILE
    if not path.exists():
        return ""
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
        return guard_text(raw)
    except Exception as exc:
        print(f"[hermes_compact_state] WARNING: could not read compact state: {exc}")
        return ""


def build_dry_run_update(
    check_results: dict | None = None,
    timestamp: str | None = None,
) -> str:
    """
    Build the Markdown section string for the Last Hermes Scaffold Dry-Run entry.

    `check_results` is an optional dict of label→status strings.
    Returns the section as a string; does NOT write anything.
    """
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _HERMES_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        "- **Mode**: dry-run (no model called, no Telegram, no autonomous loop)",
        "- **Runtime behavior changed**: No",
        "- **Live behavior changed**: No",
        "- **Secrets touched**: No",
    ]
    if check_results:
        lines.append("")
        lines.append("### Path / File Checks")
        for label, status in check_results.items():
            lines.append(f"- {label}: {status}")
    lines.append("")
    return "\n".join(lines)


def update_compact_state(new_section: str) -> bool:
    """
    Write `new_section` into COMPACT_STATE_FILE, replacing any existing
    _HERMES_SECTION_HEADING block or appending if not present.

    Returns True on success, False on failure.
    MUST NOT be called from dry-run path unless --update-compact-state is passed.
    """
    path: Path = COMPACT_STATE_FILE
    try:
        existing = read_compact_state()

        updated = _replace_or_append_section(existing, _HERMES_SECTION_HEADING, new_section)
        path.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Compact state updated: {path}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update compact state: {exc}")
        return False


def _replace_or_append_section(existing: str, heading: str, new_section: str) -> str:
    """Replace a named second-level section or append it if absent."""
    section = new_section.strip("\n")
    if heading not in section:
        section = heading + "\n\n" + section

    if heading not in existing:
        return existing.rstrip("\n") + "\n\n" + section + "\n"

    before, after_raw = existing.split(heading, 1)
    next_section_idx = after_raw.find("\n## ", 1)
    after = "" if next_section_idx == -1 else after_raw[next_section_idx:]
    return before.rstrip("\n") + "\n\n" + section + "\n" + after


def build_knowledge_summary_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Knowledge Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    counts = summary.get("counts", {})
    lines = [
        _KNOWLEDGE_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **Files checked**: {summary.get('files_checked', 0)}",
        f"- **OK**: {counts.get('OK', 0)}",
        f"- **Caution**: {counts.get('CAUTION', 0)}",
        f"- **Missing**: {counts.get('MISSING', 0)}",
        "- **Facts require evidence**: Yes",
        "- **Hypotheses remain hypotheses**: Yes",
    ]
    for item in summary.get("files", []):
        lines.append(f"- {item.get('name')}: {item.get('status')}")
    lines.append("")
    return "\n".join(lines)


def build_memory_health_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Memory Health Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _MEMORY_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **Files checked**: {summary.get('files_checked', 0)}",
        f"- **OK**: {summary.get('ok', 0)}",
        f"- **Caution**: {summary.get('caution', 0)}",
        f"- **Missing**: {summary.get('missing', 0)}",
        f"- **Broad vault scan**: {'Yes' if summary.get('broad_scan') else 'No'}",
        f"- **Report**: {summary.get('report_path', 'not written')}",
        "",
    ]
    return "\n".join(lines)


def build_semantic_linking_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Semantic Linking Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _SEMANTIC_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **note_count**: {summary.get('note_count', 0)}",
        f"- **linked_notes**: {summary.get('linked_notes', 0)}",
        f"- **orphan_notes**: {summary.get('orphan_notes', 0)}",
        f"- **entity_count**: {summary.get('entity_count', 0)}",
        f"- **duplicate_candidates**: {summary.get('duplicate_candidates', 0)}",
        f"- **coverage_ratio**: {summary.get('coverage_ratio', 0)}",
        f"- **Broad vault scan**: {'Yes' if summary.get('broad_scan') else 'No'}",
        f"- **Model called**: {'Yes' if summary.get('model_called') else 'No'}",
        "",
    ]
    return "\n".join(lines)


def build_evidence_promotion_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Evidence Promotion Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _EVIDENCE_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **total_claims**: {summary.get('total_claims', 0)}",
        f"- **weak_signals**: {summary.get('weak_signals', 0)}",
        f"- **replay_validated**: {summary.get('replay_validated', 0)}",
        f"- **oos_needed**: {summary.get('oos_needed', 0)}",
        f"- **fact_candidates**: {summary.get('fact_candidates', 0)}",
        f"- **facts**: {summary.get('facts', 0)}",
        f"- **highest_priority_validation**: {summary.get('highest_priority_validation', 'NEEDS_EVIDENCE')}",
        "- **FACTS.md automatically modified**: No",
        "- **Model called**: No",
        "",
    ]
    return "\n".join(lines)


def build_research_state_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Research State Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    next_actions = summary.get("next_best_actions", [])
    next_best_action = next_actions[0] if next_actions else "NEEDS_EVIDENCE"
    lines = [
        _RESEARCH_STATE_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **phase**: {summary.get('phase', 'unknown')}",
        f"- **maturity_score**: {summary.get('maturity_score', 0)}",
        f"- **fact_count**: {summary.get('fact_count', 0)}",
        f"- **weak_signal_count**: {summary.get('weak_signal_count', 0)}",
        f"- **active_blocker_count**: {len(summary.get('active_blockers', []))}",
        f"- **next_best_action**: {next_best_action}",
        "- **Derived state only**: Yes",
        "- **Model called**: No",
        "",
    ]
    return "\n".join(lines)


def build_task_queue_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Task Queue Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    highest = summary.get("highest_utility_task")
    if hasattr(highest, "task_id"):
        highest_label = f"{highest.task_id}: {highest.title}"
    elif isinstance(highest, dict):
        highest_label = f"{highest.get('task_id', 'NONE')}: {highest.get('title', 'No title')}"
    else:
        highest_label = "NONE"
    lines = [
        _TASK_QUEUE_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **total_tasks**: {summary.get('total_tasks', 0)}",
        f"- **ready_tasks**: {len(summary.get('ready_tasks', []))}",
        f"- **blocked_tasks**: {len(summary.get('blocked_tasks', []))}",
        f"- **highest_utility_task**: {highest_label}",
        f"- **next_operator_action**: {summary.get('next_operator_action', 'No advisory task is available.')}",
        "- **Queue authority**: advisory only",
        "- **Runtime behavior changed**: No",
        "- **Model called**: No",
        "",
    ]
    return "\n".join(lines)


def build_replay_evidence_mapping_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Replay Evidence Mapping Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    highest = summary.get("highest_priority_replay_mapping")
    if hasattr(highest, "signal_id"):
        highest_label = f"{highest.signal_id}: {highest.needed_evidence_type}"
    elif isinstance(highest, dict):
        highest_label = f"{highest.get('signal_id', 'NONE')}: {highest.get('needed_evidence_type', 'No mapping')}"
    else:
        highest_label = "NONE"
    lines = [
        _REPLAY_EVIDENCE_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **weak_signals_mapped**: {summary.get('weak_signals_mapped', 0)}",
        f"- **missing_replay_evidence**: {summary.get('missing_replay_evidence', 0)}",
        f"- **replay_collection_queue_count**: {summary.get('replay_collection_queue_count', 0)}",
        f"- **highest_priority_replay_mapping**: {highest_label}",
        "- **Replay jobs executed**: No",
        "- **Source project modified**: No",
        "- **Model called**: No",
        "",
    ]
    return "\n".join(lines)


def build_replay_collection_plan_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Replay Collection Plan Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _REPLAY_PLAN_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **plans_created**: {summary.get('plans_created', 0)}",
        f"- **review_required_count**: {summary.get('review_required_count', 0)}",
        f"- **high_confidence_commands**: {summary.get('high_confidence_commands', 0)}",
        f"- **blocked_plans**: {summary.get('blocked_plans', 0)}",
        f"- **next_replay_action**: {summary.get('next_replay_action', 'No replay plan is available.')}",
        "- **Commands executed**: No",
        "- **Replay jobs executed**: No",
        "- **Source project modified**: No",
        "- **Model called**: No",
        "",
    ]
    return "\n".join(lines)


def build_replay_approval_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Replay Approval Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _REPLAY_APPROVAL_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **plans_reviewed**: {summary.get('plans_reviewed', 0)}",
        f"- **safe_to_review**: {summary.get('safe_to_review', 0)}",
        f"- **needs_more_context**: {summary.get('needs_more_context', 0)}",
        f"- **blocked**: {summary.get('blocked', 0)}",
        f"- **approved_by_operator**: {summary.get('approved_by_operator', 0)}",
        f"- **next_operator_review**: {summary.get('next_operator_review', 'No replay plans found for review.')}",
        "- **Commands approved automatically**: No",
        "- **Commands executed**: No",
        "- **Replay jobs executed**: No",
        "- **Source project modified**: No",
        "",
    ]
    return "\n".join(lines)


def build_operator_approval_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Operator Approval Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _OPERATOR_APPROVAL_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **plans_checked**: {summary.get('plans_checked', 0)}",
        f"- **valid_approvals**: {summary.get('valid_approvals', 0)}",
        f"- **invalid_approvals**: {summary.get('invalid_approvals', 0)}",
        f"- **approved_for_review_count**: {summary.get('approved_for_review_count', 0)}",
        f"- **next_approval_action**: {summary.get('next_approval_action', 'No approval markers detected.')}",
        "- **Commands executed**: No",
        "- **Replay jobs executed**: No",
        "- **Automatic approval**: No",
        "- **Source project modified**: No",
        "",
    ]
    return "\n".join(lines)


def build_replay_result_intake_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Replay Result Intake Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _REPLAY_RESULT_INTAKE_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **result_files_found**: {summary.get('result_files_found', 0)}",
        f"- **classified_results**: {summary.get('classified_results', 0)}",
        f"- **supports_count**: {summary.get('supports_count', 0)}",
        f"- **contradicts_count**: {summary.get('contradicts_count', 0)}",
        f"- **inconclusive_count**: {summary.get('inconclusive_count', 0)}",
        f"- **needs_review_count**: {summary.get('needs_review_count', 0)}",
        f"- **next_result_review**: {summary.get('next_result_review', 'No replay results found for review.')}",
        "- **Replay jobs executed**: No",
        "- **Source project modified**: No",
        "- **FACTS.md updated**: No",
        "- **Model called**: No",
        "",
    ]
    return "\n".join(lines)


def build_skill_router_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Skill Router Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _SKILL_ROUTER_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **total_skills**: {summary.get('total_skills', 0)}",
        f"- **routing_rules**: {summary.get('routing_rules', 0)}",
        f"- **default_skill**: {summary.get('default_skill', 'TASK_QUEUE_SKILL.md')}",
        f"- **last_status**: {summary.get('last_status', 'UNKNOWN')}",
        "- **Exactly one primary skill**: Yes",
        "- **Supporting skill limit**: 2",
        "- **Broad vault scan**: No",
        "- **Runtime behavior changed**: No",
        "- **Model called**: No",
        "",
    ]
    return "\n".join(lines)


def build_skill_audit_section(summary: dict, timestamp: str | None = None) -> str:
    """Build the compact-state Skill Audit Summary section."""
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _SKILL_AUDIT_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        f"- **skills_checked**: {summary.get('skills_checked', 0)}",
        f"- **skills_ok**: {summary.get('skills_ok', 0)}",
        f"- **cautions**: {summary.get('cautions', 0)}",
        f"- **missing**: {summary.get('missing', 0)}",
        f"- **startup_compliance_status**: {summary.get('startup_compliance_status', 'UNKNOWN')}",
        f"- **next_audit_action**: {summary.get('next_audit_action', 'Run --skill-audit.')}",
        "- **Broad vault scan**: No",
        "- **Runtime behavior changed**: No",
        "- **Model called**: No",
        "",
    ]
    return "\n".join(lines)


def update_phase6_summaries(
    knowledge_summary: dict | None = None,
    memory_summary: dict | None = None,
) -> bool:
    """Update compact state with Phase 6 summaries only when data is supplied."""
    try:
        existing = read_compact_state()
        updated = existing
        if knowledge_summary is not None:
            updated = _replace_or_append_section(
                updated,
                _KNOWLEDGE_SECTION_HEADING,
                build_knowledge_summary_section(knowledge_summary),
            )
        if memory_summary is not None:
            updated = _replace_or_append_section(
                updated,
                _MEMORY_SECTION_HEADING,
                build_memory_health_section(memory_summary),
            )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Phase 6 summaries updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update Phase 6 summaries: {exc}")
        return False


def update_semantic_linking_summary(summary: dict) -> bool:
    """Update compact state with the Phase 7 semantic linking summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _SEMANTIC_SECTION_HEADING,
            build_semantic_linking_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Semantic linking summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update semantic linking summary: {exc}")
        return False


def update_evidence_promotion_summary(summary: dict) -> bool:
    """Update compact state with the Phase 8 evidence promotion summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _EVIDENCE_SECTION_HEADING,
            build_evidence_promotion_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Evidence promotion summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update evidence promotion summary: {exc}")
        return False


def update_research_state_summary(summary: dict) -> bool:
    """Update compact state with the Phase 9 research state summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _RESEARCH_STATE_SECTION_HEADING,
            build_research_state_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Research state summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update research state summary: {exc}")
        return False


def update_task_queue_summary(summary: dict) -> bool:
    """Update compact state with the Phase 10 task queue summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _TASK_QUEUE_SECTION_HEADING,
            build_task_queue_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Task queue summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update task queue summary: {exc}")
        return False


def update_replay_evidence_mapping_summary(summary: dict) -> bool:
    """Update compact state with the Phase 11 replay evidence mapping summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _REPLAY_EVIDENCE_SECTION_HEADING,
            build_replay_evidence_mapping_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Replay evidence mapping summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update replay evidence mapping summary: {exc}")
        return False


def update_replay_collection_plan_summary(summary: dict) -> bool:
    """Update compact state with the Phase 12 replay collection plan summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _REPLAY_PLAN_SECTION_HEADING,
            build_replay_collection_plan_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Replay collection plan summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update replay collection plan summary: {exc}")
        return False


def update_replay_approval_summary(summary: dict) -> bool:
    """Update compact state with the Phase 13 replay approval summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _REPLAY_APPROVAL_SECTION_HEADING,
            build_replay_approval_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Replay approval summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update replay approval summary: {exc}")
        return False


def update_operator_approval_summary(summary: dict) -> bool:
    """Update compact state with the Phase 14 operator approval summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _OPERATOR_APPROVAL_SECTION_HEADING,
            build_operator_approval_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Operator approval summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update operator approval summary: {exc}")
        return False


def update_replay_result_intake_summary(summary: dict) -> bool:
    """Update compact state with the Phase 15 replay result intake summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _REPLAY_RESULT_INTAKE_SECTION_HEADING,
            build_replay_result_intake_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Replay result intake summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update replay result intake summary: {exc}")
        return False


def update_skill_router_summary(summary: dict) -> bool:
    """Update compact state with the Phase 17 skill router summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _SKILL_ROUTER_SECTION_HEADING,
            build_skill_router_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Skill router summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update skill router summary: {exc}")
        return False


def update_skill_audit_summary(summary: dict) -> bool:
    """Update compact state with the Phase 18 skill audit summary."""
    try:
        existing = read_compact_state()
        updated = _replace_or_append_section(
            existing,
            _SKILL_AUDIT_SECTION_HEADING,
            build_skill_audit_section(summary),
        )
        COMPACT_STATE_FILE.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Skill audit summary updated: {COMPACT_STATE_FILE}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update skill audit summary: {exc}")
        return False
