"""
hermes_worker.py — CLI entry point for the Hermes Research Worker scaffold.

Usage:
    python hermes_worker.py --dry-run
    python hermes_worker.py --check-paths
    python hermes_worker.py --dry-run --update-compact-state

Hermes has NO runtime authority.
It does not call models, run Telegram, perform live trading, or scan the vault broadly.
"""

import argparse
import datetime
import subprocess
import sys
from pathlib import Path

# Local imports (stdlib + hermes modules only)
import hermes_config as cfg
from hermes_paths import BOOTSTRAP, HERMES, OBSIDIAN_VAULT, canonical_paths, optional_paths, expected_startup_files
from hermes_compact_state import (
    read_compact_state,
    build_dry_run_update,
    update_compact_state,
    update_phase6_summaries,
    update_semantic_linking_summary,
    update_evidence_promotion_summary,
    update_research_state_summary,
    update_task_queue_summary,
    update_replay_evidence_mapping_summary,
    update_replay_collection_plan_summary,
    update_replay_approval_summary,
    update_operator_approval_summary,
    update_replay_result_intake_summary,
    update_skill_router_summary,
    update_skill_audit_summary,
)
from hermes_evidence_promotion import run_evidence_analysis
from hermes_knowledge import update_knowledge_index
from hermes_linker import build_semantic_links, semantic_health_summary, write_semantic_health_report
from hermes_memory import write_memory_health_report
from hermes_research_state import run_research_state
from hermes_task_queue import run_task_queue
from hermes_replay_evidence import run_replay_evidence_mapping
from hermes_replay_planner import run_replay_planner
from hermes_replay_review import run_replay_review
from hermes_operator_approval import run_operator_approval
from hermes_replay_intake import run_replay_result_intake
from hermes_skill_router import route_skill, run_skill_router_status
from hermes_skill_audit import run_skill_usage_audit, run_startup_compliance
from hermes_ollama import ollama_status
from hermes_telegram import send_telegram_notification, telegram_chat_id_help, telegram_setup_status, telegram_status
from hermes_startup_runtime import run_governed_startup
from hermes_notifications import (
    build_contradiction_advisory_message,
    build_research_state_message,
    build_stale_state_warning,
    build_startup_summary_message,
    build_task_frontier_message,
)
from hermes_background_runtime import (
    request_stop,
    run_background_loop,
    runtime_status,
)
from hermes_dashboard import run_dashboard
from hermes_web_dashboard import run_web_dashboard, DEFAULT_PORT as WEB_DEFAULT_PORT
from hermes_live_runtime import run_live_runtime, PROFILES as LIVE_PROFILES
from hermes_proposal_generation import generate_fast_proposals, generate_proposals, proposal_generation_status
from hermes_proposal_alerts import notify_generated_proposals, proposal_alert_preview
from hermes_cognition_index import build_cognition_index, cognition_index_status, select_cognition_candidates
from hermes_external_ingestion import (
    build_external_research_digest,
    external_ingestion_status,
    format_external_digest_message,
    ingest_external_text,
    ingest_external_url_draft,
)
from hermes_external_signal_bridge import (
    build_external_signal_bridge,
    external_bridge_status,
    format_bridge_digest,
)
from hermes_external_intake import (
    manual_intake_digest,
    manual_intake_status,
    manual_intake_text,
    manual_intake_url,
)
from hermes_research_scheduler import (
    clear_loop_stop,
    daily_cognition_digest,
    request_loop_stop,
    research_loop_status,
    run_research_loop,
    run_research_once,
)
from hermes_research_scoring import (
    build_attention_queue,
    build_frontier_priority,
    format_priority_digest,
    research_score_status,
    score_research_items,
)
from hermes_research_scoring_calibration import (
    build_calibrated_attention_queue,
    build_priority_distribution,
    calibrate_research_scores,
    calibration_status,
)
from hermes_research_lifecycle import (
    format_lifecycle_digest,
    get_archive_candidates,
    get_resurrection_candidates,
    get_stale_candidates,
    research_lifecycle_status,
    run_research_lifecycle,
)
from hermes_cognition_runtime import (
    build_agent_coordination_summary,
    build_cognition_arbitration_summary,
    build_cognition_status,
    build_cognition_memory_summary,
    build_cognition_timeline_summary,
    build_cognition_quality_summary,
    build_cognition_cascade_summary,
    build_cognitive_compression_summary,
    build_cognitive_stability_summary,
    build_cross_frontier_intelligence_summary,
    build_drift_summary,
    build_emergent_pattern_summary,
    build_entity_relationship_summary,
    build_frontier_pressure_summary,
    build_knowledge_graph_summary,
    build_long_horizon_continuity_summary,
    build_meta_cognition_summary,
    build_multi_agent_timeline_summary,
    build_pressure_history_summary,
    build_proposal_history_summary,
    build_proposal_queue_summary,
    build_research_heatmap_summary,
    build_session_guidance_summary,
    build_strategic_routing_summary,
    build_workload_balancing_summary,
    write_cognition_dashboard,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _check_ollama_model(model: str, timeout: int) -> str:
    """
    Run `ollama list` via subprocess and check whether `model` appears.
    Returns a status string; never raises.
    """
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if model in result.stdout:
            return f"AVAILABLE ({model} found in `ollama list`)"
        else:
            return f"NOT FOUND — `ollama list` ran but {model!r} not listed"
    except FileNotFoundError:
        return "WARNING: `ollama` command not found on PATH — model check skipped"
    except subprocess.TimeoutExpired:
        return f"WARNING: `ollama list` timed out after {timeout}s — model check skipped"
    except Exception as exc:
        return f"WARNING: model check failed ({exc}) — continuing"


def _section(title: str) -> None:
    print()
    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)


# ---------------------------------------------------------------------------
# Sub-commands
# ---------------------------------------------------------------------------

def cmd_check_paths() -> dict:
    """Report canonical paths and startup docs without any writes."""
    _section("CHECK-PATHS")
    results: dict = {}

    print("\n[Canonical Paths]")
    for name, path in canonical_paths().items():
        exists = Path(path).exists()
        status = "OK" if exists else "MISSING"
        print(f"  {status}  {name}: {path}")
        results[name] = status

    print("\n[Optional / Future Paths]")
    for name, path in optional_paths().items():
        exists = Path(path).exists()
        status = "OK" if exists else "NOT YET CREATED"
        print(f"  {status}  {name}: {path}")
        results[name] = status

    print("\n[Startup Docs]")
    for doc_path in expected_startup_files():
        exists = Path(doc_path).exists()
        status = "OK" if exists else "MISSING"
        label = str(doc_path).replace(str(cfg.STARTUP_FILES[0].parent.parent), "...")
        print(f"  {status}  {label}")
        results[f"startup:{doc_path.name}"] = status

    return results


def cmd_dry_run(update_compact: bool = False) -> None:
    """
    Dry-run: validate scaffold state without calling any model or service.
    If update_compact is True, write the dry-run summary to compact state.
    """
    _section("DRY-RUN — Hermes Research Worker Scaffold")
    print()
    print(f"  Model configured : {cfg.MODEL}")
    print(f"  RESEARCH_ONLY    : {cfg.RESEARCH_ONLY}")
    print(f"  NO_RUNTIME_WRITES: {cfg.NO_RUNTIME_WRITES}")
    print(f"  TELEGRAM_ENABLED : {cfg.TELEGRAM_ENABLED}")
    print(f"  AUTONOMOUS_LOOP  : {cfg.AUTONOMOUS_LOOP_ENABLED}")
    print()

    # Path checks
    check_results = cmd_dry_run_paths = cmd_check_paths()

    # Compact state
    _section("Compact State Check")
    compact_content = read_compact_state()
    if compact_content:
        preview = compact_content[:200].replace("\n", " ")
        print(f"  OK  Compact state found ({len(compact_content)} chars). Preview: {preview!r}…")
        check_results["compact_state"] = "OK"
    else:
        print("  MISSING  Compact state file not found or empty.")
        check_results["compact_state"] = "MISSING"

    # Ollama model availability
    _section("Model Availability Check")
    model_status = _check_ollama_model(cfg.MODEL, cfg.OLLAMA_TIMEOUT)
    print(f"  {model_status}")
    check_results[f"ollama:{cfg.MODEL}"] = model_status

    _section("Dry-Run Safety Confirmation")
    print("  runtime behavior changed : No")
    print("  live behavior changed    : No")
    print("  secrets touched          : No")
    print("  model called             : No")
    print("  Telegram sent            : No")
    print("  autonomous loop started  : No")
    print()

    if update_compact:
        _section("Updating Compact State")
        section_text = build_dry_run_update(check_results=check_results)
        ok = update_compact_state(section_text)
        if ok:
            print("  Compact state updated with dry-run results.")
        else:
            print("  WARNING: compact state update failed — see messages above.")
    else:
        print("  (Pass --update-compact-state to write dry-run results to compact state.)")

    print()
    print("Dry-run complete.")


def cmd_check_knowledge(update_compact: bool = True) -> dict:
    """Validate fixed knowledge files and optionally update compact state."""
    _section("CHECK-KNOWLEDGE")
    summary = update_knowledge_index()
    counts = summary["counts"]
    print(f"  Files checked : {summary['files_checked']}")
    print(f"  OK            : {counts['OK']}")
    print(f"  Caution       : {counts['CAUTION']}")
    print(f"  Missing       : {counts['MISSING']}")
    print()
    for item in summary["files"]:
        print(f"  {item['status']}  {item['name']}: {item['path']}")
        if item["missing_sections"]:
            print(f"      missing sections: {', '.join(item['missing_sections'])}")
        if item["warnings"]:
            print(f"      warnings: {', '.join(item['warnings'])}")
    print()
    print("  Knowledge safety confirmation:")
    print("    facts require evidence : Yes")
    print("    hypotheses are truth   : No")
    print("    broad vault scan       : No")
    print("    model called           : No")
    if update_compact:
        update_phase6_summaries(knowledge_summary=summary)
    return summary


def cmd_memory_health(update_compact: bool = True) -> dict:
    """Write bounded memory health report and optionally update compact state."""
    _section("MEMORY-HEALTH")
    summary = write_memory_health_report()
    print(f"  Files checked : {summary['files_checked']}")
    print(f"  OK            : {summary['ok']}")
    print(f"  Caution       : {summary['caution']}")
    print(f"  Missing       : {summary['missing']}")
    print(f"  Broad scan    : {'Yes' if summary['broad_scan'] else 'No'}")
    print(f"  Report        : {summary['report_path']}")
    if update_compact:
        update_phase6_summaries(memory_summary=summary)
    return summary


def cmd_semantic_health(update_compact: bool = True) -> dict:
    """Write deterministic semantic health dashboard without registry mutation."""
    _section("SEMANTIC-HEALTH")
    summary = semantic_health_summary()
    report = write_semantic_health_report(summary)
    summary["report_path"] = report
    print(f"  note_count           : {summary['note_count']}")
    print(f"  linked_notes         : {summary['linked_notes']}")
    print(f"  orphan_notes         : {summary['orphan_notes']}")
    print(f"  entity_count         : {summary['entity_count']}")
    print(f"  duplicate_candidates : {summary['duplicate_candidates']}")
    print(f"  coverage_ratio       : {summary['coverage_ratio']}")
    print(f"  broad_scan           : {'Yes' if summary['broad_scan'] else 'No'}")
    print(f"  model_called         : {'Yes' if summary['model_called'] else 'No'}")
    print(f"  report               : {report}")
    if update_compact:
        update_semantic_linking_summary(summary)
    return summary


def cmd_build_links(update_compact: bool = True) -> dict:
    """Build registry, semantic health report, and compact summary only."""
    _section("BUILD-LINKS")
    result = build_semantic_links(write_outputs=True)
    health = result["health"]
    registry_summary = result["registry_summary"]
    print(f"  registry             : {registry_summary['path']}")
    print(f"  note_count           : {health['note_count']}")
    print(f"  linked_notes         : {health['linked_notes']}")
    print(f"  orphan_notes         : {health['orphan_notes']}")
    print(f"  entity_count         : {health['entity_count']}")
    print(f"  duplicate_candidates : {health['duplicate_candidates']}")
    print(f"  coverage_ratio       : {health['coverage_ratio']}")
    print("  regular notes mutated: No")
    print("  model called         : No")
    if update_compact:
        update_semantic_linking_summary(health)
    return health


def cmd_evidence(update_compact: bool = True) -> dict:
    """Run deterministic evidence maturity scoring and write reports."""
    _section("EVIDENCE")
    summary = run_evidence_analysis(write_outputs=True)
    print(f"  total_claims                : {summary['total_claims']}")
    print(f"  weak_signals                : {summary['weak_signals']}")
    print(f"  replay_validated            : {summary['replay_validated']}")
    print(f"  oos_needed                  : {summary['oos_needed']}")
    print(f"  fact_candidates             : {summary['fact_candidates']}")
    print(f"  facts                       : {summary['facts']}")
    print(f"  highest_priority_validation : {summary['highest_priority_validation']}")
    print("  FACTS.md auto-modified      : No")
    print("  model called                : No")
    if update_compact:
        update_evidence_promotion_summary(summary)
    return summary


def cmd_promotion(update_compact: bool = True) -> dict:
    """Alias for evidence promotion dashboard generation."""
    _section("PROMOTION")
    return cmd_evidence(update_compact=update_compact)


def cmd_research_state(update_compact: bool = True) -> dict:
    """Build derived research state dashboards and compact summary."""
    _section("RESEARCH-STATE")
    summary = run_research_state(write_outputs=True)
    print(f"  phase                : {summary['phase']}")
    print(f"  maturity_score       : {summary['maturity_score']}")
    print(f"  fact_count           : {summary['fact_count']}")
    print(f"  weak_signal_count    : {summary['weak_signal_count']}")
    print(f"  active_blocker_count : {len(summary['active_blockers'])}")
    print(f"  next_best_action     : {summary['next_best_actions'][0] if summary['next_best_actions'] else 'NEEDS_EVIDENCE'}")
    print("  derived_state_only   : Yes")
    print("  model_called         : No")
    if update_compact:
        update_research_state_summary(summary)
    return summary


def cmd_next_research(update_compact: bool = True) -> dict:
    """Build next-best-research action dashboard."""
    _section("NEXT-RESEARCH")
    summary = run_research_state(write_outputs=True)
    for idx, action in enumerate(summary["next_best_actions"], 1):
        print(f"  {idx}. {action}")
    if update_compact:
        update_research_state_summary(summary)
    return summary


def cmd_task_queue(update_compact: bool = True) -> dict:
    """Build advisory research task queue dashboards and compact summary."""
    _section("TASK-QUEUE")
    summary = run_task_queue(write_outputs=True)
    highest = summary["highest_utility_task"]
    print(f"  total_tasks          : {summary['total_tasks']}")
    print(f"  ready_tasks          : {len(summary['ready_tasks'])}")
    print(f"  blocked_tasks        : {len(summary['blocked_tasks'])}")
    print(f"  highest_utility_task : {highest.task_id if highest else 'NONE'}")
    print(f"  next_operator_action : {summary['next_operator_action']}")
    print("  queue_authority      : advisory only")
    print("  runtime instructions : No")
    print("  model_called         : No")
    if update_compact:
        update_task_queue_summary(summary)
    return summary


def cmd_next_task(update_compact: bool = True) -> dict:
    """Print the highest-utility advisory task."""
    _section("NEXT-TASK")
    summary = run_task_queue(write_outputs=True)
    highest = summary["highest_utility_task"]
    if highest:
        print(f"  task_id       : {highest.task_id}")
        print(f"  title         : {highest.title}")
        print(f"  category      : {highest.category}")
        print(f"  utility_score : {highest.utility_score}")
        print(f"  status        : {highest.status}")
        print(f"  next_action   : {highest.next_action}")
    else:
        print("  No advisory task is available.")
    print("  queue_authority: advisory only")
    if update_compact:
        update_task_queue_summary(summary)
    return summary


def cmd_map_replay_evidence(update_compact: bool = True) -> dict:
    """Map weak signals to replay evidence sources without running replay."""
    _section("MAP-REPLAY-EVIDENCE")
    summary = run_replay_evidence_mapping(write_outputs=True)
    highest = summary["highest_priority_replay_mapping"]
    print(f"  weak_signals_mapped           : {summary['weak_signals_mapped']}")
    print(f"  replay_sources_found          : {summary['replay_sources_found']}")
    print(f"  missing_replay_evidence       : {summary['missing_replay_evidence']}")
    print(f"  replay_collection_queue_count : {summary['replay_collection_queue_count']}")
    print(f"  highest_priority_mapping      : {highest.signal_id if highest else 'NONE'}")
    print("  replay_jobs_executed          : No")
    print("  source_project_modified       : No")
    print("  model_called                  : No")
    if update_compact:
        update_replay_evidence_mapping_summary(summary)
    return summary


def cmd_replay_queue(update_compact: bool = True) -> dict:
    """Write replay collection queue and print top mapping."""
    _section("REPLAY-QUEUE")
    summary = run_replay_evidence_mapping(write_outputs=True)
    highest = summary["highest_priority_replay_mapping"]
    print(f"  queue_count : {summary['replay_collection_queue_count']}")
    if highest:
        print(f"  signal_id   : {highest.signal_id}")
        print(f"  entity      : {highest.entity}")
        print(f"  priority    : {highest.priority}")
        print(f"  evidence    : {highest.needed_evidence_type}")
        print(f"  next_step   : {highest.next_safe_command_suggestion}")
    else:
        print("  No replay mapping is available.")
    print("  advisory_only: Yes")
    if update_compact:
        update_replay_evidence_mapping_summary(summary)
    return summary


def cmd_replay_plan(update_compact: bool = True) -> dict:
    """Build operator-reviewed replay collection command plans."""
    _section("REPLAY-PLAN")
    summary = run_replay_planner(write_outputs=True)
    print(f"  plans_created           : {summary['plans_created']}")
    print(f"  review_required_count   : {summary['review_required_count']}")
    print(f"  high_confidence_commands: {summary['high_confidence_commands']}")
    print(f"  blocked_plans           : {summary['blocked_plans']}")
    print(f"  next_replay_action      : {summary['next_replay_action']}")
    print("  commands_executed       : No")
    print("  replay_jobs_executed    : No")
    print("  source_project_modified : No")
    if update_compact:
        update_replay_collection_plan_summary(summary)
    return summary


def cmd_next_replay_action(update_compact: bool = True) -> dict:
    """Print the next operator-reviewed replay plan action."""
    _section("NEXT-REPLAY-ACTION")
    summary = run_replay_planner(write_outputs=True)
    next_plan = summary["next_plan"]
    print(f"  next_replay_action: {summary['next_replay_action']}")
    if next_plan:
        print(f"  plan_id           : {next_plan.plan_id}")
        print(f"  weak_signal_id    : {next_plan.weak_signal_id}")
        print(f"  review_status     : {next_plan.review_status}")
        print(f"  command_confidence: {next_plan.command_confidence}")
        print(f"  candidate_command : {next_plan.candidate_command}")
    print("  advisory_only     : Yes")
    if update_compact:
        update_replay_collection_plan_summary(summary)
    return summary


def cmd_review_replay_plans(update_compact: bool = True) -> dict:
    """Review replay plans for operator approval gating without approval/execution."""
    _section("REVIEW-REPLAY-PLANS")
    summary = run_replay_review(write_outputs=True)
    print(f"  plans_reviewed       : {summary['plans_reviewed']}")
    print(f"  safe_to_review       : {summary['safe_to_review']}")
    print(f"  needs_more_context   : {summary['needs_more_context']}")
    print(f"  blocked              : {summary['blocked']}")
    print(f"  approved_by_operator : {summary['approved_by_operator']}")
    print(f"  next_operator_review : {summary['next_operator_review']}")
    print("  commands_approved_auto: No")
    print("  replay_jobs_executed : No")
    if update_compact:
        update_replay_approval_summary(summary)
    return summary


def cmd_replay_approval_dashboard(update_compact: bool = True) -> dict:
    """Write replay approval dashboard outputs."""
    _section("REPLAY-APPROVAL-DASHBOARD")
    summary = run_replay_review(write_outputs=True)
    print(f"  dashboard            : written")
    print(f"  plans_reviewed       : {summary['plans_reviewed']}")
    print(f"  safe_to_review       : {summary['safe_to_review']}")
    print(f"  blocked              : {summary['blocked']}")
    print(f"  approved_by_operator : {summary['approved_by_operator']}")
    print("  automatic_approval   : No")
    if update_compact:
        update_replay_approval_summary(summary)
    return summary


def cmd_approval_status(update_compact: bool = True) -> dict:
    """Parse exact operator approval markers and write approval status."""
    _section("APPROVAL-STATUS")
    summary = run_operator_approval(write_outputs=True)
    print(f"  plans_checked            : {summary['plans_checked']}")
    print(f"  valid_approvals          : {summary['valid_approvals']}")
    print(f"  invalid_approvals        : {summary['invalid_approvals']}")
    print(f"  approved_for_review_count: {summary['approved_for_review_count']}")
    print(f"  next_approval_action     : {summary['next_approval_action']}")
    print("  commands_executed        : No")
    print("  replay_jobs_executed     : No")
    print("  automatic_approval       : No")
    if update_compact:
        update_operator_approval_summary(summary)
    return summary


def cmd_check_approvals(update_compact: bool = True) -> dict:
    """Check approval markers and print compact status."""
    _section("CHECK-APPROVALS")
    summary = run_operator_approval(write_outputs=True)
    print(f"  plans_checked      : {summary['plans_checked']}")
    print(f"  valid_approvals    : {summary['valid_approvals']}")
    print(f"  invalid_approvals  : {summary['invalid_approvals']}")
    print(f"  next_action        : {summary['next_approval_action']}")
    print("  approval_executes  : No")
    if update_compact:
        update_operator_approval_summary(summary)
    return summary


def cmd_intake_replay_results(update_compact: bool = True) -> dict:
    """Index and classify externally produced replay result files."""
    _section("INTAKE-REPLAY-RESULTS")
    summary = run_replay_result_intake(write_outputs=True)
    print(f"  result_files_found   : {summary['result_files_found']}")
    print(f"  classified_results   : {summary['classified_results']}")
    print(f"  supports_count       : {summary['supports_count']}")
    print(f"  contradicts_count    : {summary['contradicts_count']}")
    print(f"  inconclusive_count   : {summary['inconclusive_count']}")
    print(f"  needs_review_count   : {summary['needs_review_count']}")
    print(f"  next_result_review   : {summary['next_result_review']}")
    print("  replay_jobs_executed : No")
    print("  source_writes        : No")
    print("  fact_updates         : No")
    if update_compact:
        update_replay_result_intake_summary(summary)
    return summary


def cmd_replay_result_status(update_compact: bool = True) -> dict:
    """Print replay result intake status and refresh review reports."""
    _section("REPLAY-RESULT-STATUS")
    summary = run_replay_result_intake(write_outputs=True)
    print(f"  manual_results_dir   : {summary['manual_results_dir']}")
    print(f"  result_files_found   : {summary['result_files_found']}")
    print(f"  classified_results   : {summary['classified_results']}")
    print(f"  needs_review_count   : {summary['needs_review_count']}")
    print(f"  next_result_review   : {summary['next_result_review']}")
    print("  no_fact_promotion    : Yes")
    print("  model_called         : No")
    if update_compact:
        update_replay_result_intake_summary(summary)
    return summary


def cmd_skills_status() -> dict:
    """Write a bounded status report for the universal AI skill startup layer."""
    _section("SKILLS-STATUS")
    skill_dir = OBSIDIAN_VAULT / "13_SKILLS"
    required_sections = [
        "## Purpose",
        "## Activation Trigger",
        "## Read-First Files",
        "## Inputs",
        "## Workflow",
        "## Evidence Requirements",
        "## Output Format",
        "## Failure Modes",
        "## Do-Not-Touch Boundaries",
        "## Safety Rules",
        "## Next Action",
    ]
    skill_files = [
        BOOTSTRAP / "SKILL.md",
        skill_dir / "SKILL.md",
        skill_dir / "RESEARCH_SKILLS_INDEX.md",
        skill_dir / "REPLAY_EVIDENCE_SKILL.md",
        skill_dir / "EVIDENCE_PROMOTION_SKILL.md",
        skill_dir / "RESEARCH_STATE_SKILL.md",
        skill_dir / "TASK_QUEUE_SKILL.md",
        skill_dir / "SEMANTIC_LINKING_SKILL.md",
        skill_dir / "CONTRADICTION_REVIEW_SKILL.md",
        skill_dir / "MARKET_MEMORY_SKILL.md",
        HERMES / "docs" / "SKILL_STARTUP_LAYER.md",
    ]

    records = []
    for path in skill_files:
        exists = path.exists()
        missing_sections = []
        if exists:
            text = path.read_text(encoding="utf-8", errors="replace")
            missing_sections = [section for section in required_sections if section not in text]
        else:
            text = ""
            missing_sections = required_sections[:]
        records.append({
            "path": path,
            "exists": exists,
            "missing_sections": missing_sections,
            "size": len(text),
        })

    ok_count = sum(1 for item in records if item["exists"] and not item["missing_sections"])
    missing_count = sum(1 for item in records if not item["exists"])
    caution_count = len(records) - ok_count - missing_count
    status_path = skill_dir / "SKILL_STATUS.md"
    lines = [
        "# Skill Status",
        "",
        "## Purpose",
        "",
        "Report whether the universal AI skill startup layer exists and contains the required sections.",
        "",
        "## Summary",
        "",
        f"- skill_files_checked: {len(records)}",
        f"- ok_count: {ok_count}",
        f"- caution_count: {caution_count}",
        f"- missing_count: {missing_count}",
        "- startup_order: START_HERE_FOR_ALL_AGENTS.md -> SKILL.md -> QUANT_OS_COMPACT_STATE.md -> MASTER_QUANT_OS_INDEX.md -> one task-relevant skill",
        "- broad_vault_scan: No",
        "- model_called: No",
        "- runtime_behavior_changed: No",
        "",
        "## Records",
        "",
        "| file | status | missing_sections |",
        "|---|---|---|",
    ]
    for item in records:
        status = "MISSING"
        if item["exists"] and not item["missing_sections"]:
            status = "OK"
        elif item["exists"]:
            status = "CAUTION"
        label = str(item["path"]).replace(str(OBSIDIAN_VAULT.parent) + "\\", "")
        missing = ", ".join(section.replace("## ", "") for section in item["missing_sections"]) or "None"
        lines.append(f"| `{label}` | {status} | {missing} |")
    lines.extend([
        "",
        "## Safety Confirmation",
        "",
        "- Skills are guidance only.",
        "- Skills do not authorize runtime changes.",
        "- Skills do not promote hypotheses into facts.",
        "- No trading repo files are modified by this check.",
        "",
        "## Next Action",
        "",
        "Use exactly one primary task skill after the four-file startup sequence.",
        "",
    ])
    status_path.write_text("\n".join(lines), encoding="utf-8")

    print(f"  skill_files_checked : {len(records)}")
    print(f"  ok_count            : {ok_count}")
    print(f"  caution_count       : {caution_count}")
    print(f"  missing_count       : {missing_count}")
    print(f"  status_report       : {status_path}")
    print("  broad_vault_scan    : No")
    print("  model_called        : No")
    return {
        "skill_files_checked": len(records),
        "ok_count": ok_count,
        "caution_count": caution_count,
        "missing_count": missing_count,
        "status_path": str(status_path),
    }


def cmd_route_skill(task_text: str) -> dict:
    """Route a task string to exactly one primary skill."""
    _section("ROUTE-SKILL")
    route = route_skill(task_text)
    print(f"  task_text                 : {route['task_text']}")
    print(f"  primary_skill             : {route['primary_skill']}")
    print(f"  supporting_skills         : {', '.join(route['supporting_skills']) or 'None'}")
    print(f"  reason                    : {route['reason']}")
    print(f"  context_budget            : {route['context_budget']}")
    print("  runtime_authority         : No")
    print("  model_called              : No")
    print("  broad_vault_scan          : No")
    print()
    print("  allowed_files:")
    for path in route["allowed_files"]:
        print(f"    - {path}")
    print()
    print("  intentionally_ignored_files:")
    for path in route["intentionally_ignored_files"]:
        print(f"    - {path}")
    return route


def cmd_skill_router_status(update_compact: bool = True) -> dict:
    """Write skill router docs/status and optionally update compact state."""
    _section("SKILL-ROUTER-STATUS")
    summary = run_skill_router_status(write_outputs=True)
    print(f"  total_skills       : {summary['total_skills']}")
    print(f"  routing_rules      : {summary['routing_rules']}")
    print(f"  default_skill      : {summary['default_skill']}")
    print(f"  last_status        : {summary['last_status']}")
    print(f"  status_report      : {summary['status_path']}")
    print("  broad_vault_scan   : No")
    print("  model_called       : No")
    if update_compact:
        update_skill_router_summary(summary)
    return summary


def cmd_skill_audit(update_compact: bool = True) -> dict:
    """Run deterministic skill usage audit and write compliance reports."""
    _section("SKILL-AUDIT")
    summary = run_skill_usage_audit(write_outputs=True)
    print(f"  skills_checked             : {summary['skills_checked']}")
    print(f"  skills_ok                  : {summary['skills_ok']}")
    print(f"  cautions                   : {summary['cautions']}")
    print(f"  missing                    : {summary['missing']}")
    print(f"  startup_compliance_status  : {summary['startup_compliance_status']}")
    print(f"  next_audit_action          : {summary['next_audit_action']}")
    print("  broad_vault_scan           : No")
    print("  model_called               : No")
    print("  runtime_behavior_changed   : No")
    if update_compact:
        update_skill_audit_summary(summary)
    return summary


def cmd_startup_compliance(update_compact: bool = True) -> dict:
    """Run startup compliance audit and write operator-facing reports."""
    _section("STARTUP-COMPLIANCE")
    summary = run_startup_compliance(write_outputs=True)
    print(f"  startup_compliance_status  : {summary['startup_compliance_status']}")
    print(f"  skills_checked             : {summary['skills_checked']}")
    print(f"  skills_ok                  : {summary['skills_ok']}")
    print(f"  cautions                   : {summary['cautions']}")
    print(f"  missing                    : {summary['missing']}")
    print(f"  default_skill_fallback     : {summary['default_skill_fallback']}")
    print("  skill_router_summary       : Checked")
    print("  runtime_authority_claims   : None found" if summary["cautions"] == 0 else "  runtime_authority_claims   : Review cautions")
    if update_compact:
        update_skill_audit_summary(summary)
    return summary


def cmd_ollama_status(model_probe: bool = False) -> dict:
    """Check local Ollama/Qwen connectivity without runtime authority."""
    _section("OLLAMA-STATUS")
    status = ollama_status(run_probe=model_probe)
    probe = status.get("model_probe", {}) if isinstance(status.get("model_probe"), dict) else {}
    print(f"  host              : {status['host']}")
    print(f"  preferred_model   : {status['preferred_model']}")
    print(f"  fallback_model    : {status['fallback_model']}")
    print(f"  reachable         : {'Yes' if status['ollama_reachable'] else 'No'}")
    print(f"  selected_model    : {status['model_selected'] or 'NONE'}")
    print(f"  model_count       : {len(status['available_models'])}")
    print(f"  probe_requested   : {'Yes' if model_probe else 'No'}")
    print(f"  probe_ok          : {'Yes' if probe.get('ok') else 'No'}")
    print(f"  probe_status      : {probe.get('status', 'NOT_REQUESTED')}")
    print("  runtime_authority : No")
    print("  replay_executed   : No")
    return status


def cmd_telegram_status(test: bool = False) -> dict:
    """Check Telegram notification-only configuration without printing secrets."""
    _section("TELEGRAM-STATUS")
    status = telegram_status()
    print(f"  enabled           : {'Yes' if status['enabled'] else 'No'}")
    print(f"  configured        : {'Yes' if status['configured'] else 'No'}")
    print(f"  mode              : {status['mode']}")
    print(f"  bot_token         : {status['token']}")
    print(f"  chat_id           : {status['chat_id']}")
    print(f"  test_requested    : {'Yes' if test else 'No'}")
    if test:
        result = send_telegram_notification(
            "Hermes governed startup notification test. Research-only; no runtime authority.",
            dry_run=False,
        )
        status["test_result"] = result
        print(f"  test_result       : {result['status']}")
        print(f"  test_sent         : {'Yes' if result.get('notification_sent') else 'No'}")
    print("  secrets_printed   : No")
    print("  notification_only : Yes")
    return status


def cmd_telegram_setup() -> dict:
    """Print operator-friendly Telegram setup guidance without secrets."""
    _section("TELEGRAM-SETUP")
    status = telegram_setup_status()
    print(f"  status            : {status['status']}")
    print(f"  enabled           : {'Yes' if status['enabled'] else 'No'}")
    print(f"  configured        : {'Yes' if status['configured'] else 'No'}")
    print(f"  bot_token         : {status['bot_token']}")
    print(f"  chat_id           : {status['chat_id']}")
    print("  secrets_printed   : No")
    print("  mode              : notification-only")
    print()
    print("  setup_steps:")
    for step in status["setup_steps"]:
        print(f"    - {step}")
    return status


def cmd_telegram_chat_id_help() -> dict:
    """Print safe chat-id retrieval guidance."""
    _section("TELEGRAM-CHAT-ID-HELP")
    help_text = telegram_chat_id_help()
    for step in help_text["steps"]:
        print(f"  - {step}")
    print("  secrets_printed   : No")
    print("  mode              : notification-only")
    return help_text


def cmd_governed_startup(
    refresh_continuity: bool = False,
    notify_telegram: bool = False,
    model_probe: bool = False,
) -> dict:
    """Run governed startup checks and optional scoped refreshes."""
    _section("GOVERNED-STARTUP")
    summary = run_governed_startup(
        refresh_dashboards=refresh_continuity,
        notify=notify_telegram,
        model_probe=model_probe,
    )
    runtime = summary["runtime_config"]
    ollama = summary["ollama"]
    telegram = summary["telegram"]
    probe = ollama.get("model_probe", {}) if isinstance(ollama.get("model_probe"), dict) else {}
    notification = summary.get("telegram_notification")
    print(f"  canonical_root       : {canonical_paths()['ROOT']}")
    print(f"  model                : {runtime['model']}")
    print(f"  ollama_reachable     : {'Yes' if ollama['ollama_reachable'] else 'No'}")
    print(f"  selected_model       : {ollama['model_selected'] or 'NONE'}")
    print(f"  model_probe_ok       : {'Yes' if probe.get('ok') else 'No'}")
    print(f"  telegram_enabled     : {'Yes' if telegram['enabled'] else 'No'}")
    print(f"  telegram_configured  : {'Yes' if telegram['configured'] else 'No'}")
    print(f"  compact_state_loaded : {'Yes' if summary['compact_state_loaded'] else 'No'}")
    print(f"  refresh_continuity   : {'Yes' if refresh_continuity else 'No'}")
    print(f"  refreshed_outputs    : {', '.join(summary['refreshed']) or 'None'}")
    print(f"  notify_telegram      : {'Yes' if notify_telegram else 'No'}")
    print(f"  notification_status  : {notification['status'] if notification else 'NOT_REQUESTED'}")
    print("  research_only        : Yes")
    print("  runtime_writes       : No")
    print("  replay_executed      : No")
    print("  autonomous_trading   : No")
    print("  autonomous_vault_rw  : No")
    return summary


def cmd_live(
    profile: str = "full",
    telegram: bool = False,
    headless: bool = False,
    dashboard_only: bool = False,
    web_port: int = WEB_DEFAULT_PORT,
    open_browser: bool = False,
) -> None:
    """Start the unified Hermes live runtime stack (single command)."""
    _section("HERMES LIVE RUNTIME")
    print("  Unified governed runtime: loop + dashboard + web + supervisor.")
    print("  Research-only. No trading. No replay. No vault mutation.")
    print()
    run_live_runtime(
        profile_name=profile,
        telegram=telegram,
        dashboard_only=dashboard_only,
        headless=headless,
        web_port=web_port,
        open_browser=open_browser,
    )


def cmd_dashboard() -> None:
    """Start the real-time rich terminal dashboard. Read-only observability."""
    _section("LIVE DASHBOARD — Hermes Runtime Observability")
    print("  Observability-only — no writes, no runtime authority.")
    print("  Press Ctrl+C to exit dashboard (background loop continues).")
    print()
    run_dashboard()


def cmd_web_dashboard(port: int = WEB_DEFAULT_PORT) -> None:
    """Start the localhost-only read-only web dashboard."""
    _section("WEB DASHBOARD — Hermes Runtime Observability")
    print(f"  Binding to 127.0.0.1:{port} ONLY — no external access.")
    print("  Read-only. No runtime authority. No writes.")
    print()
    run_web_dashboard(port=port)


def cmd_background_runtime(telegram: bool = False) -> None:
    """Start the governed bounded background runtime loop (blocking)."""
    _section("BACKGROUND-RUNTIME")
    print("  Starting governed background runtime loop.")
    print("  To stop: create runtime/HERMES_STOP or run --stop-runtime.")
    print("  Safety: research-only, no trading, no replay, no vault mutation.")
    print()
    run_background_loop(telegram_enabled=telegram)
    print()
    print("  Background runtime loop exited cleanly.")


def cmd_runtime_status() -> dict:
    """Print current background runtime state. Read-only, no side effects."""
    _section("RUNTIME-STATUS")
    status = runtime_status()
    print(f"  loop_status              : {status['loop_status']}")
    print(f"  start_time               : {status['start_time'] or 'not started'}")
    print(f"  last_heartbeat           : {status['last_heartbeat'] or 'never'}")
    print(f"  last_continuity_refresh  : {status['last_continuity_refresh'] or 'never'}")
    print(f"  last_stale_check         : {status['last_stale_check'] or 'never'}")
    print(f"  last_ollama_check        : {status['last_ollama_check'] or 'never'}")
    print(f"  last_telegram_summary    : {status['last_telegram_summary'] or 'never'}")
    print(f"  iteration_count          : {status['iteration_count']}")
    print(f"  stop_requested           : {'Yes' if status['stop_requested'] else 'No'}")
    print(f"  ollama_reachable         : {status['ollama_reachable']}")
    print(f"  ollama_model             : {status['ollama_model'] or 'NONE'}")
    print(f"  state_file               : {status['state_file']}")
    print(f"  stop_file                : {status['stop_file']}")
    print("  research_only            : Yes")
    print("  autonomous_trading       : No")
    print("  runtime_repo_modified    : No")
    if status["recent_events"]:
        print()
        print("  recent_events:")
        for evt in status["recent_events"]:
            print(f"    {evt}")
    return status


def cmd_stop_runtime() -> dict:
    """Request graceful shutdown of the background runtime loop."""
    _section("STOP-RUNTIME")
    request_stop()
    print("  HERMES_STOP file written.")
    print("  Background loop will exit within one tick interval (~30s).")
    print("  Run --runtime-status to confirm loop_status=stopped.")
    return {"stop_requested": True}


def _summary_message(kind: str) -> str:
    if kind == "startup":
        startup = run_governed_startup(refresh_dashboards=False, notify=False, model_probe=True)
        return build_startup_summary_message(startup)
    if kind == "research-state":
        return build_research_state_message(run_research_state(write_outputs=False))
    if kind == "task-frontier":
        return build_task_frontier_message(run_task_queue(write_outputs=False))
    if kind == "stale-state":
        return str(build_stale_state_warning()["message"])
    if kind == "contradiction":
        return build_contradiction_advisory_message()
    raise ValueError(f"Unsupported summary kind: {kind}")


def cmd_notify_summary(kind: str) -> dict:
    """Send a governed Telegram summary when configured; otherwise report safely."""
    _section("NOTIFY-SUMMARY")
    message = _summary_message(kind)
    result = send_telegram_notification(message)
    print(f"  summary_kind      : {kind}")
    print(f"  notification      : {result['status']}")
    print(f"  notification_sent : {'Yes' if result.get('notification_sent') else 'No'}")
    print("  secrets_printed   : No")
    print("  runtime_authority : No")
    print("  replay_executed   : No")
    return {"kind": kind, "notification": result}


def cmd_startup_report(model_probe: bool = True) -> dict:
    """Write a local governed startup report under Hermes outputs."""
    _section("STARTUP-REPORT")
    summary = run_governed_startup(refresh_dashboards=False, notify=False, model_probe=model_probe)
    report_dir = HERMES / "outputs" / "startup_reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report_path = report_dir / f"hermes_startup_report_{timestamp}.md"
    message = build_startup_summary_message(summary)
    lines = [
        "# Hermes Governed Startup Report",
        "",
        "## Summary",
        "",
        "```text",
        message,
        "```",
        "",
        "## Safety",
        "",
        "- Runtime behavior changed: No",
        "- Live behavior changed: No",
        "- Trading runtime modified: No",
        "- Replay logic modified: No",
        "- Runtime repo modified: No",
        "- Autonomous trading enabled: No",
        "- Autonomous vault rewriting enabled: No",
        "- Autonomous replay execution enabled: No",
        "- Secrets exposed: No",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  report_path       : {report_path}")
    print("  secrets_printed   : No")
    print("  runtime_authority : No")
    return {"report_path": str(report_path), "summary": summary}


def cmd_daily_startup(
    refresh_continuity: bool = False,
    notify_telegram: bool = False,
    write_report: bool = False,
) -> dict:
    """Run the safe daily governed startup workflow."""
    _section("DAILY-STARTUP")
    summary = run_governed_startup(
        refresh_dashboards=refresh_continuity,
        notify=notify_telegram,
        model_probe=True,
    )
    print(f"  canonical_root       : {canonical_paths()['ROOT']}")
    print(f"  ollama_reachable     : {'Yes' if summary['ollama']['ollama_reachable'] else 'No'}")
    print(f"  selected_model       : {summary['ollama']['model_selected'] or 'NONE'}")
    print(f"  compact_state_loaded : {'Yes' if summary['compact_state_loaded'] else 'No'}")
    print(f"  refresh_continuity   : {'Yes' if refresh_continuity else 'No'}")
    print(f"  refreshed_outputs    : {', '.join(summary['refreshed']) or 'None'}")
    print(f"  notify_telegram      : {'Yes' if notify_telegram else 'No'}")
    notification = summary.get("telegram_notification")
    print(f"  notification_status  : {notification['status'] if notification else 'NOT_REQUESTED'}")
    print("  runtime_authority    : No")
    print("  replay_executed      : No")
    report = None
    if write_report:
        report = cmd_startup_report(model_probe=False)
    return {"startup": summary, "report": report}


def cmd_frontier_pressure() -> dict:
    """Summarize live governed frontier pressure."""
    _section("FRONTIER-PRESSURE")
    summary = build_frontier_pressure_summary(write_outputs=True)
    highest = summary["highest_pressure"]
    print(f"  pressure_notes        : {summary['pressure_note_count']}")
    print(f"  frontier_notes        : {summary['frontier_note_count']}")
    print(f"  highest_pressure      : {highest.get('title', 'UNKNOWN')}")
    print(f"  urgency               : {highest.get('urgency', 'UNKNOWN')}")
    print(f"  contradiction_items   : {len(summary['contradiction_escalations'])}")
    print(f"  evidence_gap_items    : {len(summary['evidence_gap_pressure'])}")
    print(f"  stale_frontiers       : {len(summary['stale_frontiers'])}")
    print(f"  next_operator_action  : {summary['next_operator_action']}")
    print("  authority             : advisory only")
    print("  replay_executed       : No")
    return summary


def cmd_proposal_queue() -> dict:
    """Summarize governed DRAFT proposal queue."""
    _section("PROPOSAL-QUEUE")
    summary = build_proposal_queue_summary(write_outputs=True)
    print(f"  proposal_count        : {summary['proposal_count']}")
    print(f"  draft_count           : {summary['draft_count']}")
    print(f"  non_draft_count       : {summary['non_draft_count']}")
    print(f"  stale_count           : {summary['stale_count']}")
    print(f"  next_operator_action  : {summary['next_operator_action']}")
    print("  automatic_activation  : No")
    print("  autonomous_execution  : No")
    return summary


def cmd_session_guidance() -> dict:
    """Generate session start guidance from pressure/proposal state."""
    _section("SESSION-GUIDANCE")
    summary = build_session_guidance_summary(write_outputs=True)
    print(f"  frontier              : {summary['frontier']}")
    print(f"  frontier_urgency      : {summary['frontier_urgency']}")
    print(f"  proposal              : {summary['proposal']}")
    print(f"  contradiction_summary : {summary['unresolved_contradiction_summary']}")
    print(f"  stale_warning         : {summary['stale_cognition_warning']}")
    print(f"  next_action           : {summary['next_best_cognition_action']}")
    print("  authority             : advisory only")
    return summary


def cmd_cognition_status() -> dict:
    """Build full bounded cognition runtime status."""
    _section("COGNITION-STATUS")
    summary = build_cognition_status(write_outputs=True)
    dashboard = write_cognition_dashboard(status=summary)
    fp = summary["frontier_pressure"]
    pq = summary["proposal_queue"]
    drift = summary["drift_detection"]
    kg = summary["knowledge_graph"]
    print(f"  highest_pressure      : {fp['highest_pressure'].get('title', 'UNKNOWN')}")
    print(f"  proposal_count        : {pq['proposal_count']}")
    print(f"  unresolved_contradict : {drift['unresolved_contradiction_count']}")
    print(f"  knowledge_links       : {kg['total_link_count']}")
    print(f"  dashboard             : {dashboard['html_path']}")
    print("  authority             : advisory only")
    print("  autonomous_truth      : No")
    print("  replay_executed       : No")
    return summary


def cmd_daily_cognition_summary() -> dict:
    """Write daily cognition summary outputs for operator review."""
    _section("DAILY-COGNITION-SUMMARY")
    summary = build_cognition_status(write_outputs=True)
    write_cognition_dashboard(status=summary)
    print(f"  next_action           : {summary['session_guidance']['next_best_cognition_action']}")
    print(f"  proposal_queue        : {summary['proposal_queue']['proposal_count']} DRAFT proposal(s)")
    print(f"  drift_alerts          : {len(summary['drift_detection']['operator_review_alerts'])}")
    print("  bounded_loop          : Yes")
    print("  recursive_self_improve: No")
    return summary


def cmd_cognition_dashboard() -> dict:
    """Write read-only cognition dashboard export."""
    _section("COGNITION-DASHBOARD")
    status = build_cognition_status(write_outputs=True)
    dashboard = write_cognition_dashboard(status=status)
    print(f"  html_path             : {dashboard['html_path']}")
    print(f"  json_path             : {dashboard['json_path']}")
    print("  localhost_ready       : Yes")
    print("  read_only             : Yes")
    print("  runtime_authority     : No")
    return dashboard


def cmd_cognitive_drift() -> dict:
    """Build bounded cognitive drift summary."""
    _section("COGNITIVE-DRIFT")
    summary = build_drift_summary(write_outputs=True)
    print(f"  stale_theory_count    : {summary['stale_theory_count']}")
    print(f"  unresolved_contradict : {summary['unresolved_contradiction_count']}")
    print(f"  aging_weak_signals    : {summary['aging_weak_signal_count']}")
    print(f"  frontier_stagnation   : {summary['frontier_stagnation_count']}")
    print("  correction_authority  : No")
    return summary


def cmd_cognition_graph() -> dict:
    """Build bounded knowledge graph linkage summary."""
    _section("COGNITION-GRAPH")
    summary = build_knowledge_graph_summary(write_outputs=True)
    print(f"  cluster_count         : {summary['cluster_count']}")
    print(f"  total_link_count      : {summary['total_link_count']}")
    print(f"  linkage_summary       : {summary['frontier_linkage_summary']}")
    print("  governance_safe       : Yes")
    return summary


def cmd_cognition_memory() -> dict:
    """Build persistent bounded cognition memory summary."""
    _section("COGNITION-MEMORY")
    summary = build_cognition_memory_summary(write_outputs=True, append_snapshot=True)
    snapshot = summary.get("memory_snapshot", {})
    print(f"  memory_scope          : {summary['memory_scope']}")
    print(f"  frontier_memory       : {summary['frontier_memory_count']}")
    print(f"  proposal_memory       : {summary['proposal_memory_count']}")
    print(f"  contradiction_memory  : {summary['contradiction_memory_count']}")
    print(f"  operator_review_memory: {summary['operator_review_memory_count']}")
    print(f"  snapshot_ledger       : {snapshot.get('jsonl_path', 'NOT WRITTEN')}")
    print("  authority             : advisory only")
    print("  autonomous_truth      : No")
    return summary


def cmd_pressure_history() -> dict:
    """Build longitudinal pressure history summary."""
    _section("PRESSURE-HISTORY")
    summary = build_pressure_history_summary(write_outputs=True)
    highest = summary["highest_current_pressure"]
    print(f"  pressure_history_count: {summary['pressure_history_count']}")
    print(f"  highest_pressure      : {highest.get('title', 'UNKNOWN')}")
    print(f"  urgency               : {highest.get('urgency', 'UNKNOWN')}")
    print(f"  escalation_detected   : {summary['escalation_detected']}")
    print(f"  unresolved_hours      : {summary['unresolved_duration_hours']}")
    print("  autonomous_correction : No")
    return summary


def cmd_proposal_history() -> dict:
    """Build proposal lifecycle and aging summary."""
    _section("PROPOSAL-HISTORY")
    summary = build_proposal_history_summary(write_outputs=True)
    print(f"  proposal_count        : {summary['proposal_count']}")
    print(f"  allowed_states        : {', '.join(summary['allowed_states'])}")
    print(f"  state_counts          : {summary['state_counts']}")
    print(f"  stale_proposal_count  : {summary['stale_proposal_count']}")
    print(f"  activation_authority  : {summary['activation_authority']}")
    print("  autonomous_execution  : No")
    return summary


def cmd_cognition_timeline() -> dict:
    """Build longitudinal cognition timeline summary."""
    _section("COGNITION-TIMELINE")
    summary = build_cognition_timeline_summary(write_outputs=True)
    print(f"  timeline_count        : {summary['timeline_count']}")
    print(f"  frontier_count        : {summary['frontier_evolution']['frontier_count']}")
    print(f"  contradiction_items   : {summary['contradiction_evolution']['current_escalation_count']}")
    print(f"  proposal_count        : {summary['proposal_evolution']['proposal_count']}")
    print(f"  stale_theories        : {summary['drift_progression']['stale_theory_count']}")
    print("  authority             : advisory only")
    return summary


def cmd_research_heatmap() -> dict:
    """Build operator attention heatmap summary."""
    _section("RESEARCH-HEATMAP")
    summary = build_research_heatmap_summary(write_outputs=True)
    print(f"  hottest_frontier      : {summary['hottest_frontier'].get('title', 'UNKNOWN')}")
    print(f"  highest_contradiction : {summary['highest_contradiction_pressure'].get('title', 'NONE')}")
    print(f"  oldest_proposal       : {summary['oldest_unresolved_proposal'].get('title', 'NONE')}")
    print(f"  linked_entity         : {summary['most_linked_canonical_entity'].get('title', 'NONE')}")
    print(f"  hotspot_count         : {len(summary['operator_attention_hotspots'])}")
    print("  runtime_authority     : No")
    return summary


def cmd_agent_coordination() -> dict:
    """Build governed multi-agent coordination summary."""
    _section("AGENT-COORDINATION")
    summary = build_agent_coordination_summary(write_outputs=True)
    print(f"  agent_role_count      : {summary['agent_role_count']}")
    print(f"  frontier_ownership    : {summary['frontier_ownership_count']}")
    print(f"  contradiction_route   : {summary['escalation_routes']['contradiction_route']}")
    print("  autonomous_delegation : No")
    return summary


def cmd_cognition_arbitration() -> dict:
    """Build cognition arbitration summary."""
    _section("COGNITION-ARBITRATION")
    summary = build_cognition_arbitration_summary(write_outputs=True)
    print(f"  conflict_score        : {summary['conflict_score']}")
    print(f"  proposal_overlap      : {summary['proposal_overlap_count']}")
    print(f"  contradiction_weight  : {summary['contradiction_weight']}")
    print(f"  arbitration_authority : {summary['arbitration_authority']}")
    return summary


def cmd_cross_frontier_intelligence() -> dict:
    """Build cross-frontier intelligence summary."""
    _section("CROSS-FRONTIER-INTELLIGENCE")
    summary = build_cross_frontier_intelligence_summary(write_outputs=True)
    print(f"  note_count            : {summary['cross_frontier_note_count']}")
    print(f"  dependency_edges      : {summary['dependency_edge_count']}")
    print(f"  causal_claim_authority: {summary['causal_claim_authority']}")
    print("  autonomous_conclusion : No")
    return summary


def cmd_entity_relationships() -> dict:
    """Build canonical entity relationship summary."""
    _section("ENTITY-RELATIONSHIPS")
    summary = build_entity_relationship_summary(write_outputs=True)
    print(f"  entity_count          : {summary['entity_count']}")
    print(f"  relationship_edges    : {summary['relationship_edge_count']}")
    print(f"  truth_promotion       : {summary['truth_promotion_authority']}")
    print("  governance_safe       : Yes")
    return summary


def cmd_multi_agent_timeline() -> dict:
    """Build multi-agent timeline summary."""
    _section("MULTI-AGENT-TIMELINE")
    summary = build_multi_agent_timeline_summary(write_outputs=True)
    print(f"  timeline_note_count   : {summary['timeline_note_count']}")
    print(f"  agent_role_count      : {summary['agent_role_count']}")
    print(f"  replay_execution      : No")
    print("  authority             : advisory only")
    return summary


def cmd_cognitive_workload() -> dict:
    """Build cognitive workload balancing summary."""
    _section("COGNITIVE-WORKLOAD")
    summary = build_workload_balancing_summary(write_outputs=True)
    print(f"  proposal_backlog      : {summary['proposal_backlog_count']}")
    print(f"  contradiction_density : {summary['contradiction_density']}")
    print(f"  workload_hotspots     : {len(summary['workload_hotspots'])}")
    print(f"  reprioritization      : {summary['reprioritization_authority']}")
    return summary


def cmd_cognition_quality() -> dict:
    """Build cognition quality intelligence summary."""
    _section("COGNITION-QUALITY")
    summary = build_cognition_quality_summary(write_outputs=True)
    print(f"  frontier_clarity      : {summary['frontier_clarity_score']}")
    print(f"  contradiction_density : {summary['contradiction_density_score']}")
    print(f"  continuity_integrity  : {summary['continuity_integrity_score']}")
    print(f"  quality_authority     : {summary['quality_authority']}")
    return summary


def cmd_emergent_patterns() -> dict:
    """Build emergent pattern intelligence summary."""
    _section("EMERGENT-PATTERNS")
    summary = build_emergent_pattern_summary(write_outputs=True)
    print(f"  motif_count           : {summary['motif_count']}")
    print(f"  contradiction_recur   : {summary['contradiction_recurrence']}")
    print(f"  pattern_authority     : {summary['pattern_authority']}")
    print(f"  causal_claim_authority: {summary['causal_claim_authority']}")
    return summary


def cmd_cognition_cascades() -> dict:
    """Build cognition cascade intelligence summary."""
    _section("COGNITION-CASCADES")
    summary = build_cognition_cascade_summary(write_outputs=True)
    print(f"  cascade_edges         : {summary['cascade_edge_count']}")
    print(f"  contradiction_cascade : {summary['contradiction_cascade_count']}")
    print(f"  autonomous_conclusion : {summary['autonomous_conclusion_authority']}")
    print("  recursive_self_improve: No")
    return summary


def cmd_cognitive_stability() -> dict:
    """Build cognitive stability intelligence summary."""
    _section("COGNITIVE-STABILITY")
    summary = build_cognitive_stability_summary(write_outputs=True)
    print(f"  stability_score       : {summary['stability_score']}")
    print(f"  frontier_resilience   : {summary['frontier_resilience']}")
    print(f"  contradiction_vol     : {summary['contradiction_volatility']}")
    print(f"  correction_authority  : {summary['autonomous_correction_authority']}")
    return summary


def cmd_meta_cognition() -> dict:
    """Build bounded meta-cognition summary."""
    _section("META-COGNITION")
    summary = build_meta_cognition_summary(write_outputs=True)
    print(f"  fragmentation_score   : {summary['fragmentation_score']}")
    print(f"  unresolved_cognition  : {summary['unresolved_cognition_count']}")
    print(f"  stale_proposals       : {summary['stale_proposal_patterns']}")
    print(f"  self_modification     : {summary['self_modification_authority']}")
    return summary


def cmd_cognitive_compression() -> dict:
    """Build bounded cognition compression summary."""
    _section("COGNITIVE-COMPRESSION")
    summary = build_cognitive_compression_summary(write_outputs=True)
    print(f"  compressed_clusters   : {summary['compressed_cluster_count']}")
    print(f"  compression_authority : {summary['compression_authority']}")
    print("  truth_mutation        : No")
    return summary


def cmd_strategic_routing() -> dict:
    """Build strategic cognition routing summary."""
    _section("STRATEGIC-ROUTING")
    summary = build_strategic_routing_summary(write_outputs=True)
    print(f"  high_leverage_count   : {len(summary['high_leverage_frontiers'])}")
    print(f"  bottleneck_count      : {len(summary['cognition_bottlenecks'])}")
    print(f"  execution_authority   : {summary['execution_authority']}")
    print("  autonomous_repriority : No")
    return summary


def cmd_long_horizon_continuity() -> dict:
    """Build long-horizon continuity intelligence summary."""
    _section("LONG-HORIZON-CONTINUITY")
    summary = build_long_horizon_continuity_summary(write_outputs=True)
    print(f"  long_horizon_notes    : {summary['long_horizon_note_count']}")
    print(f"  unresolved_hours      : {summary['contradiction_lifespan']['unresolved_duration_hours']}")
    print(f"  governance_mutation   : {summary['governance_mutation_authority']}")
    print("  replay_execution      : No")
    return summary


def cmd_generate_proposals(max_proposals: int = 3, notify_telegram: bool = False) -> dict:
    """Generate bounded DRAFT-only proposal candidates."""
    _section("GENERATE-PROPOSALS")
    summary = generate_proposals(max_proposals=max_proposals)
    notification = None
    if notify_telegram:
        notification = notify_generated_proposals()
        summary["telegram_notification"] = notification
    print(f"  proposal_count        : {summary['proposal_count']}")
    print(f"  proposal_titles       : {', '.join(summary['proposal_titles']) if summary['proposal_titles'] else 'none'}")
    print(f"  output_json           : {summary.get('json_path', 'not written')}")
    print(f"  notify_telegram       : {'Yes' if notify_telegram else 'No'}")
    print(f"  notification_status   : {notification['status'] if notification else 'NOT_REQUESTED'}")
    print("  status                : DRAFT only")
    print("  automatic_approval    : No")
    print("  replay_execution      : No")
    return summary


def cmd_generate_proposals_fast(
    max_source_candidates: int = 25,
    max_proposals: int = 3,
    notify_telegram: bool = False,
) -> dict:
    """Generate DRAFT-only proposals from the fast cognition index."""
    _section("GENERATE-PROPOSALS-FAST")
    summary = generate_fast_proposals(
        max_source_candidates=max_source_candidates,
        max_proposals=max_proposals,
    )
    notification = None
    if notify_telegram and summary.get("status") == "OK":
        notification = notify_generated_proposals()
        summary["telegram_notification"] = notification
    print(f"  status                : {summary['status']}")
    print(f"  proposal_count        : {summary['proposal_count']}")
    print(f"  proposal_titles       : {', '.join(summary['proposal_titles']) if summary['proposal_titles'] else 'none'}")
    print(f"  source_candidates     : {summary['source_candidate_count']}")
    print(f"  output_json           : {summary.get('json_path', 'not written')}")
    print(f"  trace_json            : {summary.get('trace_path', 'not written')}")
    print(f"  notify_telegram       : {'Yes' if notify_telegram else 'No'}")
    print(f"  notification_status   : {notification['status'] if notification else 'NOT_REQUESTED'}")
    print(f"  next_action           : {summary.get('next_action', 'Review generated DRAFT proposals.')}")
    print("  broad_vault_fallback  : No")
    print("  automatic_approval    : No")
    print("  replay_execution      : No")
    return summary


def cmd_proposal_generation_status(use_index: bool = False) -> dict:
    """Report bounded proposal generation status."""
    _section("PROPOSAL-GENERATION-STATUS")
    status = proposal_generation_status(use_index=use_index)
    print(f"  generated_note_count  : {status['generated_note_count']}")
    print(f"  latest_proposal_count : {status['latest_proposal_count']}")
    print(f"  latest_titles         : {', '.join(status['latest_proposal_titles']) if status['latest_proposal_titles'] else 'none'}")
    print(f"  latest_json_path      : {status['latest_json_path']}")
    print(f"  use_index             : {'Yes' if status['use_index'] else 'No'}")
    print(f"  source_candidates     : {status['source_candidate_count']}")
    print(f"  duplicate_prevention  : {status['duplicate_prevention_enabled']}")
    print(f"  automatic_approval    : {status['automatic_approval_enabled']}")
    print(f"  runtime_repo_scanned  : {status['runtime_repo_scanned']}")
    print(f"  broad_vault_fallback  : {status['broad_vault_scan_fallback_used']}")
    return status


def cmd_proposal_alert_preview() -> dict:
    """Write a local preview of the generated proposal Telegram alert."""
    _section("PROPOSAL-ALERT-PREVIEW")
    status = proposal_alert_preview()
    print(f"  status                : {status['status']}")
    print(f"  proposal_count        : {status['proposal_count']}")
    print(f"  preview_path          : {status['preview_path']}")
    print("  notification_sent     : No")
    print("  secrets_printed       : No")
    print("  advisory_only         : Yes")
    return status


def cmd_notify_generated_proposals() -> dict:
    """Send a Telegram digest for newly generated proposals if configured."""
    _section("NOTIFY-GENERATED-PROPOSALS")
    status = notify_generated_proposals()
    print(f"  status                : {status['status']}")
    print(f"  proposal_count        : {status['proposal_count']}")
    print(f"  preview_path          : {status['preview_path']}")
    print(f"  notification_sent     : {'Yes' if status['notification_sent'] else 'No'}")
    print(f"  sent_marker_updated   : {'Yes' if status['sent_marker_updated'] else 'No'}")
    print(f"  sent_marker_path      : {status['sent_marker_path']}")
    print("  secrets_printed       : No")
    print("  advisory_only         : Yes")
    return status


def cmd_cognition_index() -> dict:
    """Build incremental Obsidian cognition index outputs."""
    _section("COGNITION-INDEX")
    summary = build_cognition_index()
    print(f"  total_files_indexed   : {summary['total_files_indexed']}")
    print(f"  reindexed_files       : {summary['reindexed_files']}")
    print(f"  skipped_unchanged     : {summary['skipped_unchanged_files']}")
    print(f"  output_dir            : {summary['output_dir']}")
    print("  protected_repo_scanned: No")
    print("  replay_execution      : No")
    return summary


def cmd_cognition_index_status() -> dict:
    """Report current fast cognition index status."""
    _section("COGNITION-INDEX-STATUS")
    status = cognition_index_status()
    print(f"  status                : {status['status']}")
    print(f"  total_files_indexed   : {status['total_files_indexed']}")
    print(f"  reindexed_files       : {status['reindexed_files']}")
    print(f"  skipped_unchanged     : {status['skipped_unchanged_files']}")
    print(f"  output_dir            : {status['output_dir']}")
    print("  protected_repo_scanned: No")
    return status


def cmd_cognition_candidates() -> dict:
    """Print bounded candidate counts from the fast cognition index."""
    _section("COGNITION-CANDIDATES")
    candidates = select_cognition_candidates()
    counts = candidates["candidate_counts"]
    print(f"  frontiers             : {counts['frontiers']}")
    print(f"  contradictions        : {counts['contradictions']}")
    print(f"  proposals             : {counts['proposals']}")
    print(f"  canonical_entities    : {counts['canonical_entities']}")
    print(f"  pressure_notes        : {counts['pressure_notes']}")
    print(f"  generated_proposals   : {counts['generated_proposals']}")
    print("  authority             : advisory_only")
    print("  protected_repo_scanned: No")
    return candidates


def cmd_external_ingestion_status() -> dict:
    """Create/check governed external research ingestion structure."""
    _section("EXTERNAL-INGESTION-STATUS")
    status = external_ingestion_status()
    print(f"  status                : {status['status']}")
    print(f"  external_root         : {status['external_root']}")
    print(f"  draft_note_count      : {status['draft_note_count']}")
    print(f"  queued_url_drafts     : {status['queued_url_draft_count']}")
    print(f"  queue_status_path     : {status['queue_status_path']}")
    print("  autonomous_browsing   : No")
    print("  secrets_printed       : No")
    return status


def cmd_external_ingest_text(source_type: str, title: str, text: str) -> dict:
    """Ingest manually supplied external text as DRAFT-only research note."""
    _section("EXTERNAL-INGEST-TEXT")
    result = ingest_external_text(source_type=source_type, title=title, text=text)
    print(f"  status                : {result['status']}")
    print(f"  source_type           : {result['source_type']}")
    print(f"  note_path             : {result['note_path']}")
    print(f"  truth_status          : {result['truth_status']}")
    print(f"  hype_risk             : {result['hype_filter']['risk']}")
    print("  autonomous_browsing   : No")
    print("  secrets_printed       : No")
    return result


def cmd_external_ingest_url_draft(source_type: str | None, title: str, url: str) -> dict:
    """Queue an operator-provided URL without browsing it."""
    _section("EXTERNAL-INGEST-URL-DRAFT")
    result = ingest_external_url_draft(source_type=source_type, title=title, url=url)
    print(f"  status                : {result['status']}")
    print(f"  source_type           : {result['source_type']}")
    print(f"  note_path             : {result['note_path']}")
    print(f"  truth_status          : {result['truth_status']}")
    print("  autonomous_browsing   : No")
    print("  secrets_printed       : No")
    return result


def cmd_external_research_digest(notify_telegram: bool = False) -> dict:
    """Build external research digest and optionally notify Telegram."""
    _section("EXTERNAL-RESEARCH-DIGEST")
    digest = build_external_research_digest()
    notification = None
    if notify_telegram:
        notification = send_telegram_notification(digest["digest_message"])
        digest["telegram_notification"] = notification
    print(f"  draft_note_count      : {digest['draft_note_count']}")
    print(f"  digest_path           : {HERMES / 'outputs' / 'external_ingestion' / 'latest_external_digest.json'}")
    print(f"  notify_telegram       : {'Yes' if notify_telegram else 'No'}")
    print(f"  notification_status   : {notification['status'] if notification else 'NOT_REQUESTED'}")
    print("  truth_status          : unverified")
    print("  autonomous_browsing   : No")
    return digest


def cmd_external_bridge_status() -> dict:
    """Report external signal bridge status."""
    _section("EXTERNAL-BRIDGE-STATUS")
    status = external_bridge_status()
    print(f"  external_note_count   : {status['external_note_count']}")
    print(f"  bridge_note_count     : {status['bridge_note_count']}")
    print(f"  latest_bridge_count   : {status['latest_bridge_count']}")
    print(f"  latest_proposals      : {status['latest_proposal_count']}")
    print(f"  bridge_dir            : {status['bridge_dir']}")
    print("  autonomous_browsing   : No")
    print("  protected_repo_scanned: No")
    return status


def cmd_external_signal_bridge(create_proposals: bool = False, notify_telegram: bool = False) -> dict:
    """Bridge external DRAFT notes to internal cognition candidates."""
    _section("EXTERNAL-SIGNAL-BRIDGE")
    result = build_external_signal_bridge(create_proposals=create_proposals)
    notification = None
    if notify_telegram:
        notification = send_telegram_notification(format_bridge_digest(result))
        result["telegram_notification"] = notification
    print(f"  bridge_count          : {result['bridge_count']}")
    print(f"  proposals_created     : {len(result['proposals_created'])}")
    print(f"  hype_filtered_count   : {result['hype_filtered_count']}")
    print(f"  latest_output         : {HERMES / 'outputs' / 'external_ingestion' / 'latest_bridge_syntheses.json'}")
    print(f"  create_proposals      : {'Yes' if create_proposals else 'No'}")
    print(f"  notify_telegram       : {'Yes' if notify_telegram else 'No'}")
    print(f"  notification_status   : {notification['status'] if notification else 'NOT_REQUESTED'}")
    print("  autonomous_browsing   : No")
    print("  protected_repo_scanned: No")
    return result


# ---------------------------------------------------------------------------
# Phase 38 — Manual External Intake UX
# ---------------------------------------------------------------------------

def cmd_external_intake_status() -> dict:
    """Report manual intake queue status and source registry model."""
    _section("EXTERNAL-INTAKE-STATUS")
    status = manual_intake_status()
    print(f"  manual_intake_dir     : {status['manual_intake_dir']}")
    print(f"  total_queued_notes    : {status['total_queued_notes']}")
    print(f"  queued_url_drafts     : {status['queued_url_drafts']}")
    print(f"  queued_text_notes     : {status['queued_text_notes']}")
    print(f"  source_statuses       : {', '.join(status['source_statuses'])}")
    print(f"  no_auto_trust         : {status['no_auto_trust']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_ingestion' / 'manual_intake_status.json'}")
    print("  autonomous_browsing   : No")
    print("  protected_repo_scanned: No")
    return status


def cmd_external_intake_url(source_type: str, title: str, url: str) -> dict:
    """Queue an operator-provided URL as a DRAFT manual intake note. No browsing."""
    _section("EXTERNAL-INTAKE-URL")
    result = manual_intake_url(source_type=source_type, title=title, url=url)
    print(f"  note_path             : {result['note_path']}")
    print(f"  title                 : {result['title']}")
    print(f"  source_type           : {result['source_type']}")
    print(f"  source_registry_status: {result['source_registry_status']}")
    print(f"  truth_status          : {result['truth_status']}")
    print(f"  hype_risk             : {result['hype_risk']}")
    print(f"  extraction_status     : {result['extraction_status']}")
    print(f"  bridge_status         : {result['bridge_status']}")
    print(f"  no_autonomous_browsing: {result['no_autonomous_browsing']}")
    print("  protected_repo_scanned: No")
    return result


def cmd_external_intake_text(
    source_type: str,
    title: str,
    text: str,
    bridge_after: bool = False,
) -> dict:
    """Ingest operator-supplied text as a DRAFT manual intake note."""
    _section("EXTERNAL-INTAKE-TEXT")
    result = manual_intake_text(
        source_type=source_type,
        title=title,
        text=text,
        bridge_after=bridge_after,
    )
    print(f"  note_path             : {result['note_path']}")
    print(f"  title                 : {result['title']}")
    print(f"  source_type           : {result['source_type']}")
    print(f"  source_registry_status: {result['source_registry_status']}")
    print(f"  truth_status          : {result['truth_status']}")
    print(f"  hype_risk             : {result['hype_risk']}")
    print(f"  extraction_status     : {result['extraction_status']}")
    print(f"  bridge_status         : {result['bridge_status']}")
    print(f"  bridge_after          : {'Yes' if bridge_after else 'No'}")
    if bridge_after and result.get("bridge_after_result"):
        br = result["bridge_after_result"]
        print(f"  bridge_triggered      : {br.get('bridge_triggered', False)}")
        print(f"  bridge_count          : {br.get('bridge_count', 0)}")
    print("  autonomous_browsing   : No")
    print("  protected_repo_scanned: No")
    return result


def cmd_external_intake_digest(notify_telegram: bool = False) -> dict:
    """Build digest of queued manual intake notes."""
    _section("EXTERNAL-INTAKE-DIGEST")
    digest = manual_intake_digest(notify_telegram=notify_telegram)
    print(f"  total_queued          : {digest['total_queued']}")
    print(f"  digest_message        : {digest['digest_message']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_ingestion' / 'latest_manual_intake_digest.json'}")
    for item in digest.get("recent_items", [])[:5]:
        print(f"    [{item.get('hype_risk','?')}] {item.get('title','?')} ({item.get('source_type','?')})")
    print(f"  notify_telegram       : {'Yes' if notify_telegram else 'No'}")
    print("  autonomous_browsing   : No")
    print("  protected_repo_scanned: No")
    return digest


# ---------------------------------------------------------------------------
# Phase 39 — Scheduled Research Loop + Daily Cognition Digest
# ---------------------------------------------------------------------------


def cmd_research_loop_start(telegram: bool = False, cycle_interval: int = 3600) -> None:
    """Start the governed bounded research loop (blocking)."""
    _section("RESEARCH-LOOP-START")
    print(f"  cycle_interval        : {cycle_interval}s")
    print(f"  telegram_enabled      : {'Yes' if telegram else 'No'}")
    print("  autonomous_browsing   : No")
    print("  trading_authority     : No")
    print("  replay_authority      : No")
    print("  Press Ctrl+C to stop the loop.")
    clear_loop_stop()
    try:
        run_research_loop(telegram_enabled=telegram, cycle_interval=cycle_interval)
    except KeyboardInterrupt:
        print("\n  [research-loop] Ctrl+C received — stopping.")
    print("  loop_state            : stopped")


def cmd_research_loop_stop() -> None:
    """Request graceful stop of the research loop."""
    _section("RESEARCH-LOOP-STOP")
    request_loop_stop()
    print("  stop_file_written     : Yes")
    print("  loop will stop within one tick (~30s)")


def cmd_research_loop_status() -> dict:
    """Report research loop status."""
    _section("RESEARCH-LOOP-STATUS")
    status = research_loop_status()
    print(f"  loop_state            : {status['loop_state']}")
    print(f"  loop_started_at       : {status['loop_started_at'] or 'not started'}")
    print(f"  cycle_count           : {status['cycle_count']}")
    print(f"  last_cycle_at         : {status['last_cycle_at'] or 'none'}")
    print(f"  total_cycles_recorded : {status['total_cycles_recorded']}")
    print(f"  last_digest_at        : {status['last_digest_at'] or 'none'}")
    print(f"  stop_requested        : {status['stop_requested']}")
    print(f"  status_file           : {status['loop_status_file']}")
    print("  autonomous_browsing   : No")
    print("  protected_repo_scanned: No")
    return status


def cmd_research_loop_once(telegram: bool = False) -> dict:
    """Run one research cycle and return summary."""
    _section("RESEARCH-LOOP-ONCE")
    summary = run_research_once(telegram_enabled=telegram)
    print(f"  cycle_start           : {summary['cycle_start']}")
    print(f"  cycle_end             : {summary['cycle_end']}")
    print(f"  stages_run            : {summary['stages_run']}")
    print(f"  stages_ok             : {summary['stages_ok']}")
    print(f"  stages_error          : {summary['stages_error']}")
    for stage_result in summary.get("stage_results", []):
        stage = stage_result.get("stage", "?")
        status = stage_result.get("status", "?")
        print(f"    [{status}] {stage}")
    print("  autonomous_browsing   : No")
    print("  trading_authority     : No")
    print("  replay_authority      : No")
    return summary


def cmd_daily_cognition_digest(notify_telegram: bool = False) -> dict:
    """Build and optionally send the daily cognition digest."""
    _section("DAILY-COGNITION-DIGEST")
    result = daily_cognition_digest(notify_telegram=notify_telegram)
    print(f"  created_at            : {result['created_at']}")
    print(f"  digest_hash           : {result['digest_hash']}")
    print(f"  proposals_count       : {result['digest_data'].get('proposals_count', 0)}")
    print(f"  external_queued       : {result['digest_data'].get('external_queued', 0)}")
    print(f"  contradictions        : {result['digest_data'].get('contradiction_count', 0)}")
    print(f"  frontier_count        : {result['digest_data'].get('frontier_count', 0)}")
    print(f"  telegram_sent         : {'Yes' if result['telegram_sent'] else 'No'}")
    print(f"  output_file           : {HERMES / 'outputs' / 'research_loop' / 'latest_digest.json'}")
    print("  autonomous_browsing   : No")
    print("  protected_repo_scanned: No")
    return result


# ---------------------------------------------------------------------------
# Phase 40 — Research Scoring + Frontier Priority Engine
# ---------------------------------------------------------------------------


def cmd_research_score(notify_telegram: bool = False) -> dict:
    """Score all research items across four dimensions and write latest_scores.json."""
    _section("RESEARCH-SCORE")
    result = score_research_items()
    print(f"  generated_at          : {result['generated_at']}")
    print(f"  score_count           : {result['score_count']}")
    print(f"  P0 (blocking)         : {result['p0_count']}")
    print(f"  P1 (high pressure)    : {result['p1_count']}")
    print(f"  P2 (research)         : {result['p2_count']}")
    print(f"  P3 (watchlist)        : {result['p3_count']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'research_scoring' / 'latest_scores.json'}")
    if notify_telegram:
        try:
            digest_text = format_priority_digest(result)
            send_telegram_notification(digest_text)
            print("  telegram_sent         : Yes")
        except Exception:
            print("  telegram_sent         : Error")
    print("  broad_vault_scan      : No")
    print("  protected_repo_scanned: No")
    return result


def cmd_frontier_priority() -> dict:
    """Build priority-ordered frontier list (P0→P3) and write frontier_priority.json."""
    _section("FRONTIER-PRIORITY")
    result = build_frontier_priority()
    print(f"  generated_at          : {result['generated_at']}")
    print(f"  frontier_count        : {result['frontier_count']}")
    print(f"  P0 blocking           : {result['p0_count']}")
    print(f"  P1 high pressure      : {result['p1_count']}")
    print(f"  P2 research           : {result['p2_count']}")
    print(f"  P3 watchlist          : {result['p3_count']}")
    for item in result.get("p0_blocking", [])[:3]:
        print(f"    [P0] {item['title']} (score: {item['score']})")
    for item in result.get("p1_high_pressure", [])[:3]:
        print(f"    [P1] {item['title']} (score: {item['score']})")
    print(f"  output_file           : {HERMES / 'outputs' / 'research_scoring' / 'frontier_priority.json'}")
    print("  broad_vault_scan      : No")
    print("  protected_repo_scanned: No")
    return result


def cmd_attention_queue(calibrated: bool = False) -> dict:
    """Build bounded operator attention queue and write operator_attention_queue.json."""
    if calibrated:
        _section("ATTENTION-QUEUE (CALIBRATED)")
        result = build_calibrated_attention_queue()
        print(f"  generated_at          : {result['generated_at']}")
        print(f"  queue_size            : {result['queue_size']}")
        print(f"  p0_items              : {result['summary']['p0_items']}")
        print(f"  p1_items              : {result['summary']['p1_items']}")
        print(f"  review_required       : {result['summary'].get('review_required', 0)}")
        print(f"  blocking              : {result['summary'].get('blocking', 0)}")
        print(f"  next_action           : {result['next_operator_action'][:80]}")
        for item in result.get("queue", [])[:5]:
            why = item.get("why_this_priority", "")[:60]
            pri = item.get("calibrated_priority", item.get("priority", "?"))
            score = item.get("raw_score", item.get("score", 0))
            print(f"    [{pri}] {item['title']} (score: {score}) -- {why}")
        print(f"  output_file           : {HERMES / 'outputs' / 'research_scoring' / 'calibrated_attention_queue.json'}")
        print("  broad_vault_scan      : No")
        print("  protected_repo_scanned: No")
        return result
    else:
        _section("ATTENTION-QUEUE")
        result = build_attention_queue()
        print(f"  generated_at          : {result['generated_at']}")
        print(f"  queue_size            : {result['queue_size']}")
        print(f"  p0_items              : {result['summary']['p0_items']}")
        print(f"  p1_items              : {result['summary']['p1_items']}")
        print(f"  review_required       : {result['summary']['review_required']}")
        print(f"  blocking              : {result['summary']['blocking']}")
        print(f"  next_action           : {result['next_operator_action'][:80]}")
        for item in result.get("queue", [])[:5]:
            print(f"    [{item['priority']}] {item['title']} (score: {item['score']})")
        print(f"  output_file           : {HERMES / 'outputs' / 'research_scoring' / 'operator_attention_queue.json'}")
        print("  broad_vault_scan      : No")
        print("  protected_repo_scanned: No")
        return result


def cmd_research_score_status() -> dict:
    """Report research scoring engine status."""
    _section("RESEARCH-SCORE-STATUS")
    status = research_score_status()
    print(f"  scores_generated_at   : {status['scores_generated_at'] or 'not yet run'}")
    print(f"  score_count           : {status['score_count']}")
    print(f"  P0/P1/P2/P3           : {status['p0_count']}/{status['p1_count']}/{status['p2_count']}/{status['p3_count']}")
    print(f"  frontier_priority_cnt : {status['frontier_priority_count']}")
    print(f"  attention_queue_size  : {status['attention_queue_size']}")
    print(f"  total_scoring_runs    : {status['total_scoring_runs']}")
    print(f"  latest_scores_file    : {status['latest_scores_file']}")
    print("  broad_vault_scan      : No")
    print("  protected_repo_scanned: No")
    return status


def cmd_research_score_calibrate() -> dict:
    """Run calibrated scoring: raised thresholds, P0 gate, caps, dedup, explanations."""
    _section("RESEARCH-SCORE-CALIBRATE")
    result = calibrate_research_scores()
    print(f"  generated_at          : {result['generated_at']}")
    print(f"  score_count           : {result['score_count']}")
    print(f"  collapsed_duplicates  : {result['collapsed_duplicates']}")
    print(f"  p0_count              : {result['p0_count']} (cap: 5)")
    print(f"  p1_count              : {result['p1_count']} (cap: 15)")
    print(f"  p2_count              : {result['p2_count']}")
    print(f"  p3_count              : {result['p3_count']}")
    print(f"  downgraded_items      : {result['downgraded_items']}")
    top_p0 = [s for s in result.get("calibrated_items", []) if s.get("calibrated_priority") == "P0"][:5]
    if top_p0:
        print("  --- Top P0 items ---")
        for item in top_p0:
            print(f"    [P0] {item['title']} (score: {item['raw_score']})")
            print(f"         {item.get('why_this_priority', '')[:80]}")
    print(f"  output_file           : {HERMES / 'outputs' / 'research_scoring' / 'calibrated_scores.json'}")
    print("  broad_vault_scan      : No")
    print("  protected_repo_scanned: No")
    return result


def cmd_research_lifecycle() -> dict:
    """Classify all research items by lifecycle state and write lifecycle_status.json."""
    _section("RESEARCH-LIFECYCLE")
    result = run_research_lifecycle()
    print(f"  generated_at          : {result['generated_at']}")
    print(f"  total_items           : {result['total_items']}")
    print(f"  [New]                 : {result['new_count']}")
    print(f"  [Active]              : {result['active_count']}")
    print(f"  [Stale]               : {result['stale_count']}")
    print(f"  [Archived]            : {result['archived_count']}")
    print(f"  [Resurrected]         : {result['resurrected_count']}")
    print(f"  notes_deleted         : No")
    print(f"  archive_method        : metadata_only")
    print(f"  output_file           : {HERMES / 'outputs' / 'research_lifecycle' / 'lifecycle_status.json'}")
    print("  broad_vault_scan      : No")
    print("  protected_repo_scanned: No")
    digest = format_lifecycle_digest(result)
    print()
    print(digest)
    return result


def cmd_stale_candidates() -> dict:
    """List research items in STALE state (inactive >30d)."""
    _section("STALE-CANDIDATES")
    result = get_stale_candidates()
    print(f"  generated_at          : {result['generated_at']}")
    print(f"  stale_count           : {result['stale_count']}")
    print(f"  stale_threshold_days  : {result['stale_threshold_days']}")
    print(f"  archive_threshold_days: {result['archive_threshold_days']}")
    for c in result.get("candidates", [])[:5]:
        print(f"    [STALE] {c['title']} (age: {c['age_days']:.0f}d)")
    print(f"  output_file           : {HERMES / 'outputs' / 'research_lifecycle' / 'stale_candidates.json'}")
    print(f"  notes_deleted         : No")
    print("  broad_vault_scan      : No")
    print("  protected_repo_scanned: No")
    return result


def cmd_archive_candidates() -> dict:
    """List research items in ARCHIVED state (inactive >90d). Metadata-only — no notes deleted."""
    _section("ARCHIVE-CANDIDATES")
    result = get_archive_candidates()
    print(f"  generated_at          : {result['generated_at']}")
    print(f"  archive_count         : {result['archive_count']}")
    print(f"  archive_threshold_days: {result['archive_threshold_days']}")
    print(f"  archive_method        : {result['governance']['archive_method']}")
    for c in result.get("candidates", [])[:5]:
        print(f"    [ARCHIVED] {c['title']} (age: {c['age_days']:.0f}d)")
    print(f"  output_file           : {HERMES / 'outputs' / 'research_lifecycle' / 'archive_candidates.json'}")
    print(f"  notes_deleted         : No")
    print("  broad_vault_scan      : No")
    print("  protected_repo_scanned: No")
    return result


def cmd_resurrection_candidates() -> dict:
    """List research items in RESURRECTED state (stale/archived but recently referenced)."""
    _section("RESURRECTION-CANDIDATES")
    result = get_resurrection_candidates()
    print(f"  generated_at          : {result['generated_at']}")
    print(f"  resurrection_count    : {result['resurrection_count']}")
    for c in result.get("candidates", [])[:5]:
        print(f"    [RESURRECTED] {c['title']} (age: {c['age_days']:.0f}d, frontiers: {c.get('frontier_links', 0)})")
    print(f"  output_file           : {HERMES / 'outputs' / 'research_lifecycle' / 'resurrection_candidates.json'}")
    print(f"  auto_promotion        : No")
    print("  broad_vault_scan      : No")
    print("  protected_repo_scanned: No")
    return result


def cmd_research_lifecycle_status() -> dict:
    """Report lifecycle engine status, counts, and output file paths."""
    _section("RESEARCH-LIFECYCLE-STATUS")
    status = research_lifecycle_status()
    print(f"  lifecycle_run_at      : {status['lifecycle_run_at'] or 'not yet run'}")
    print(f"  total_items           : {status['total_items']}")
    print(f"  new / active / stale  : {status['new_count']} / {status['active_count']} / {status['stale_count']}")
    print(f"  archived / resurrected: {status['archived_count']} / {status['resurrected_count']}")
    print(f"  total_lifecycle_runs  : {status['total_lifecycle_runs']}")
    print(f"  stale_candidates_file : {status['stale_candidates_file']}")
    print(f"  archive_candidates_file: {status['archive_candidates_file']}")
    print(f"  notes_deleted         : No")
    print(f"  archive_method        : metadata_only")
    print("  broad_vault_scan      : No")
    print("  protected_repo_scanned: No")
    return status


def cmd_priority_distribution() -> dict:
    """Show priority distribution across all scored items."""
    _section("PRIORITY-DISTRIBUTION")
    result = build_priority_distribution()
    raw = result.get("raw_distribution", {}).get("counts", {})
    cal = result.get("calibrated_distribution", {}).get("counts", {})
    noise = result.get("noise_reduction", {})
    print(f"  generated_at          : {result['generated_at']}")
    print(f"  --- Raw (Phase 40) ---")
    print(f"    P0: {raw.get('P0', 0)}  P1: {raw.get('P1', 0)}  P2: {raw.get('P2', 0)}  P3: {raw.get('P3', 0)}")
    print(f"  --- Calibrated (Phase 41) ---")
    print(f"    P0: {cal.get('P0', 0)}  P1: {cal.get('P1', 0)}  P2: {cal.get('P2', 0)}  P3: {cal.get('P3', 0)}")
    print(f"  p0_reduced_by         : {noise.get('p0_reduced_by', 0)}")
    print(f"  p1_reduced_by         : {noise.get('p1_reduced_by', 0)}")
    print(f"  output_file           : {HERMES / 'outputs' / 'research_scoring' / 'priority_distribution.json'}")
    print("  broad_vault_scan      : No")
    print("  protected_repo_scanned: No")
    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="hermes_worker",
        description="Hermes Research Worker — scaffold phase CLI (research-only, no runtime authority).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print scaffold status and check paths/docs. Does not call any model.",
    )
    parser.add_argument(
        "--check-paths",
        action="store_true",
        help="Report canonical paths and startup docs. No writes.",
    )
    parser.add_argument(
        "--update-compact-state",
        action="store_true",
        help=(
            "When combined with --dry-run, write dry-run results to "
            "QUANT_OS_COMPACT_STATE.md. "
            "Only writes that single file. Must be explicitly passed."
        ),
    )
    parser.add_argument(
        "--check-knowledge",
        action="store_true",
        help="Validate fixed Obsidian knowledge files. No model calls.",
    )
    parser.add_argument(
        "--memory-health",
        action="store_true",
        help="Write bounded Obsidian memory health report. No broad vault scan.",
    )
    parser.add_argument(
        "--semantic-health",
        action="store_true",
        help="Write semantic link health report from allowed notes only. No model calls.",
    )
    parser.add_argument(
        "--build-links",
        action="store_true",
        help="Build semantic entity registry and health report. No regular note mutation.",
    )
    parser.add_argument(
        "--evidence",
        action="store_true",
        help="Score evidence maturity and write promotion dashboards. No model calls.",
    )
    parser.add_argument(
        "--promotion",
        action="store_true",
        help="Alias for --evidence. Writes promotion outputs only.",
    )
    parser.add_argument(
        "--research-state",
        action="store_true",
        help="Write derived research state dashboards. No model calls or broad scans.",
    )
    parser.add_argument(
        "--next-research",
        action="store_true",
        help="Write and print next best research actions.",
    )
    parser.add_argument(
        "--task-queue",
        action="store_true",
        help="Write advisory research task queue dashboards. No execution authority.",
    )
    parser.add_argument(
        "--next-task",
        action="store_true",
        help="Write queue dashboards and print the highest-utility advisory task.",
    )
    parser.add_argument(
        "--map-replay-evidence",
        action="store_true",
        help="Map weak signals to replay evidence sources. Does not run replay jobs.",
    )
    parser.add_argument(
        "--replay-queue",
        action="store_true",
        help="Write replay collection queue and print the highest-priority mapping.",
    )
    parser.add_argument(
        "--replay-plan",
        action="store_true",
        help="Write operator-reviewed replay command plans. Does not execute commands.",
    )
    parser.add_argument(
        "--next-replay-action",
        action="store_true",
        help="Write replay plans and print the next operator action.",
    )
    parser.add_argument(
        "--review-replay-plans",
        action="store_true",
        help="Classify replay plans for operator approval. Does not approve or execute.",
    )
    parser.add_argument(
        "--replay-approval-dashboard",
        action="store_true",
        help="Write replay approval dashboard outputs. Does not approve automatically.",
    )
    parser.add_argument(
        "--approval-status",
        action="store_true",
        help="Parse exact operator approval markers. Does not execute commands.",
    )
    parser.add_argument(
        "--check-approvals",
        action="store_true",
        help="Check operator approval marker validity.",
    )
    parser.add_argument(
        "--intake-replay-results",
        action="store_true",
        help="Index and classify externally produced replay result files. Does not run replay.",
    )
    parser.add_argument(
        "--replay-result-status",
        action="store_true",
        help="Print replay result intake status and refresh intake dashboards.",
    )
    parser.add_argument(
        "--skills-status",
        action="store_true",
        help="Write universal AI skill startup layer status. No broad vault scan.",
    )
    parser.add_argument(
        "--route-skill",
        metavar="TASK_TEXT",
        help="Route task text to exactly one primary skill. No model calls.",
    )
    parser.add_argument(
        "--skill-router-status",
        action="store_true",
        help="Write deterministic skill router docs/status. No broad vault scan.",
    )
    parser.add_argument(
        "--skill-audit",
        action="store_true",
        help="Audit skill startup and routing compliance. No broad vault scan.",
    )
    parser.add_argument(
        "--startup-compliance",
        action="store_true",
        help="Write startup compliance report for AI workflow discipline.",
    )
    parser.add_argument(
        "--ollama-status",
        action="store_true",
        help="Check local Ollama/Qwen connectivity. Optional model probe with --model-probe.",
    )
    parser.add_argument(
        "--model-probe",
        action="store_true",
        help="When used with Ollama/governed startup commands, run one tiny local model probe.",
    )
    parser.add_argument(
        "--telegram-status",
        action="store_true",
        help="Check Telegram notification-only configuration without exposing secrets.",
    )
    parser.add_argument(
        "--telegram-setup",
        action="store_true",
        help="Print safe Telegram setup guidance. Does not expose secrets.",
    )
    parser.add_argument(
        "--telegram-chat-id-help",
        action="store_true",
        help="Print safe chat-id retrieval guidance. Does not expose token values.",
    )
    parser.add_argument(
        "--test-telegram",
        action="store_true",
        help="Send a Telegram test notification only if env config is enabled and complete.",
    )
    parser.add_argument(
        "--daily-startup",
        action="store_true",
        help="Run the daily governed startup sequence. No runtime or replay authority.",
    )
    parser.add_argument(
        "--notify-summary",
        action="store_true",
        help="Send a governed Telegram summary if Telegram is configured.",
    )
    parser.add_argument(
        "--summary-kind",
        choices=["startup", "research-state", "task-frontier", "stale-state", "contradiction"],
        default="startup",
        help="Summary kind for --notify-summary.",
    )
    parser.add_argument(
        "--startup-report",
        action="store_true",
        help="Write a local governed startup report under Hermes outputs.",
    )
    parser.add_argument(
        "--governed-startup",
        action="store_true",
        help="Run governed Hermes startup checks. No runtime or replay authority.",
    )
    parser.add_argument(
        "--refresh-continuity",
        action="store_true",
        help="With --governed-startup or --daily-startup, refresh scoped research-state/task-queue/skill dashboards.",
    )
    parser.add_argument(
        "--notify-telegram",
        action="store_true",
        help="With --governed-startup or --daily-startup, send notification-only startup summary if configured.",
    )
    parser.add_argument(
        "--write-startup-report",
        action="store_true",
        help="With --daily-startup, also write a local startup report.",
    )
    parser.add_argument(
        "--frontier-pressure",
        action="store_true",
        help="Summarize highest-pressure cognition zones. Advisory-only.",
    )
    parser.add_argument(
        "--cognition-status",
        action="store_true",
        help="Build full bounded cognition runtime status and dashboard export.",
    )
    parser.add_argument(
        "--proposal-queue",
        action="store_true",
        help="Summarize DRAFT-only proposal queue and aging. No activation authority.",
    )
    parser.add_argument(
        "--session-guidance",
        action="store_true",
        help="Generate session start guidance from frontier pressure and proposals.",
    )
    parser.add_argument(
        "--daily-cognition-summary",
        action="store_true",
        help="Generate daily governed cognition summary for operator review.",
    )
    parser.add_argument(
        "--cognition-dashboard",
        action="store_true",
        help="Write read-only cognition dashboard export.",
    )
    parser.add_argument(
        "--cognitive-drift",
        action="store_true",
        help="Summarize stale theories, contradiction pressure, and weak-signal aging.",
    )
    parser.add_argument(
        "--cognition-graph",
        action="store_true",
        help="Summarize canonical entity, frontier, proposal, and replay cognition linkage.",
    )
    parser.add_argument(
        "--cognition-memory",
        action="store_true",
        help="Write bounded append-first cognition memory snapshot. Advisory-only.",
    )
    parser.add_argument(
        "--pressure-history",
        action="store_true",
        help="Summarize longitudinal frontier and contradiction pressure history.",
    )
    parser.add_argument(
        "--proposal-history",
        action="store_true",
        help="Summarize governed proposal lifecycle states and aging.",
    )
    parser.add_argument(
        "--cognition-timeline",
        action="store_true",
        help="Summarize frontier, contradiction, proposal, and drift timeline state.",
    )
    parser.add_argument(
        "--research-heatmap",
        action="store_true",
        help="Summarize operator attention hotspots from cognition history.",
    )
    parser.add_argument(
        "--agent-coordination",
        action="store_true",
        help="Summarize governed agent coordination and frontier ownership.",
    )
    parser.add_argument(
        "--cognition-arbitration",
        action="store_true",
        help="Summarize cognition conflicts, proposal collisions, and contradiction-first arbitration.",
    )
    parser.add_argument(
        "--cross-frontier-intelligence",
        action="store_true",
        help="Summarize cross-frontier dependency and pressure propagation signals.",
    )
    parser.add_argument(
        "--entity-relationships",
        action="store_true",
        help="Summarize canonical entity relationship and pressure propagation graph.",
    )
    parser.add_argument(
        "--multi-agent-timeline",
        action="store_true",
        help="Summarize multi-agent frontier, contradiction, proposal, and replay cognition timelines.",
    )
    parser.add_argument(
        "--cognitive-workload",
        action="store_true",
        help="Summarize workload hotspots, proposal backlog, and contradiction density.",
    )
    parser.add_argument(
        "--cognition-quality",
        action="store_true",
        help="Summarize weak-signal-only cognition quality metrics.",
    )
    parser.add_argument(
        "--emergent-patterns",
        action="store_true",
        help="Summarize weak-signal-only emergent cognition motifs and pressure patterns.",
    )
    parser.add_argument(
        "--cognition-cascades",
        action="store_true",
        help="Summarize bounded cognition cascade propagation signals.",
    )
    parser.add_argument(
        "--cognitive-stability",
        action="store_true",
        help="Summarize cognitive stability, volatility, and continuity robustness.",
    )
    parser.add_argument(
        "--meta-cognition",
        action="store_true",
        help="Summarize bounded cognition-about-cognition and fragmentation signals.",
    )
    parser.add_argument(
        "--cognitive-compression",
        action="store_true",
        help="Summarize bounded cognition compression clusters.",
    )
    parser.add_argument(
        "--strategic-routing",
        action="store_true",
        help="Summarize high-leverage frontiers and cognition bottlenecks.",
    )
    parser.add_argument(
        "--long-horizon-continuity",
        action="store_true",
        help="Summarize long-horizon theory, contradiction, and frontier continuity.",
    )
    parser.add_argument(
        "--generate-proposals",
        action="store_true",
        help="Generate bounded DRAFT-only emergent proposal candidates.",
    )
    parser.add_argument(
        "--generate-proposals-fast",
        action="store_true",
        help="Generate DRAFT proposals from fast cognition index candidates only.",
    )
    parser.add_argument(
        "--proposal-generation-status",
        action="store_true",
        help="Report generated proposal notes, latest JSON output, and duplicate prevention status.",
    )
    parser.add_argument(
        "--use-index",
        action="store_true",
        help="With --proposal-generation-status, report fast index proposal output status.",
    )
    parser.add_argument(
        "--notify-generated-proposals",
        action="store_true",
        help="Send a Telegram digest for newly generated proposals if configured. Advisory-only.",
    )
    parser.add_argument(
        "--proposal-alert-preview",
        action="store_true",
        help="Write a local Markdown preview of the generated proposal Telegram alert.",
    )
    parser.add_argument(
        "--cognition-index",
        action="store_true",
        help="Build incremental Obsidian cognition index outputs. Vault Markdown only.",
    )
    parser.add_argument(
        "--cognition-index-status",
        action="store_true",
        help="Report fast cognition index status and cache counters.",
    )
    parser.add_argument(
        "--cognition-candidates",
        action="store_true",
        help="Report bounded cognition candidates from the fast index.",
    )
    parser.add_argument(
        "--external-ingestion-status",
        action="store_true",
        help="Create/check governed external research ingestion structure and queue status.",
    )
    parser.add_argument(
        "--external-ingest-text",
        action="store_true",
        help="Create a DRAFT external research note from manually supplied text.",
    )
    parser.add_argument(
        "--external-ingest-url-draft",
        action="store_true",
        help="Create a queued DRAFT note for an operator-provided URL without browsing.",
    )
    parser.add_argument(
        "--external-research-digest",
        action="store_true",
        help="Write a concise digest of external research DRAFT notes.",
    )
    parser.add_argument(
        "--external-signal-bridge",
        action="store_true",
        help="Bridge external DRAFT notes to internal cognition candidates.",
    )
    parser.add_argument(
        "--external-bridge-status",
        action="store_true",
        help="Report external signal bridge outputs and counts.",
    )
    parser.add_argument(
        "--create-proposals",
        action="store_true",
        help="With --external-signal-bridge, also create governed DRAFT proposal notes.",
    )
    parser.add_argument(
        "--source-type",
        choices=["YOUTUBE", "X_THREADS", "GITHUB", "BLOGS", "PAPERS", "POLYMARKET", "CRYPTO_MARKET_STRUCTURE", "INGESTION_QUEUE"],
        help="Source type for external ingestion commands.",
    )
    parser.add_argument(
        "--title",
        help="Title for external ingestion commands.",
    )
    parser.add_argument(
        "--text",
        help="Manual text snippet for --external-ingest-text.",
    )
    parser.add_argument(
        "--url",
        help="Operator-provided URL for --external-ingest-url-draft or --external-intake-url. Hermes does not browse it.",
    )
    # Phase 38 — Manual Intake UX
    parser.add_argument(
        "--external-intake-status",
        action="store_true",
        help="Report manual intake queue status and source registry model (Phase 38).",
    )
    parser.add_argument(
        "--external-intake-url",
        action="store_true",
        help="Queue an operator-provided URL as a DRAFT manual intake note. No browsing. Requires --source-type, --title, --url.",
    )
    parser.add_argument(
        "--external-intake-text",
        action="store_true",
        help="Ingest operator-supplied text as a DRAFT manual intake note. Requires --source-type, --title, --text.",
    )
    parser.add_argument(
        "--external-intake-digest",
        action="store_true",
        help="Build digest of queued manual intake notes. Use --notify-telegram to send Telegram alert.",
    )
    parser.add_argument(
        "--bridge-after",
        action="store_true",
        help="With --external-intake-text, run bridge synthesis after intake note is created. Text-backed signals only.",
    )
    # Phase 39 — Scheduled Research Loop
    parser.add_argument(
        "--research-loop-start",
        action="store_true",
        help="Start the governed bounded research loop (blocking). Research-only, no trading, no replay.",
    )
    parser.add_argument(
        "--research-loop-stop",
        action="store_true",
        help="Request graceful stop of a running research loop.",
    )
    parser.add_argument(
        "--research-loop-status",
        action="store_true",
        help="Report research loop status, cycle count, and last digest.",
    )
    parser.add_argument(
        "--research-loop-once",
        action="store_true",
        help="Run one complete research cycle (all 5 stages) and return summary.",
    )
    parser.add_argument(
        "--daily-cognition-digest",
        action="store_true",
        help="Build the daily cognition digest and optionally send via Telegram (--notify-telegram).",
    )
    parser.add_argument(
        "--cycle-interval",
        type=int,
        default=3600,
        help="Cycle interval in seconds for --research-loop-start. Default: 3600 (1 hour).",
    )
    # Phase 40 — Research Scoring + Frontier Priority Engine
    parser.add_argument(
        "--research-score",
        action="store_true",
        help="Score all research items across signal strength, freshness, pressure, and attention dimensions.",
    )
    parser.add_argument(
        "--frontier-priority",
        action="store_true",
        help="Build priority-ordered frontier list (P0 blocking → P3 watchlist).",
    )
    parser.add_argument(
        "--attention-queue",
        action="store_true",
        help="Build bounded operator attention queue of P0/P1 items requiring review.",
    )
    parser.add_argument(
        "--research-score-status",
        action="store_true",
        help="Report research scoring engine status, counts, and output file paths.",
    )
    # Phase 41 — Research Scoring Calibration + Noise Reduction
    parser.add_argument(
        "--research-score-calibrate",
        action="store_true",
        help="Run calibrated scoring with raised thresholds, P0 gate, caps, dedup, and explanations.",
    )
    parser.add_argument(
        "--priority-distribution",
        action="store_true",
        help="Show priority distribution and noise level across all scored items.",
    )
    parser.add_argument(
        "--calibrated",
        action="store_true",
        help="Use calibrated scoring mode (applies to --attention-queue).",
    )
    # Phase 42 — Research Lifecycle Engine
    parser.add_argument(
        "--research-lifecycle",
        action="store_true",
        help="Classify all research items by lifecycle state (NEW/ACTIVE/STALE/ARCHIVED/RESURRECTED).",
    )
    parser.add_argument(
        "--stale-candidates",
        action="store_true",
        help="List research items inactive >30d. No notes deleted.",
    )
    parser.add_argument(
        "--archive-candidates",
        action="store_true",
        help="List research items inactive >90d. Archive is metadata-only — no notes deleted.",
    )
    parser.add_argument(
        "--resurrection-candidates",
        action="store_true",
        help="List stale/archived items that have been recently referenced again.",
    )
    parser.add_argument(
        "--research-lifecycle-status",
        action="store_true",
        help="Report lifecycle engine status, counts, and output file paths.",
    )
    parser.add_argument(
        "--max-generated-proposals",
        type=int,
        default=3,
        help="Maximum proposals to generate with proposal generation commands. Default: 3.",
    )
    parser.add_argument(
        "--max-source-candidates",
        type=int,
        default=25,
        help="Maximum source candidates for --generate-proposals-fast. Default: 25.",
    )
    parser.add_argument(
        "--background-runtime",
        action="store_true",
        help=(
            "Start the governed bounded background runtime loop (blocking). "
            "Research-only: no trading, no replay, no vault mutation. "
            "Stop with --stop-runtime or by creating runtime/HERMES_STOP."
        ),
    )
    parser.add_argument(
        "--runtime-status",
        action="store_true",
        help="Print current background runtime loop state. Read-only.",
    )
    parser.add_argument(
        "--stop-runtime",
        action="store_true",
        help="Request graceful shutdown of the background runtime loop.",
    )
    parser.add_argument(
        "--runtime-telegram",
        action="store_true",
        help="With --background-runtime, enable optional Telegram summaries every 30 min.",
    )
    parser.add_argument(
        "--dashboard",
        action="store_true",
        help="Start the real-time rich terminal dashboard. Observability-only, read-only.",
    )
    parser.add_argument(
        "--runtime-ui",
        action="store_true",
        help="Alias for --dashboard.",
    )
    parser.add_argument(
        "--dashboard-web",
        action="store_true",
        help="Start the localhost-only read-only web dashboard on port 8484.",
    )
    parser.add_argument(
        "--web-port",
        type=int,
        default=WEB_DEFAULT_PORT,
        metavar="PORT",
        help=f"Port for --dashboard-web / --live. Default: {WEB_DEFAULT_PORT}. Binds to 127.0.0.1 ONLY.",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help=(
            "Start the unified Hermes live runtime (SINGLE COMMAND). "
            "Launches runtime loop + terminal dashboard + web dashboard + supervisor. "
            "Research-only. No trading. No replay. Press Ctrl+C to stop all."
        ),
    )
    parser.add_argument(
        "--live-profile",
        choices=list(LIVE_PROFILES.keys()),
        default="full",
        metavar="PROFILE",
        help=(
            "Runtime profile for --live. "
            "Choices: " + ", ".join(
                f"{k} ({v['description']})" for k, v in LIVE_PROFILES.items()
            ) + ". Default: full."
        ),
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="With --live, run without terminal dashboard UI (web dashboard only).",
    )
    parser.add_argument(
        "--dashboard-only",
        action="store_true",
        help="With --live, run terminal dashboard only (no web dashboard).",
    )
    parser.add_argument(
        "--telegram",
        action="store_true",
        help="With --live or --background-runtime, enable Telegram notifications.",
    )
    parser.add_argument(
        "--open-browser",
        action="store_true",
        help="With --live, auto-open the web dashboard in the default browser.",
    )

    args = parser.parse_args()

    if not any([
        args.dry_run,
        args.check_paths,
        args.check_knowledge,
        args.memory_health,
        args.semantic_health,
        args.build_links,
        args.evidence,
        args.promotion,
        args.research_state,
        args.next_research,
        args.task_queue,
        args.next_task,
        args.map_replay_evidence,
        args.replay_queue,
        args.replay_plan,
        args.next_replay_action,
        args.review_replay_plans,
        args.replay_approval_dashboard,
        args.approval_status,
        args.check_approvals,
        args.intake_replay_results,
        args.replay_result_status,
        args.skills_status,
        args.route_skill,
        args.skill_router_status,
        args.skill_audit,
        args.startup_compliance,
        args.ollama_status,
        args.telegram_status,
        args.telegram_setup,
        args.telegram_chat_id_help,
        args.test_telegram,
        args.governed_startup,
        args.daily_startup,
        args.notify_summary,
        args.startup_report,
        args.frontier_pressure,
        args.cognition_status,
        args.proposal_queue,
        args.session_guidance,
        args.daily_cognition_summary,
        args.cognition_dashboard,
        args.cognitive_drift,
        args.cognition_graph,
        args.cognition_memory,
        args.pressure_history,
        args.proposal_history,
        args.cognition_timeline,
        args.research_heatmap,
        args.agent_coordination,
        args.cognition_arbitration,
        args.cross_frontier_intelligence,
        args.entity_relationships,
        args.multi_agent_timeline,
        args.cognitive_workload,
        args.cognition_quality,
        args.emergent_patterns,
        args.cognition_cascades,
        args.cognitive_stability,
        args.meta_cognition,
        args.cognitive_compression,
        args.strategic_routing,
        args.long_horizon_continuity,
        args.generate_proposals,
        args.generate_proposals_fast,
        args.proposal_generation_status,
        args.notify_generated_proposals,
        args.proposal_alert_preview,
        args.cognition_index,
        args.cognition_index_status,
        args.cognition_candidates,
        args.external_ingestion_status,
        args.external_ingest_text,
        args.external_ingest_url_draft,
        args.external_research_digest,
        args.external_signal_bridge,
        args.external_bridge_status,
        args.external_intake_status,
        args.external_intake_url,
        args.external_intake_text,
        args.external_intake_digest,
        args.research_loop_start,
        args.research_loop_stop,
        args.research_loop_status,
        args.research_loop_once,
        args.daily_cognition_digest,
        args.research_score,
        args.frontier_priority,
        args.attention_queue,
        args.research_score_status,
        args.research_score_calibrate,
        args.priority_distribution,
        args.research_lifecycle,
        args.stale_candidates,
        args.archive_candidates,
        args.resurrection_candidates,
        args.research_lifecycle_status,
        args.background_runtime,
        args.runtime_status,
        args.stop_runtime,
        args.dashboard,
        args.runtime_ui,
        args.dashboard_web,
        args.live,
    ]):
        parser.print_help()
        sys.exit(0)

    if args.check_paths:
        cmd_check_paths()

    if args.dry_run:
        cmd_dry_run(update_compact=args.update_compact_state)

    if args.check_knowledge:
        cmd_check_knowledge(update_compact=True)

    if args.memory_health:
        cmd_memory_health(update_compact=True)

    if args.semantic_health:
        cmd_semantic_health(update_compact=True)

    if args.build_links:
        cmd_build_links(update_compact=True)

    if args.evidence:
        cmd_evidence(update_compact=True)

    if args.promotion:
        cmd_promotion(update_compact=True)

    if args.research_state:
        cmd_research_state(update_compact=True)

    if args.next_research:
        cmd_next_research(update_compact=True)

    if args.task_queue:
        cmd_task_queue(update_compact=True)

    if args.next_task:
        cmd_next_task(update_compact=True)

    if args.map_replay_evidence:
        cmd_map_replay_evidence(update_compact=True)

    if args.replay_queue:
        cmd_replay_queue(update_compact=True)

    if args.replay_plan:
        cmd_replay_plan(update_compact=True)

    if args.next_replay_action:
        cmd_next_replay_action(update_compact=True)

    if args.review_replay_plans:
        cmd_review_replay_plans(update_compact=True)

    if args.replay_approval_dashboard:
        cmd_replay_approval_dashboard(update_compact=True)

    if args.approval_status:
        cmd_approval_status(update_compact=True)

    if args.check_approvals:
        cmd_check_approvals(update_compact=True)

    if args.intake_replay_results:
        cmd_intake_replay_results(update_compact=True)

    if args.replay_result_status:
        cmd_replay_result_status(update_compact=True)

    if args.skills_status:
        cmd_skills_status()

    if args.route_skill:
        cmd_route_skill(args.route_skill)

    if args.skill_router_status:
        cmd_skill_router_status(update_compact=True)

    if args.skill_audit:
        cmd_skill_audit(update_compact=True)

    if args.startup_compliance:
        cmd_startup_compliance(update_compact=True)

    if args.ollama_status:
        cmd_ollama_status(model_probe=args.model_probe)

    if args.telegram_status:
        cmd_telegram_status(test=False)

    if args.telegram_setup:
        cmd_telegram_setup()

    if args.telegram_chat_id_help:
        cmd_telegram_chat_id_help()

    if args.test_telegram:
        cmd_telegram_status(test=True)

    if args.governed_startup:
        cmd_governed_startup(
            refresh_continuity=args.refresh_continuity,
            notify_telegram=args.notify_telegram,
            model_probe=args.model_probe,
        )

    if args.daily_startup:
        cmd_daily_startup(
            refresh_continuity=args.refresh_continuity,
            notify_telegram=args.notify_telegram,
            write_report=args.write_startup_report,
        )

    if args.notify_summary:
        cmd_notify_summary(kind=args.summary_kind)

    if args.startup_report:
        cmd_startup_report(model_probe=args.model_probe)

    if args.frontier_pressure:
        cmd_frontier_pressure()

    if args.proposal_queue:
        cmd_proposal_queue()

    if args.session_guidance:
        cmd_session_guidance()

    if args.cognition_status:
        cmd_cognition_status()

    if args.daily_cognition_summary:
        cmd_daily_cognition_summary()

    if args.cognition_dashboard:
        cmd_cognition_dashboard()

    if args.cognitive_drift:
        cmd_cognitive_drift()

    if args.cognition_graph:
        cmd_cognition_graph()

    if args.cognition_memory:
        cmd_cognition_memory()

    if args.pressure_history:
        cmd_pressure_history()

    if args.proposal_history:
        cmd_proposal_history()

    if args.cognition_timeline:
        cmd_cognition_timeline()

    if args.research_heatmap:
        cmd_research_heatmap()

    if args.agent_coordination:
        cmd_agent_coordination()

    if args.cognition_arbitration:
        cmd_cognition_arbitration()

    if args.cross_frontier_intelligence:
        cmd_cross_frontier_intelligence()

    if args.entity_relationships:
        cmd_entity_relationships()

    if args.multi_agent_timeline:
        cmd_multi_agent_timeline()

    if args.cognitive_workload:
        cmd_cognitive_workload()

    if args.cognition_quality:
        cmd_cognition_quality()

    if args.emergent_patterns:
        cmd_emergent_patterns()

    if args.cognition_cascades:
        cmd_cognition_cascades()

    if args.cognitive_stability:
        cmd_cognitive_stability()

    if args.meta_cognition:
        cmd_meta_cognition()

    if args.cognitive_compression:
        cmd_cognitive_compression()

    if args.strategic_routing:
        cmd_strategic_routing()

    if args.long_horizon_continuity:
        cmd_long_horizon_continuity()

    if args.generate_proposals:
        cmd_generate_proposals(
            max_proposals=args.max_generated_proposals,
            notify_telegram=args.notify_telegram,
        )

    if args.generate_proposals_fast:
        cmd_generate_proposals_fast(
            max_source_candidates=args.max_source_candidates,
            max_proposals=args.max_generated_proposals,
            notify_telegram=args.notify_telegram,
        )

    if args.proposal_generation_status:
        cmd_proposal_generation_status(use_index=args.use_index)

    if args.proposal_alert_preview:
        cmd_proposal_alert_preview()

    if args.notify_generated_proposals:
        cmd_notify_generated_proposals()

    if args.cognition_index:
        cmd_cognition_index()

    if args.cognition_index_status:
        cmd_cognition_index_status()

    if args.cognition_candidates:
        cmd_cognition_candidates()

    if args.external_ingestion_status:
        cmd_external_ingestion_status()

    if args.external_ingest_text:
        if not args.source_type or not args.title or not args.text:
            parser.error("--external-ingest-text requires --source-type, --title, and --text")
        cmd_external_ingest_text(source_type=args.source_type, title=args.title, text=args.text)

    if args.external_ingest_url_draft:
        if not args.title or not args.url:
            parser.error("--external-ingest-url-draft requires --title and --url")
        cmd_external_ingest_url_draft(source_type=args.source_type, title=args.title, url=args.url)

    if args.external_research_digest:
        cmd_external_research_digest(notify_telegram=args.notify_telegram)

    if args.external_bridge_status:
        cmd_external_bridge_status()

    if args.external_signal_bridge:
        cmd_external_signal_bridge(
            create_proposals=args.create_proposals,
            notify_telegram=args.notify_telegram,
        )

    # Phase 38 — Manual External Intake UX
    if args.external_intake_status:
        cmd_external_intake_status()

    if args.external_intake_url:
        if not (args.source_type and args.title and args.url):
            parser.error("--external-intake-url requires --source-type, --title, and --url")
        cmd_external_intake_url(source_type=args.source_type, title=args.title, url=args.url)

    if args.external_intake_text:
        if not (args.source_type and args.title and args.text):
            parser.error("--external-intake-text requires --source-type, --title, and --text")
        cmd_external_intake_text(
            source_type=args.source_type,
            title=args.title,
            text=args.text,
            bridge_after=args.bridge_after,
        )

    if args.external_intake_digest:
        cmd_external_intake_digest(notify_telegram=args.notify_telegram)

    # Phase 39 — Scheduled Research Loop
    if args.research_loop_start:
        cmd_research_loop_start(
            telegram=args.notify_telegram,
            cycle_interval=args.cycle_interval,
        )

    if args.research_loop_stop:
        cmd_research_loop_stop()

    if args.research_loop_status:
        cmd_research_loop_status()

    if args.research_loop_once:
        cmd_research_loop_once(telegram=args.notify_telegram)

    if args.daily_cognition_digest:
        cmd_daily_cognition_digest(notify_telegram=args.notify_telegram)

    # Phase 40 — Research Scoring + Frontier Priority Engine
    if args.research_score:
        cmd_research_score(notify_telegram=args.notify_telegram)

    if args.frontier_priority:
        cmd_frontier_priority()

    if args.attention_queue:
        cmd_attention_queue(calibrated=args.calibrated)

    if args.research_score_status:
        cmd_research_score_status()

    # Phase 41 — Research Scoring Calibration + Noise Reduction
    if args.research_score_calibrate:
        cmd_research_score_calibrate()

    if args.priority_distribution:
        cmd_priority_distribution()

    # Phase 42 — Research Lifecycle Engine
    if args.research_lifecycle:
        cmd_research_lifecycle()

    if args.stale_candidates:
        cmd_stale_candidates()

    if args.archive_candidates:
        cmd_archive_candidates()

    if args.resurrection_candidates:
        cmd_resurrection_candidates()

    if args.research_lifecycle_status:
        cmd_research_lifecycle_status()

    if args.background_runtime:
        cmd_background_runtime(telegram=args.runtime_telegram)

    if args.runtime_status:
        cmd_runtime_status()

    if args.stop_runtime:
        cmd_stop_runtime()

    if args.dashboard or args.runtime_ui:
        cmd_dashboard()

    if args.dashboard_web:
        cmd_web_dashboard(port=args.web_port)

    if args.live:
        cmd_live(
            profile=args.live_profile,
            telegram=args.telegram,
            headless=args.headless,
            dashboard_only=args.dashboard_only,
            web_port=args.web_port,
            open_browser=args.open_browser,
        )


if __name__ == "__main__":
    main()
