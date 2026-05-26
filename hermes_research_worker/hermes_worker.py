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
import json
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
    build_research_brief_message,
    build_contradiction_advisory_message,
    build_research_state_message,
    build_stale_state_warning,
    build_startup_summary_message,
    build_task_frontier_message,
)
from hermes_telegram_formatter import (
    anti_spam_decision,
    ensure_utf8_stdout,
    format_attention_status_card,
    format_daily_digest_card,
    format_external_bridge_card,
    format_executable_farming_card,
    format_memory_decay_card,
    format_ontology_pressure_card,
    format_proposal_cards,
    format_session_edge_dashboard_card,
    write_telegram_preview,
)
from research_attention_engine import (
    attention_status_check,
    build_attention_status,
)
from memory_decay_engine import (
    build_memory_decay_status,
    memory_decay_status_check,
    stale_report_check,
    archive_candidates_check,
    memory_pressure_check,
)
from ontology_pressure_monitor import (
    build_ontology_pressure_status,
    ontology_pressure_check,
    entity_capacity_check,
    memory_debt_check,
    growth_pressure_check,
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
from hermes_curated_learning import (
    add_curated_source,
    curated_generate_proposals,
    curated_learning_digest,
    curated_learning_review,
    curated_learning_status,
)
from hermes_external_watchlist import (
    add_watchlist_query,
    watchlist_noise_status,
    watchlist_status,
    watchlist_summary,
)
from hermes_external_discovery import (
    add_rss_feed,
    approve_rss_feed,
    build_discovery_digest,
    build_rss_discovery_digest,
    discovery_provider_status,
    reject_rss_feed,
    real_provider_status,
    rss_feed_candidates,
    rss_feed_status,
    run_rss_discovery,
    run_real_discovery,
    run_mock_discovery,
)
from hermes_discovery_bridge import (
    build_discovery_bridge,
    discovery_bridge_status,
    format_discovery_bridge_digest,
)
from hermes_novel_synthesis import (
    build_novel_synthesis,
    format_synthesis_telegram_digest,
    novel_synthesis_status,
)
from hermes_semantic_note_refactor import (
    run_semantic_note_refactor,
    semantic_note_refactor_status,
    format_refactor_telegram_digest,
)
from hermes_graph_intelligence import (
    build_graph_intelligence,
    format_graph_intelligence_digest,
    graph_intelligence_status,
)
from hermes_quant_reasoning import (
    build_quant_reasoning,
    format_quant_reasoning_telegram_digest,
    quant_reasoning_status,
)
from decision_memory_capture import (
    build_decision_record,
    build_operator_summary as build_decision_memory_summary,
    load_decision_record_from_map,
    move_decision_state,
    write_proposal as write_decision_proposal,
)
from decision_memory_graph import (
    build_decision_graph,
    decision_graph_status,
    load_decision_advisory_context,
)
from decision_link_enrichment import (
    link_enrichment_status,
    run_link_enrichment,
)
from hermes_telegram_formatter import (
    format_cognition_compression_card,
    format_compression_card,
    format_contradiction_dashboard_card,
    format_contradiction_governance_card,
    format_contradiction_review_card,
    format_decision_memory_card,
    format_decision_graph_card,
    format_discovery_cooldown_card,
    format_executable_reality_card,
    format_external_dedup_card,
    format_external_queue_card,
    format_graph_health_card,
    format_ingestion_gate_card,
    format_link_enrichment_card,
    format_operator_action_card,
    format_post_compression_graph_card,
)
from hermes_governance_router import (
    run_governance_check,
    governance_status_check,
    SUPPRESSED_KINDS,
    compute_executable_reality,
)
from operator_action_center import (
    run_operator_action_center,
    operator_action_status_check,
)
from ingestion_dedup_gate import (
    build_gate_status,
    gate_status_check,
    blocked_ingestions_check,
    cooldown_status_check,
)
from discovery_query_cooldown import (
    build_cooldown_status as build_discovery_cooldown_status,
    cooldown_frontiers_check,
    frontier_saturation_check,
    blocked_frontiers_check,
    cooldown_actions_check,
)
from post_compression_graph_repair import (
    build_post_compression_status,
    post_compression_status_check,
    decision_orphan_report_check,
    graph_repair_plan_check,
)
from decision_orphan_isolator import (
    build_isolation_dry_run,
    build_isolation_apply,
    isolation_plan_check,
    isolation_registry_check,
)
from memory_debt_observatory import (
    build_memory_debt_status as build_memory_debt_observatory_status,
    memory_debt_status_check,
    memory_hotspots_check,
    memory_archive_plan_check,
)
from compression_archive_lifecycle import (
    build_compression_archive_status,
    compression_archive_status_check,
    compression_archive_plan_check,
    compression_archive_registry_check,
)
from secondary_memory_debt_reducer import (
    build_secondary_memory_status,
    secondary_memory_status_check,
    secondary_memory_plan_check,
    secondary_memory_registry_check,
)
from manual_memory_review_planner import (
    build_manual_memory_review_status,
    manual_review_status_check,
    manual_review_plan_check,
)
from contradiction_memory import (
    build_contradiction_status,
    create_contradiction,
    contradiction_status_check,
    contradiction_summary_check,
    transition_contradiction_state,
)
from contradiction_graph import (
    build_contradiction_graph,
    contradiction_graph_status,
    contradiction_links_check,
    contradiction_summary_graph_check,
)
from contradiction_review_queue import (
    build_contradiction_review_queue,
    contradiction_review_status_check,
)
from contradiction_resolution_notes import (
    build_contradiction_resolution_status,
    contradiction_resolution_status_check,
    contradiction_resolution_summary_check,
)
from contradiction_dashboard import build_contradiction_dashboard
from contradiction_governance_router import (
    build_contradiction_governance_status,
    contradiction_governance_status_check,
    contradiction_governance_routing_check,
)
from session_edge_review_plan import (
    build_session_edge_review_plan,
    session_edge_review_plan_check,
    session_edge_review_status_check,
)
from session_edge_evidence_collector_plan import (
    build_session_edge_collector_plan,
    session_edge_collector_status_check,
)
from session_edge_evidence_intake import (
    build_session_edge_intake_schema,
    session_edge_intake_status_check,
)
from session_edge_dashboard import build_session_edge_dashboard
from executable_review_queue import (
    build_executable_review_queue,
    executable_review_status_check,
)
from executable_approval_gate import (
    build_executable_approval_gate,
    executable_approval_status_check,
)
from executable_blocker_registry import (
    build_executable_blocker_registry,
    executable_blocker_status_check,
)
from executable_unlock_tracker import (
    build_executable_unlock_tracker,
    executable_unlock_status_check,
)
from executable_dashboard import (
    build_executable_dashboard,
    format_executable_dashboard_card,
)
from executable_operator_review import (
    build_executable_operator_review,
    executable_operator_review_status_check,
)
from executable_evidence_farming import (
    build_executable_farming_observatory,
    executable_farming_status_check,
)
from executable_farming_registry import (
    build_executable_farming_registry,
    executable_farming_target_status_check,
)
from executable_farming_progress import (
    build_executable_farming_progress,
    executable_farming_progress_status_check,
)
from executable_farming_dashboard import (
    build_executable_farming_dashboard,
)
from executable_unlock_pressure import (
    build_executable_unlock_pressure,
    executable_unlock_pressure_status_check,
)
from bridge_pipeline_gate import bridge_gate_status
from historical_saturation_bootstrap import (
    build_historical_saturation_registry,
    historical_saturation_status,
)
from compression_executor import (
    apply_compression,
    build_compression_plan as build_executor_compression_plan,
    dry_run_compression,
)
from cognition_compression_engine import (
    build_compression_status,
    compression_status_check,
    duplicate_report_check,
)
from graph_repair_monitor import (
    build_graph_repair_status,
    graph_repair_status_check,
    orphan_clusters_check,
)
from external_research_dedup_planner import (
    build_external_dedup_status,
    external_dedup_status_check,
    external_duplicate_report_check,
    external_compression_review_check,
    external_ingestion_repeat_check,
)
from hermes_telegram_delivery_audit import (
    build_delivery_audit,
    format_delivery_audit_telegram,
)
from hermes_graph_visual_taxonomy import (
    build_graph_visual_taxonomy,
    graph_visual_taxonomy_status,
)
from hermes_real_ingestion import (
    real_ingestion_status,
    run_all_real_ingestion,
    run_youtube_discovery,
    run_x_discovery,
    run_github_ingestion_discovery,
    run_polymarket_discovery,
    load_approved_youtube_channels,
    load_approved_x_handles,
    load_approved_github_repos,
)
from hermes_synthesis_observatory import (
    build_frontier_explanations,
    format_observatory_telegram_digest,
    observatory_status,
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
    research_cycle_interval: int = 900,
    disable_research_loop: bool = False,
    enable_watchlist_loop: bool = True,
    watchlist_loop_provider: str = "MOCK",
    watchlist_loop_create_proposals: bool = False,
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
        research_loop_enabled=not disable_research_loop,
        research_cycle_interval=research_cycle_interval,
        watchlist_loop_enabled=enable_watchlist_loop,
        watchlist_loop_provider=watchlist_loop_provider,
        watchlist_loop_create_proposals=watchlist_loop_create_proposals,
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
        return build_research_brief_message(
            run_research_state(write_outputs=False),
            run_task_queue(write_outputs=False),
        )
    if kind == "task-frontier":
        return build_research_brief_message(
            run_research_state(write_outputs=False),
            run_task_queue(write_outputs=False),
        )
    if kind == "stale-state":
        return str(build_stale_state_warning()["message"])
    if kind == "contradiction":
        return build_contradiction_advisory_message()
    raise ValueError(f"Unsupported summary kind: {kind}")


def cmd_notify_summary(kind: str) -> dict:
    """Send a governed Telegram summary when configured; otherwise report safely."""
    _section("NOTIFY-SUMMARY")
    message = _summary_message(kind)
    anti_spam = anti_spam_decision(kind, message)
    if anti_spam["should_send"]:
        result = send_telegram_notification(message)
    else:
        result = {"ok": False, "status": anti_spam["status"], "notification_sent": False}
    print(f"  summary_kind      : {kind}")
    print(f"  notification      : {result['status']}")
    print(f"  notification_sent : {'Yes' if result.get('notification_sent') else 'No'}")
    print(f"  anti_spam         : {anti_spam['status']}")
    print("  secrets_printed   : No")
    print("  runtime_authority : No")
    print("  replay_executed   : No")
    return {"kind": kind, "notification": result, "anti_spam": anti_spam, "secrets_printed": False}


def _load_json_file(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _telegram_preview_message(kind: str) -> str:
    if kind == "research-state":
        return build_research_brief_message(
            run_research_state(write_outputs=False),
            run_task_queue(write_outputs=False),
        )
    if kind == "daily-digest":
        result = daily_cognition_digest(notify_telegram=False)
        return format_daily_digest_card(result.get("digest_data", {}))
    if kind == "proposals":
        payload = _load_json_file(HERMES / "outputs" / "proposals" / "latest_generated_proposals.json")
        proposals = payload.get("proposals", [])
        return format_proposal_cards(proposals if isinstance(proposals, list) else [])
    if kind == "external-bridge":
        payload = _load_json_file(HERMES / "outputs" / "external_ingestion" / "latest_bridge_syntheses.json")
        return format_external_bridge_card(payload)
    if kind == "novel-synthesis":
        from hermes_telegram_formatter import format_novel_synthesis_card
        payload = _load_json_file(HERMES / "outputs" / "novel_synthesis" / "latest_synthesis_candidates.json")
        # Map stored format to what format_novel_synthesis_card expects
        candidates = payload.get("synthesis_candidates", [])
        result = {
            "total_sources_merged": payload.get("total_sources_merged", len(candidates)),
            "frontier_count": payload.get("frontier_count", 0),
            "proposal_count": payload.get("proposal_count", 0),
            "top_syntheses": candidates[:5],
            "source_types_merged": payload.get("source_type_counts", {}).keys() if isinstance(payload.get("source_type_counts"), dict) else [],
        }
        return format_novel_synthesis_card(result)
    if kind == "discovery-bridge":
        from hermes_telegram_formatter import format_discovery_bridge_intelligence_card
        payload = _load_json_file(HERMES / "outputs" / "external_watchlist" / "latest_discovery_bridge.json")
        return format_discovery_bridge_intelligence_card(payload)
    raise ValueError(f"Unsupported Telegram preview kind: {kind}")


def cmd_telegram_preview(kind: str) -> dict:
    """Write and print a beautiful Telegram preview without sending."""
    _section("TELEGRAM-PREVIEW")
    ensure_utf8_stdout()
    message = _telegram_preview_message(kind)
    preview = write_telegram_preview(kind, message)
    print(message)
    print()
    print(f"  preview_kind      : {kind}")
    print(f"  preview_path      : {preview['preview_path']}")
    print("  notification_sent : No")
    print("  secrets_printed   : No")
    return preview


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


def cmd_curated_learning_status() -> dict:
    _section("CURATED-LEARNING-STATUS")
    status = curated_learning_status()
    print(f"  status                : {status['status']}")
    print(f"  source_count          : {status['source_count']}")
    print(f"  trust_default         : {status['trust_status_default']}")
    print(f"  auto_trust_enabled    : {'Yes' if status['auto_trust_enabled'] else 'No'}")
    print(f"  autonomous_browsing   : {'Yes' if status['autonomous_browsing_enabled'] else 'No'}")
    print(f"  output_file           : {HERMES / 'outputs' / 'curated_learning' / 'curated_learning_status.json'}")
    return status


def cmd_curated_add_source(source_type: str, title: str) -> dict:
    _section("CURATED-ADD-SOURCE")
    result = add_curated_source(source_type=source_type, title=title)
    print(f"  status                : {result['status']}")
    print(f"  source_type           : {result['source_type']}")
    print(f"  title                 : {result['title']}")
    print(f"  trust_status          : {result['trust_status']}")
    print(f"  review_required       : {'Yes' if result['review_required'] else 'No'}")
    print(f"  duplicate_skipped     : {'Yes' if result['duplicate_skipped'] else 'No'}")
    print(f"  note_path             : {result['note_path']}")
    print("  autonomous_browsing   : No")
    return result


def cmd_curated_learning_digest() -> dict:
    _section("CURATED-LEARNING-DIGEST")
    ensure_utf8_stdout()
    digest = curated_learning_digest()
    print(digest["telegram_preview"])
    print()
    print(f"  source_count          : {digest['source_count']}")
    print(f"  proposal_count        : {digest['proposal_count']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'curated_learning' / 'latest_curated_learning_digest.json'}")
    print("  autonomous_browsing   : No")
    return digest


def cmd_curated_learning_review() -> dict:
    _section("CURATED-LEARNING-REVIEW")
    review = curated_learning_review()
    print(f"  review_count          : {review['review_count']}")
    print(f"  no_auto_trust         : {'Yes' if review['no_auto_trust'] else 'No'}")
    print(f"  output_file           : {HERMES / 'outputs' / 'curated_learning' / 'curated_learning_review.json'}")
    print("  operator_review       : required")
    return review


def cmd_curated_generate_proposals() -> dict:
    _section("CURATED-GENERATE-PROPOSALS")
    result = curated_generate_proposals()
    print(f"  proposal_count        : {result['proposal_count']}")
    for proposal in result["proposals"]:
        print(f"    - {proposal['title']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'curated_learning' / 'curated_learning_proposals.json'}")
    print("  status                : DRAFT only")
    print("  autonomous_browsing   : No")
    return result


def cmd_watchlist_status() -> dict:
    _section("WATCHLIST-STATUS")
    status = watchlist_status()
    print(f"  status                : {status['status']}")
    print(f"  query_count           : {status['query_count']}")
    print(f"  P0/P1/P2              : {status['priority_distribution'].get('P0', 0)}/{status['priority_distribution'].get('P1', 0)}/{status['priority_distribution'].get('P2', 0)}")
    print(f"  noise_filter_count    : {status['noise_filter_count']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'watchlist_status.json'}")
    print("  autonomous_browsing   : No")
    return status


def cmd_watchlist_add_query(priority: str, category: str, query: str) -> dict:
    _section("WATCHLIST-ADD-QUERY")
    result = add_watchlist_query(priority=priority, category=category, query=query)
    print(f"  status                : {result['status']}")
    print(f"  priority              : {result['priority']}")
    print(f"  category              : {result['category']}")
    print(f"  query                 : {result['query']}")
    print(f"  trust                 : {result['trust']}")
    print(f"  truth                 : {result['truth']}")
    print(f"  confidence            : {result['confidence']}")
    print(f"  operator_review       : {result['operator_review']}")
    print(f"  duplicate_skipped     : {'Yes' if result['duplicate_skipped'] else 'No'}")
    print(f"  noise_blocked         : {'Yes' if result['noise_blocked'] else 'No'}")
    print("  autonomous_browsing   : No")
    return result


def cmd_watchlist_summary() -> dict:
    _section("WATCHLIST-SUMMARY")
    summary = watchlist_summary()
    distribution = summary["priority_distribution"]
    print(f"  query_count           : {summary['query_count']}")
    print(f"  P0/P1/P2              : {distribution.get('P0', 0)}/{distribution.get('P1', 0)}/{distribution.get('P2', 0)}")
    print(f"  categories            : {len(summary['category_distribution'])}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'query_priority_summary.json'}")
    print("  auto_trust            : No")
    print("  auto_fact             : No")
    print("  auto_proposal         : No")
    print("  autonomous_browsing   : No")
    return summary


def cmd_watchlist_noise_status() -> dict:
    _section("WATCHLIST-NOISE-STATUS")
    status = watchlist_noise_status()
    print(f"  blocked_terms         : {status['blocked_term_count']}")
    for term in status["blocked_terms"]:
        print(f"    - {term}")
    print("  autonomous_browsing   : No")
    return status


def cmd_discovery_provider_status() -> dict:
    _section("DISCOVERY-PROVIDER-STATUS")
    status = discovery_provider_status()
    real_status = real_provider_status()
    print(f"  status                : {status['status']}")
    print(f"  active_provider       : {status['active_provider']}")
    print(f"  supported_sources     : {', '.join(status['supported_source_types'])}")
    print(f"  github_provider       : {real_status['github_provider']}")
    print(f"  rss_provider          : {real_status['rss_provider']}")
    print(f"  real_web_requests     : {'Yes' if status['real_web_requests_enabled'] else 'No'}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'provider_status.json'}")
    print("  autonomous_browsing   : No")
    return status


def cmd_watchlist_discover_mock(priority: str | None = None) -> dict:
    _section("WATCHLIST-DISCOVER-MOCK")
    summary = run_mock_discovery(priority=priority)
    print(f"  provider              : {summary['provider']}")
    print(f"  priority_filter       : {summary['priority_filter'] or 'ALL'}")
    print(f"  candidate_count       : {summary['candidate_count']}")
    print(f"  blocked_by_noise      : {summary['blocked_by_noise_filter']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'latest_discovery_candidates.json'}")
    print("  real_web_requests     : No")
    print("  autonomous_browsing   : No")
    return summary


def cmd_watchlist_discovery_digest(notify_telegram: bool = False) -> dict:
    _section("WATCHLIST-DISCOVERY-DIGEST")
    ensure_utf8_stdout()
    digest = build_discovery_digest()
    notification = None
    if notify_telegram:
        notification = send_telegram_notification(digest["digest_message"])
        digest["telegram_notification"] = notification
    print(digest["digest_message"])
    print()
    print(f"  candidate_count       : {digest['candidate_count']}")
    print(f"  blocked_by_noise      : {digest['blocked_by_noise_filter']}")
    print(f"  notify_telegram       : {'Yes' if notify_telegram else 'No'}")
    print(f"  notification_status   : {notification['status'] if notification else 'NOT_REQUESTED'}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'latest_discovery_digest.json'}")
    print("  real_web_requests     : No")
    print("  autonomous_browsing   : No")
    return digest


def cmd_discovery_bridge_status() -> dict:
    _section("DISCOVERY-BRIDGE-STATUS")
    status = discovery_bridge_status()
    print(f"  discovery_candidates  : {status['discovery_candidate_count']}")
    print(f"  bridge_note_count     : {status['bridge_note_count']}")
    print(f"  latest_bridged        : {status['latest_candidates_bridged']}")
    print(f"  latest_proposals      : {status['latest_proposals_created']}")
    print(f"  bridge_dir            : {status['bridge_dir']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'discovery_bridge_status.json'}")
    print("  autonomous_browsing   : No")
    print("  protected_repo_scanned: No")
    return status


def cmd_discovery_bridge(create_proposals: bool = False, notify_telegram: bool = False) -> dict:
    _section("DISCOVERY-BRIDGE")
    result = build_discovery_bridge(create_proposals=create_proposals)
    notification = None
    if notify_telegram:
        notification = send_telegram_notification(format_discovery_bridge_digest(result))
        result["telegram_notification"] = notification
        if result.get("bridge_gate_blocked_count", 0) > 0:
            governance_msg = (
                "Discovery bridge governance: "
                f"skipped {result.get('bridge_gate_blocked_count', 0)} blocked/cooldown "
                "bridge synthesis candidate(s). Advisory research queue unchanged for skipped items."
            )
            result["bridge_gate_telegram_notification"] = send_telegram_notification(governance_msg)
    print(f"  candidates_loaded     : {result['candidates_loaded']}")
    print(f"  candidates_bridged    : {result['candidates_bridged']}")
    print(f"  bridge_gate_checked   : {result.get('bridge_gate_checked_count', 0)}")
    print(f"  bridge_gate_skipped   : {result.get('bridge_gate_blocked_count', 0)}")
    print(f"  proposals_created     : {result['proposals_created_count']}")
    print(f"  duplicates_skipped    : {result['duplicates_skipped']}")
    print(f"  noise_blocked         : {result['noise_blocked_from_proposals']}")
    print(f"  latest_output         : {HERMES / 'outputs' / 'external_watchlist' / 'latest_discovery_bridge.json'}")
    print(f"  create_proposals      : {'Yes' if create_proposals else 'No'}")
    print(f"  notify_telegram       : {'Yes' if notify_telegram else 'No'}")
    print(f"  notification_status   : {notification['status'] if notification else 'NOT_REQUESTED'}")
    print("  autonomous_browsing   : No")
    print("  protected_repo_scanned: No")
    print("  replay_execution      : No")
    return result


def cmd_bridge_gate_status() -> dict:
    _section("BRIDGE-GATE-STATUS")
    ensure_utf8_stdout()
    result = bridge_gate_status()
    print(f"  status                : {result.get('status', 'UNKNOWN')}")
    print(f"  total_entries         : {result.get('total_entries', 0)}")
    print(f"  blocked_skipped_count : {result.get('blocked_skipped_count', 0)}")
    print(f"  dry_run_count         : {result.get('dry_run_count', 0)}")
    print(f"  output_file           : {result.get('output_file', '')}")
    print("  vault_mutated         : No")
    print("  protected_repo_scanned: No")
    print("  replay_execution      : No")
    return result


def cmd_bridge_gate_dry_run() -> dict:
    _section("BRIDGE-GATE-DRY-RUN")
    ensure_utf8_stdout()
    result = build_discovery_bridge(dry_run=True)
    print(f"  candidates_loaded     : {result.get('candidates_loaded', 0)}")
    print(f"  bridge_gate_checked   : {result.get('bridge_gate_checked_count', 0)}")
    print(f"  bridge_gate_allowed   : {result.get('bridge_gate_allowed_count', 0)}")
    print(f"  bridge_gate_skipped   : {result.get('bridge_gate_blocked_count', 0)}")
    print("  notes_created         : 0")
    print("  proposals_created     : 0")
    print("  vault_mutated         : No")
    print("  protected_repo_scanned: No")
    print("  replay_execution      : No")
    return result


def cmd_historical_saturation_bootstrap() -> dict:
    _section("HISTORICAL-SATURATION-BOOTSTRAP")
    ensure_utf8_stdout()
    result = build_historical_saturation_registry()
    print(f"  historical_clusters   : {result.get('historical_clusters_loaded', 0)}")
    print(f"  blocklist_count       : {result.get('blocklist_count', 0)}")
    print(f"  saturated_count       : {result.get('saturated_count', 0)}")
    print(f"  warning_count         : {result.get('warning_count', 0)}")
    print(f"  registry              : {result.get('outputs', {}).get('historical_saturation_registry', '')}")
    print(f"  blocklist             : {result.get('outputs', {}).get('historical_blocklist', '')}")
    print(f"  report                : {result.get('outputs', {}).get('saturation_bootstrap_report', '')}")
    print("  vault_mutated         : No")
    print("  protected_repo_scanned: No")
    print("  replay_execution      : No")
    print("  compression_executed  : No")
    return result


def cmd_historical_saturation_status() -> dict:
    _section("HISTORICAL-SATURATION-STATUS")
    ensure_utf8_stdout()
    result = historical_saturation_status()
    print(f"  status                : {result.get('status', 'UNKNOWN')}")
    print(f"  historical_clusters   : {result.get('historical_clusters_loaded', 0)}")
    print(f"  blocklist_count       : {result.get('blocklist_count', 0)}")
    print(f"  saturated_count       : {result.get('saturated_count', 0)}")
    print(f"  warning_count         : {result.get('warning_count', 0)}")
    print(f"  output_file           : {result.get('output_file', '')}")
    print("  vault_mutated         : No")
    print("  protected_repo_scanned: No")
    print("  replay_execution      : No")
    return result


def cmd_watchlist_discover_real(provider: str, priority: str | None = None) -> dict:
    _section("WATCHLIST-DISCOVER-REAL")
    summary = run_real_discovery(provider_name=provider, priority=priority)
    print(f"  provider              : {summary['provider']}")
    print(f"  status                : {summary['status']}")
    print(f"  priority_filter       : {summary['priority_filter'] or 'ALL'}")
    print(f"  candidate_count       : {summary['candidate_count']}")
    print(f"  blocked_by_noise      : {summary['blocked_by_noise_filter']}")
    print(f"  network_statuses      : {', '.join(summary['network_statuses']) if summary['network_statuses'] else 'NONE'}")
    output_name = "latest_github_discovery.json" if provider.upper() == "GITHUB" else "latest_rss_discovery.json"
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / output_name}")
    print("  explicit_operator_run : Yes")
    print("  x_twitter_scraping    : No")
    print("  youtube_scraping      : No")
    print("  browser_automation    : No")
    return summary


def cmd_rss_feed_status() -> dict:
    _section("RSS-FEED-STATUS")
    status = rss_feed_status()
    print(f"  status                : {status['status']}")
    print(f"  feed_count            : {status['feed_count']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'rss_feed_status.json'}")
    print("  arbitrary_url_crawl   : No")
    print("  html_scraping         : No")
    return status


def cmd_rss_add_feed(name: str, url: str, category: str) -> dict:
    _section("RSS-ADD-FEED")
    result = add_rss_feed(name=name, url=url, category=category)
    print(f"  status                : {result['status']}")
    print(f"  name                  : {result['name']}")
    print(f"  url                   : {result['url']}")
    print(f"  category              : {result['category']}")
    print(f"  trust_status          : {result['trust_status']}")
    print(f"  truth_status          : {result['truth_status']}")
    print(f"  operator_review       : {result['operator_review']}")
    print(f"  duplicate_skipped     : {'Yes' if result['duplicate_skipped'] else 'No'}")
    print("  auto_trust            : No")
    return result


def cmd_rss_discover() -> dict:
    _section("RSS-DISCOVER")
    summary = run_rss_discovery()
    print(f"  status                : {summary['status']}")
    print(f"  candidate_count       : {summary['candidate_count']}")
    print(f"  blocked_by_noise      : {summary['blocked_by_noise_filter']}")
    print(f"  network_statuses      : {', '.join(summary['network_statuses']) if summary['network_statuses'] else 'NONE'}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'latest_rss_discovery.json'}")
    print("  registry_only         : Yes")
    print("  arbitrary_url_crawl   : No")
    return summary


def cmd_rss_discovery_digest() -> dict:
    _section("RSS-DISCOVERY-DIGEST")
    ensure_utf8_stdout()
    digest = build_rss_discovery_digest()
    print(digest["digest_message"])
    print()
    print(f"  candidate_count       : {digest['candidate_count']}")
    print(f"  blocked_by_noise      : {digest['blocked_by_noise_filter']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'latest_rss_discovery_digest.json'}")
    print("  advisory_only         : Yes")
    return digest


def cmd_rss_feed_candidates() -> dict:
    _section("RSS-FEED-CANDIDATES")
    result = rss_feed_candidates()
    print(f"  candidate_count       : {result['candidate_count']}")
    for item in result["candidates"][:8]:
        print(f"    - {item['name']} [{item['category']}] {item['review_status']}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'rss_feed_candidates.json'}")
    print("  network_fetch         : No")
    print("  autonomous_approval   : No")
    return result


def cmd_rss_approve_feed(name: str) -> dict:
    _section("RSS-APPROVE-FEED")
    result = approve_rss_feed(name=name)
    print(f"  status                : {result['status']}")
    print(f"  name                  : {result.get('name', name)}")
    if result.get("url"):
        print(f"  url                   : {result['url']}")
    if result.get("reason"):
        print(f"  reason                : {result['reason']}")
    print(f"  duplicate_skipped     : {'Yes' if result.get('duplicate_skipped') else 'No'}")
    print("  network_fetch         : No")
    print("  autonomous_approval   : No")
    return result


def cmd_rss_reject_feed(name: str, reason: str) -> dict:
    _section("RSS-REJECT-FEED")
    result = reject_rss_feed(name=name, reason=reason)
    print(f"  status                : {result['status']}")
    print(f"  name                  : {result['name']}")
    print(f"  reason                : {result['reason']}")
    print(f"  duplicate_skipped     : {'Yes' if result.get('duplicate_skipped') else 'No'}")
    print(f"  output_file           : {HERMES / 'outputs' / 'external_watchlist' / 'rss_feed_approval_status.json'}")
    print("  network_fetch         : No")
    print("  autonomous_approval   : No")
    return result


def cmd_research_loop_start(
    telegram: bool = False,
    cycle_interval: int = 3600,
    watchlist_loop_enabled: bool = True,
    watchlist_loop_provider: str = "MOCK",
    watchlist_loop_create_proposals: bool = False,
) -> None:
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
        run_research_loop(
            telegram_enabled=telegram,
            cycle_interval=cycle_interval,
            watchlist_loop_enabled=watchlist_loop_enabled,
            watchlist_loop_provider=watchlist_loop_provider,
            watchlist_loop_create_proposals=watchlist_loop_create_proposals,
        )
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
    watchlist = status.get("watchlist_loop", {})
    print(f"  watchlist_provider    : {watchlist.get('provider', 'MOCK')}")
    print(f"  watchlist_candidates  : {watchlist.get('candidates_discovered', 0)}")
    print(f"  watchlist_bridged     : {watchlist.get('candidates_bridged', 0)}")
    print(f"  watchlist_proposals   : {watchlist.get('proposals_created', 0)}")
    print(f"  stop_requested        : {status['stop_requested']}")
    print(f"  status_file           : {status['loop_status_file']}")
    print("  autonomous_browsing   : No")
    print("  protected_repo_scanned: No")
    return status


def cmd_research_loop_once(
    telegram: bool = False,
    watchlist_loop_enabled: bool = True,
    watchlist_loop_provider: str = "MOCK",
    watchlist_loop_create_proposals: bool = False,
) -> dict:
    """Run one research cycle and return summary."""
    _section("RESEARCH-LOOP-ONCE")
    summary = run_research_once(
        telegram_enabled=telegram,
        watchlist_loop_enabled=watchlist_loop_enabled,
        watchlist_loop_provider=watchlist_loop_provider,
        watchlist_loop_create_proposals=watchlist_loop_create_proposals,
    )
    print(f"  cycle_start           : {summary['cycle_start']}")
    print(f"  cycle_end             : {summary['cycle_end']}")
    print(f"  stages_run            : {summary['stages_run']}")
    print(f"  stages_ok             : {summary['stages_ok']}")
    print(f"  stages_error          : {summary['stages_error']}")
    for stage_result in summary.get("stage_results", []):
        stage = stage_result.get("stage", "?")
        status = stage_result.get("status", "?")
        print(f"    [{status}] {stage}")
        if stage == "watchlist_discovery_bridge":
            print(f"      provider={stage_result.get('provider', 'MOCK')} candidates={stage_result.get('candidates_discovered', 0)} bridged={stage_result.get('candidates_bridged', 0)} proposals={stage_result.get('proposals_created', 0)}")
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
    watchlist = result["digest_data"].get("watchlist_discovery", {})
    print(f"  watchlist_provider    : {watchlist.get('provider', 'MOCK')}")
    print(f"  watchlist_candidates  : {watchlist.get('candidates', 0)}")
    print(f"  watchlist_bridged     : {watchlist.get('bridged', 0)}")
    print(f"  watchlist_proposals   : {watchlist.get('proposals', 0)}")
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
# Phase 52 — Novel Synthesis Engine
# ---------------------------------------------------------------------------

def cmd_novel_synthesis_status() -> dict:
    """Check novel synthesis engine structure and output status."""
    _section("NOVEL-SYNTHESIS-STATUS")
    status = novel_synthesis_status()
    print(f"  status                  : {status['status']}")
    print(f"  novel_synthesis_dir     : {status['novel_synthesis_dir']}")
    print(f"  emergent_frontiers_dir  : {status['emergent_frontiers_dir']}")
    print(f"  novel_synthesis_notes   : {status['novel_synthesis_note_count']}")
    print(f"  emergent_frontier_notes : {status['emergent_frontier_note_count']}")
    print(f"  latest_synthesis_count  : {status['latest_synthesis_count']}")
    print(f"  latest_frontier_count   : {status['latest_frontier_count']}")
    print(f"  registry_size           : {status['registry_size']}")
    print(f"  min_source_count        : {status['governance']['min_source_count']}")
    print(f"  max_frontiers_per_run   : {status['governance']['max_frontiers_per_run']}")
    print(f"  duplicate_prevention    : {status['governance']['duplicate_prevention']}")
    print(f"  output_dir              : {HERMES / 'outputs' / 'novel_synthesis'}")
    print("  truth_promotion         : No")
    print("  autonomous_trading      : No")
    print("  replay_execution        : No")
    print("  protected_repo_scanned  : No")
    return status


def cmd_novel_synthesis(
    create_frontiers: bool = False,
    create_proposals: bool = False,
    notify_telegram: bool = False,
) -> dict:
    """Run multi-source novel synthesis pipeline. DRAFT only."""
    _section("NOVEL-SYNTHESIS")
    result = build_novel_synthesis(
        create_frontiers=create_frontiers,
        create_proposals=create_proposals,
    )
    notification = None
    if notify_telegram:
        digest_msg = format_synthesis_telegram_digest(result)
        notification = send_telegram_notification(digest_msg)
        result["telegram_notification"] = notification
    print(f"  generated_at            : {result['generated_at']}")
    print(f"  total_sources_merged    : {result['total_sources_merged']}")
    print(f"  source_type_counts      : {result.get('source_type_counts', {})}")
    print(f"  synthesis_count         : {result['synthesis_count']}")
    print(f"  new_synthesis_count     : {result['new_synthesis_count']}")
    print(f"  duplicates_skipped      : {result['duplicates_skipped']}")
    print(f"  frontier_count          : {result['frontier_count']}")
    print(f"  proposal_count          : {result['proposal_count']}")
    print(f"  create_frontiers        : {'Yes' if create_frontiers else 'No'}")
    print(f"  create_proposals        : {'Yes' if create_proposals else 'No'}")
    print(f"  notify_telegram         : {'Yes' if notify_telegram else 'No'}")
    print(f"  notification_status     : {notification['status'] if notification else 'NOT_REQUESTED'}")
    top = result.get("top_syntheses", [])
    if top:
        print("  top_syntheses:")
        for synth in top[:3]:
            themes = " + ".join(synth.get("shared_themes", [])[:2])
            print(f"    [{synth['source_count']} sources] {synth['title']}")
            print(f"      {themes} -> {synth.get('hypothesis', '')[:70]}")
    print(f"  output_dir              : {HERMES / 'outputs' / 'novel_synthesis'}")
    print("  truth_status            : unverified (all outputs)")
    print("  confidence              : weak_signal (all outputs)")
    print("  operator_review         : required (all outputs)")
    print("  truth_promotion         : No")
    print("  autonomous_trading      : No")
    print("  replay_execution        : No")
    print("  protected_repo_scanned  : No")
    return result


# ---------------------------------------------------------------------------
# Phase 52A — Synthesis Observatory
# ---------------------------------------------------------------------------

def cmd_synthesis_observatory_status() -> dict:
    """Check synthesis observatory output structure. No writes."""
    _section("SYNTHESIS-OBSERVATORY-STATUS")
    status = observatory_status()
    print(f"  status                            : {status['status']}")
    print(f"  output_dir                        : {status['output_dir']}")
    print(f"  synthesis_candidates_available    : {status['synthesis_candidates_available']}")
    print(f"  explanations_built                : {status['explanations_built']}")
    print(f"  reason_graph_nodes                : {status['reason_graph_nodes']}")
    print(f"  lineage_entries                   : {status['lineage_entries']}")
    src = status.get("source_files", {})
    print(f"  synthesis_candidates_file         : {src.get('synthesis_candidates', 'N/A')}")
    gov = status.get("governance", {})
    print(f"  truth_status                      : {gov.get('truth_status', 'unverified')}")
    print(f"  operator_review                   : {gov.get('operator_review', 'required')}")
    print("  truth_promotion                   : No")
    print("  autonomous_trading                : No")
    print("  replay_execution                  : No")
    print("  protected_repo_scanned            : No")
    return status


def cmd_synthesis_observatory(notify_telegram: bool = False) -> dict:
    """Build frontier explainability layer from Phase 52 synthesis outputs. DRAFT only."""
    _section("SYNTHESIS-OBSERVATORY")
    result = build_frontier_explanations()
    notification = None
    if notify_telegram:
        top_exps = result.get("top_explanations", [])
        digest_msg = format_observatory_telegram_digest(top_exps)
        notification = send_telegram_notification(digest_msg)
        result["telegram_notification"] = notification
    print(f"  generated_at            : {result['generated_at']}")
    print(f"  explanation_count       : {result['explanation_count']}")
    print(f"  reason_graph_nodes      : {result['reason_graph_nodes']}")
    print(f"  reason_graph_edges      : {result['reason_graph_edges']}")
    print(f"  lineage_entries         : {result['lineage_entries']}")
    print(f"  notify_telegram         : {'Yes' if notify_telegram else 'No'}")
    print(f"  notification_status     : {notification['status'] if notification else 'NOT_REQUESTED'}")
    top_exps = result.get("top_explanations", [])
    if top_exps:
        print("  top_frontiers:")
        for exp in top_exps[:3]:
            print(f"    [{exp['source_count']} sources] {exp['frontier_title']}")
            print(f"      reason: {exp.get('reason_summary', '')[:80]}")
    gov = result.get("governance", {})
    print(f"  truth_status            : {gov.get('truth_status', 'unverified')} (all outputs)")
    print(f"  confidence              : {gov.get('confidence', 'weak_signal')} (all outputs)")
    print(f"  operator_review         : {gov.get('operator_review', 'required')} (all outputs)")
    print("  truth_promotion         : No")
    print("  autonomous_trading      : No")
    print("  replay_execution        : No")
    print("  protected_repo_scanned  : No")
    return result


# ---------------------------------------------------------------------------
# Phase 54 — Real External Ingestion
# ---------------------------------------------------------------------------

def cmd_real_ingestion_status() -> dict:
    """Check real ingestion registry and output status."""
    _section("REAL-INGESTION-STATUS")
    status = real_ingestion_status()
    print(f"  env_keys:")
    for k, v in status.get("env_keys", {}).items():
        print(f"    {k}: {v}")
    print(f"  note_directories:")
    for name, info in status.get("note_directories", {}).items():
        print(f"    {name}: {info['note_count']} notes")
    print(f"  outputs:")
    for name, info in status.get("outputs", {}).items():
        exists = "OK" if info["exists"] else "NOT YET CREATED"
        print(f"    {exists}  {name}")
    return status


def cmd_real_ingestion(
    provider: str | None = None,
    dry_run: bool = False,
) -> dict:
    """Run real ingestion for one or all approved providers."""
    label = provider.upper() if provider else "ALL"
    _section(f"REAL-INGESTION — {label}")
    providers = [provider] if provider else None
    result = run_all_real_ingestion(dry_run=dry_run, providers=providers)
    print(f"  dry_run               : {'Yes' if dry_run else 'No'}")
    print(f"  total_candidates      : {result.get('total_candidates', 0)}")
    print(f"  total_notes_created   : {result.get('total_notes_created', 0)}")
    for pname, presult in result.get("providers", {}).items():
        print(f"  [{pname}]")
        print(f"    candidates    : {presult.get('candidate_count', 0)}")
        print(f"    notes         : {len(presult.get('notes_created', []))}")
        print(f"    real_web      : {'Yes' if presult.get('real_web_requests') or presult.get('api_key_configured') else 'No (approved list)'}")
    print("  truth_promotion       : No")
    print("  runtime_modified      : No")
    print("  autonomous_expansion  : No")
    return result


# ---------------------------------------------------------------------------
# Phase 53B — Graph Visual Taxonomy
# ---------------------------------------------------------------------------

def cmd_graph_visual_taxonomy_status() -> dict:
    """Check status of graph visual taxonomy outputs."""
    _section("GRAPH-VISUAL-TAXONOMY-STATUS")
    status = graph_visual_taxonomy_status()
    print(f"  taxonomy_dir   : {status['taxonomy_dir']}")
    for name, info in status.get("outputs", {}).items():
        exists = "OK" if info["exists"] else "NOT YET CREATED"
        print(f"  {exists}  {name}")
    return status


def cmd_graph_visual_taxonomy() -> dict:
    """Build graph color groups, color mapping, and filter presets."""
    _section("GRAPH-VISUAL-TAXONOMY")
    result = build_graph_visual_taxonomy()
    print(f"  total_groups            : {result['total_groups']}")
    print(f"  total_presets           : {result['total_presets']}")
    print(f"  hidden_artifact_notes   : {result['hidden_artifact_notes']}")
    print(f"  obsidian_taxonomy_dir   : {result['obsidian_taxonomy_dir']}")
    print("  groups:")
    for g in result.get("group_summary", []):
        default = "visible" if g["show_by_default"] else "hidden"
        print(f"    {g['emoji'] if 'emoji' in g else ''} {g['label']:30s} {g['color']}  {g['note_count']:4d} notes  [{default}]")
    print("  recommended_graph_roots:")
    for root in result.get("recommended_local_graph_roots", []):
        print(f"    {root}")
    print("  truth_promotion         : No")
    print("  runtime_modified        : No")
    return result


# ---------------------------------------------------------------------------
# Phase 53A — Semantic Note Refactor
# ---------------------------------------------------------------------------

def cmd_semantic_note_refactor_status() -> dict:
    """Check state of the 4 target note directories without modifying them."""
    _section("SEMANTIC-NOTE-REFACTOR-STATUS")
    status = semantic_note_refactor_status()
    for d in status.get("directories", []):
        print(f"  {d['directory']}")
        print(f"    notes: {d['note_count']}  wikilinks: {d['existing_wikilinks']}")
    return status


def cmd_semantic_note_refactor(dry_run: bool = False) -> dict:
    """Transform metadata-dump notes into readable Markdown with wikilinks."""
    _section("SEMANTIC-NOTE-REFACTOR")
    result = run_semantic_note_refactor(dry_run=dry_run)
    print(f"  dry_run              : {'Yes' if dry_run else 'No'}")
    print(f"  total_notes_found    : {result['total_notes_found']}")
    print(f"  total_refactored     : {result['total_refactored']}")
    print(f"  total_wikilinks_added: {result['total_wikilinks_added']}")
    print(f"  total_errors         : {result['total_errors']}")
    for folder, r in result.get("results_by_folder", {}).items():
        print(f"    {folder}: {r['refactored']}/{r['notes_found']} notes, {r['wikilinks_added']} wikilinks")
    print("  truth_promotion      : No")
    print("  files_deleted        : No")
    print("  runtime_modified     : No")
    return result


# ---------------------------------------------------------------------------
# Phase 53A — Graph Intelligence
# ---------------------------------------------------------------------------

def cmd_graph_intelligence_status() -> dict:
    """Check graph intelligence output status."""
    _section("GRAPH-INTELLIGENCE-STATUS")
    status = graph_intelligence_status()
    print(f"  output_dir    : {status['output_dir']}")
    print(f"  obsidian_dir  : {status['obsidian_dir']}")
    for name, info in status.get("outputs", {}).items():
        exists = "OK" if info["exists"] else "NOT YET CREATED"
        print(f"  {exists}  {name}")
    return status


def cmd_graph_intelligence() -> dict:
    """Build graph entity index, link summary, clusters, and orphan report."""
    _section("GRAPH-INTELLIGENCE")
    result = build_graph_intelligence()
    print(f"  notes_scanned      : {result['notes_scanned']}")
    print(f"  entity_count       : {result['entity_count']}")
    print(f"  frontier_count     : {result['frontier_count']}")
    print(f"  linked_notes       : {result['linked_notes']}")
    print(f"  orphan_notes       : {result['orphan_notes']}")
    print(f"  graph_density      : {result['graph_density']:.1%}")
    print(f"  total_wikilinks    : {result['total_wikilinks']}")
    print(f"  unique_link_targets: {result['unique_link_targets']}")
    print(f"  cluster_count      : {result['cluster_count']}")
    print(f"  obsidian_index     : {result['obsidian_index']}")
    print(f"  output_dir         : {result['output_dir']}")
    print("  truth_promotion    : No")
    print("  runtime_modified   : No")
    return result


# ---------------------------------------------------------------------------
# Phase 56 - Quant Reasoning Layer
# ---------------------------------------------------------------------------

def cmd_quant_reasoning_status() -> dict:
    """Check quant reasoning layer structure and output status."""
    _section("QUANT-REASONING-STATUS")
    status = quant_reasoning_status()
    print(f"  status              : {status['status']}")
    print(f"  quant_reasoning_dir : {status['quant_reasoning_dir']}")
    print(f"  output_dir          : {status['output_dir']}")
    print(f"  graph_output_dir    : {status['graph_output_dir']}")
    print(f"  reasoning_notes     : {status['reasoning_note_count']}")
    for name, info in status.get("outputs", {}).items():
        exists = "OK" if info["exists"] else "NOT YET CREATED"
        print(f"  {exists}  {name}")
    print("  truth_status        : unverified")
    print("  confidence          : educational")
    print("  advisory_only       : Yes")
    print("  autonomous_trading  : No")
    print("  replay_execution    : No")
    print("  protected_repo_scan : No")
    return status


def cmd_quant_reasoning(notify_telegram: bool = False) -> dict:
    """Build quant reasoning notes, maps, and graph outputs."""
    _section("QUANT-REASONING")
    result = build_quant_reasoning()
    notification = None
    if notify_telegram:
        digest_msg = format_quant_reasoning_telegram_digest(result)
        notification = send_telegram_notification(digest_msg)
        result["telegram_notification"] = notification

    print(f"  generated_at        : {result['generated_at']}")
    print(f"  reasoning_chains    : {result['reasoning_chain_count']}")
    print(f"  formula_count       : {result['formula_count']}")
    print(f"  concept_count       : {result['concept_count']}")
    print(f"  frontier_links      : {result['frontier_links']}")
    print(f"  replay_links        : {result['replay_links']}")
    print(f"  reasoning_density   : {result['reasoning_density']:.1%}")
    print(f"  graph_nodes         : {result['graph_node_count']}")
    print(f"  graph_edges         : {result['graph_edge_count']}")
    print(f"  cluster_count       : {result['cluster_count']}")
    print(f"  notify_telegram     : {'Yes' if notify_telegram else 'No'}")
    print(f"  notification_status : {notification['status'] if notification else 'NOT_REQUESTED'}")
    print(f"  output_dir          : {result['output_dir']}")
    print(f"  graph_output_dir    : {result['graph_output_dir']}")
    print("  truth_status        : unverified")
    print("  confidence          : educational")
    print("  operator_review     : required")
    print("  truth_promotion     : No")
    print("  autonomous_trading  : No")
    print("  replay_execution    : No")
    print("  protected_repo_scan : No")
    return result


# ---------------------------------------------------------------------------
# Phase 53A — Telegram Delivery Audit
# ---------------------------------------------------------------------------

def cmd_telegram_delivery_audit() -> dict:
    """Build and print the Telegram delivery audit report."""
    _section("TELEGRAM-DELIVERY-AUDIT")
    result = build_delivery_audit()
    print(f"  audit_path         : {result['audit_path']}")
    print(f"  total_events       : {result['total_events']}")
    print(f"  sent_count         : {result['sent_count']}")
    print(f"  suppressed_total   : {result['suppressed_total']}")
    print(f"  suppressed_dup     : {result['suppressed_duplicate']}")
    print(f"  suppressed_ratelim : {result['suppressed_rate_limit']}")
    print(f"  skipped_total      : {result['skipped_total']}")
    print(f"  failed_count       : {result['failed_count']}")
    print(f"  delivery_rate      : {result['delivery_rate']:.1%}")
    print(f"  marker_updated_at  : {result['marker_updated_at']}")
    print("  secrets_printed    : No")
    per_kind = result.get("per_kind_anti_spam_state", [])
    if per_kind:
        print("  per_kind_state:")
        for k in per_kind[:6]:
            print(f"    [{k['kind']}] last_sent: {k['last_sent_at']}")
    return result


# ---------------------------------------------------------------------------
# Phase 58B — Decision Memory CLI commands
# ---------------------------------------------------------------------------

def cmd_decision_memory_status() -> dict:
    """Read cached or freshly-built decision memory status. No records created."""
    _section("DECISION-MEMORY-STATUS")
    status_path = HERMES / "outputs" / "decision_memory" / "decision_memory_status.json"
    if status_path.exists():
        try:
            status = json.loads(status_path.read_text(encoding="utf-8"))
        except Exception:
            status = build_decision_memory_summary()
    else:
        status = build_decision_memory_summary()
    state_counts = status.get("state_counts", {}) or {}
    print(f"  total_records           : {status.get('total_records', 0)}")
    for state in ("DRAFT", "PROPOSED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "INVALIDATED", "ARCHIVED"):
        print(f"  {state.lower():<22} : {state_counts.get(state, 0)}")
    print(f"  needs_operator_attention: {status.get('records_needing_operator_attention', 0)}")
    print(f"  next_operator_action    : {status.get('next_operator_action', 'No records require attention.')}")
    print("  runtime_modified        : No")
    print("  trading_modified        : No")
    print("  replay_modified         : No")
    return status


def cmd_decision_capture_proposal(title: str, reason: str, source_links: list) -> dict:
    """Capture a new DRAFT decision proposal. Operator must advance state manually."""
    _section("DECISION-CAPTURE-PROPOSAL")
    rec = build_decision_record(
        title=title,
        source_links=source_links,
        reason=reason,
        phase="58B",
        author="hermes_worker_cli",
    )
    result = write_decision_proposal(rec)
    print(f"  decision_id     : {result['decision_id']}")
    print(f"  state           : {result['state']}")
    print(f"  note_path       : {result['note_path']}")
    print(f"  capture_map     : updated")
    print("  runtime_modified: No")
    print("  trading_modified: No")
    print("  replay_modified : No")
    return result


def cmd_decision_move(
    decision_id: str,
    new_state: str,
    reason: str,
    invalidation_reason: str = "",
) -> dict:
    """Move a decision record to a new lifecycle state (validates transition matrix)."""
    _section("DECISION-MOVE")
    rec = load_decision_record_from_map(decision_id)
    if rec is None:
        capture_map_path = HERMES / "outputs" / "decision_memory" / "decision_capture_map.json"
        if capture_map_path.exists():
            known = list(json.loads(capture_map_path.read_text(encoding="utf-8")).keys())
            print(f"  ERROR: decision_id {decision_id!r} not found.")
            print(f"  Known IDs (first 10): {', '.join(sorted(known)[:10]) or 'none'}")
        else:
            print(f"  ERROR: No capture map found. Run --decision-capture-proposal first.")
        return {"error": "decision_id_not_found", "decision_id": decision_id}
    try:
        updated, move_result = move_decision_state(
            rec,
            new_state,
            operator_notes=reason,
            invalidation_reason=invalidation_reason,
        )
    except ValueError as exc:
        print(f"  ERROR: {exc}")
        return {"error": str(exc), "decision_id": decision_id}
    print(f"  decision_id     : {move_result['decision_id']}")
    print(f"  previous_state  : {move_result['previous_state']}")
    print(f"  new_state       : {move_result['new_state']}")
    print(f"  note_path       : {move_result['note_path']}")
    print("  runtime_modified: No")
    print("  trading_modified: No")
    print("  replay_modified : No")
    return move_result


def cmd_decision_operator_summary(notify_telegram: bool = False) -> dict:
    """Build fresh operator summary across all decision records."""
    _section("DECISION-OPERATOR-SUMMARY")
    status = build_decision_memory_summary()
    state_counts = status.get("state_counts", {}) or {}
    print(f"  total_records           : {status.get('total_records', 0)}")
    for state in ("DRAFT", "PROPOSED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "INVALIDATED", "ARCHIVED"):
        print(f"  {state.lower():<22} : {state_counts.get(state, 0)}")
    print(f"  needs_operator_attention: {status.get('records_needing_operator_attention', 0)}")
    print(f"  next_operator_action    : {status.get('next_operator_action', '')}")
    print("  runtime_modified        : No")
    print("  trading_modified        : No")
    print("  replay_modified         : No")
    notification = None
    if notify_telegram:
        message = format_decision_memory_card(status)
        anti_spam = anti_spam_decision("decision-memory", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "status": anti_spam["status"], "notification_sent": False}
        status["telegram_notification"] = notification
        print(f"  notify_telegram         : Yes")
        print(f"  notification_status     : {notification['status']}")
        print(f"  notification_sent       : {'Yes' if notification.get('notification_sent') else 'No'}")
    else:
        print("  notify_telegram         : No")
    return status


# ---------------------------------------------------------------------------
# Phase 58C — Decision Memory Graph CLI commands
# ---------------------------------------------------------------------------

def cmd_decision_graph_status() -> dict:
    """Check decision memory graph output status. Read-only, no build."""
    _section("DECISION-GRAPH-STATUS")
    status = decision_graph_status()
    print(f"  status              : {status['status']}")
    print(f"  capture_map_records : {status['capture_map_records']}")
    state_counts = status.get("state_counts", {}) or {}
    if state_counts:
        for state, count in sorted(state_counts.items()):
            print(f"  {state.lower():<22}: {count}")
    for name, info in status.get("outputs", {}).items():
        flag = "OK" if info["exists"] else "MISSING"
        print(f"  {name:<30}: {flag}")
    print("  runtime_modified    : No")
    print("  trading_modified    : No")
    print("  replay_modified     : No")
    return status


def cmd_decision_graph(notify_telegram: bool = False) -> dict:
    """Build decision memory graph from capture map. Writes 5 JSON + Obsidian index."""
    _section("DECISION-GRAPH")
    result = build_decision_graph()
    state_counts = result.get("state_counts", {}) or {}
    print(f"  total_records           : {result['total_records']}")
    print(f"  linked_records          : {result['linked_records']}")
    print(f"  orphan_records          : {result['orphan_records']}")
    print(f"  linked_frontier_count   : {result['linked_frontier_count']}")
    print(f"  linked_reasoning_count  : {result['linked_reasoning_count']}")
    print(f"  linked_synthesis_count  : {result['linked_synthesis_count']}")
    print(f"  top_linked_frontier     : {result['top_linked_frontier'] or 'None'}")
    print(f"  accepted_count          : {result['accepted_count']}")
    print(f"  rejected_count          : {result['rejected_count']}")
    print(f"  invalidated_count       : {result['invalidated_count']}")
    print(f"  needs_operator_attention: {result['needs_operator_attention']}")
    print(f"  obsidian_index          : {result.get('obsidian_index', 'not written')}")
    print("  runtime_modified        : No")
    print("  trading_modified        : No")
    print("  replay_modified         : No")
    notification = None
    if notify_telegram:
        message = format_decision_graph_card(result)
        anti_spam = anti_spam_decision("decision-graph", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "status": anti_spam["status"], "notification_sent": False}
        result["telegram_notification"] = notification
        print(f"  notify_telegram         : Yes")
        print(f"  notification_status     : {notification['status']}")
        print(f"  notification_sent       : {'Yes' if notification.get('notification_sent') else 'No'}")
    else:
        print("  notify_telegram         : No")
    return result


# ---------------------------------------------------------------------------
# Phase 58D — Decision Link Enrichment
# ---------------------------------------------------------------------------

def cmd_decision_link_enrich_status() -> dict:
    """Read-only status of decision link enrichment outputs. No build."""
    _section("DECISION-LINK-ENRICH-STATUS")
    status = link_enrichment_status()
    print(f"  status                   : {status['status']}")
    print(f"  capture_map_records      : {status['capture_map_records']}")
    enrichment_flag = "OK" if status.get("enrichment_report_exists") else "NOT_RUN"
    orphan_flag = "OK" if status.get("orphan_report_exists") else "NOT_RUN"
    print(f"  enrichment_report        : {enrichment_flag}")
    print(f"  orphan_report            : {orphan_flag}")
    print("  runtime_modified         : No")
    print("  trading_modified         : No")
    print("  replay_modified          : No")
    return status


# ---------------------------------------------------------------------------
# Phase 59A — Research Attention Engine
# ---------------------------------------------------------------------------

def cmd_attention_status() -> dict:
    """Read-only status of last saved attention outputs. No vault scan."""
    _section("ATTENTION-STATUS")
    status = attention_status_check()
    print(f"  status                   : {status['status']}")
    print(f"  overall_health           : {status.get('overall_health', 'UNKNOWN')}")
    print(f"  generated_at             : {status.get('generated_at', 'N/A')}")
    print(f"  memory_pressure          : {status.get('memory_pressure_label', 'N/A')}")
    print(f"  frontier_pressure        : {status.get('frontier_pressure_label', 'N/A')}")
    print(f"  stale_memory             : {status.get('stale_memory_label', 'N/A')}")
    print(f"  operator_load            : {status.get('operator_load_label', 'N/A')}")
    print(f"  budget                   : {status.get('budget_label', 'N/A')}")
    tier_counts = status.get("tier_folder_counts", {})
    if tier_counts:
        print(f"  tiers                    : ACTIVE={tier_counts.get('ACTIVE',0)} "
              f"HOT={tier_counts.get('HOT',0)} WARM={tier_counts.get('WARM',0)} "
              f"COLD={tier_counts.get('COLD',0)} ARCHIVED={tier_counts.get('ARCHIVED',0)}")
    print("  runtime_modified         : No")
    print("  trading_modified         : No")
    print("  replay_modified          : No")
    return status


def cmd_attention_summary(notify_telegram: bool = False) -> dict:
    """Scan vault and build full attention status. Writes governance outputs."""
    _section("ATTENTION-SUMMARY")
    result = build_attention_status()
    pressure = result.get("pressure", {})
    operator = result.get("operator", {})
    budget = result.get("budget", {})
    tier_counts = budget.get("tier_folder_counts", {})
    print(f"  overall_health           : {result.get('overall_health', 'UNKNOWN')}")
    print(f"  total_notes              : {pressure.get('total_notes', 0)}")
    print(f"  memory_pressure          : {pressure.get('memory_pressure_label', 'N/A')}")
    print(f"  frontier_count           : {pressure.get('frontier_count', 0)}")
    print(f"  frontier_pressure        : {pressure.get('frontier_pressure_label', 'N/A')}")
    print(f"  contradiction_count      : {pressure.get('contradiction_count', 0)}")
    print(f"  stale_memory_pct         : {pressure.get('stale_memory_pct', 0)}%")
    print(f"  stale_memory             : {pressure.get('stale_memory_label', 'N/A')}")
    print(f"  operator_load            : {operator.get('operator_load', 0)}")
    print(f"  operator_load_label      : {operator.get('operator_load_label', 'N/A')}")
    print(f"  active_folders           : {budget.get('active_folders', 0)}")
    print(f"  budget_remaining         : {budget.get('active_budget_remaining', 0)}")
    print(f"  budget_label             : {budget.get('budget_label', 'N/A')}")
    print(f"  ACTIVE={tier_counts.get('ACTIVE',0)} HOT={tier_counts.get('HOT',0)} "
          f"WARM={tier_counts.get('WARM',0)} COLD={tier_counts.get('COLD',0)} "
          f"ARCHIVED={tier_counts.get('ARCHIVED',0)}")
    print("  runtime_modified         : No")
    print("  trading_modified         : No")
    print("  replay_modified          : No")
    notification = None
    if notify_telegram:
        message = format_attention_status_card(result)
        anti_spam = anti_spam_decision("attention-summary", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "status": anti_spam["status"], "notification_sent": False}
        result["telegram_notification"] = notification
        print(f"  notify_telegram          : Yes")
        print(f"  notification_status      : {notification['status']}")
        print(f"  notification_sent        : {'Yes' if notification.get('notification_sent') else 'No'}")
    else:
        print("  notify_telegram          : No")
    return result


# ---------------------------------------------------------------------------
# Phase 59C — Memory Decay commands
# ---------------------------------------------------------------------------

def cmd_memory_decay_status(notify_telegram: bool = False) -> dict:
    """Read-only status of last saved memory decay outputs. No vault scan."""
    _section("MEMORY-DECAY-STATUS")
    status = memory_decay_status_check()
    print(f"  status                   : {status.get('status', 'UNKNOWN')}")
    print(f"  overall_health           : {status.get('overall_health', 'UNKNOWN')}")
    print(f"  generated_at             : {status.get('generated_at', 'N/A')}")
    print(f"  total_scored_notes       : {status.get('total_scored_notes', 'N/A')}")
    print(f"  avg_decay_score          : {status.get('avg_decay_score', 'N/A')}")
    print(f"  stale_pct                : {status.get('stale_pct', 'N/A')}")
    print(f"  archive_candidate_count  : {status.get('archive_candidate_count', 'N/A')}")
    if notify_telegram:
        message = format_memory_decay_card(status)
        anti_spam = anti_spam_decision("memory-decay-status", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "status": anti_spam["status"], "notification_sent": False}
        status["telegram_notification"] = notification
        print(f"  notify_telegram          : Yes")
        print(f"  notification_status      : {notification['status']}")
    else:
        print("  notify_telegram          : No")
    print("  runtime_modified         : No")
    print("  vault_modified           : No")
    return status


def cmd_memory_stale_report() -> dict:
    """Read-only stale memory report from last saved outputs."""
    _section("MEMORY-STALE-REPORT")
    result = stale_report_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  stale_count              : {result.get('stale_count', 'N/A')}")
    print(f"  stale_pct                : {result.get('stale_pct', 'N/A')}")
    stale_notes = result.get("stale_notes", [])
    if stale_notes:
        print(f"  top stale notes:")
        for n in stale_notes[:5]:
            print(f"    [{n.get('decay_state','?')}] {n.get('note_name','?')} score={n.get('decay_score','?')}")
    print("  vault_modified           : No")
    print("  runtime_modified         : No")
    return result


def cmd_memory_archive_candidates() -> dict:
    """Read-only archive candidates list from last saved outputs."""
    _section("MEMORY-ARCHIVE-CANDIDATES")
    result = archive_candidates_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  archive_candidate_count  : {result.get('archive_candidate_count', 'N/A')}")
    candidates = result.get("candidates", [])
    if candidates:
        print(f"  candidates (top 10):")
        for c in candidates[:10]:
            print(f"    [{c.get('decay_state','?')}] {c.get('note_name','?')} score={c.get('decay_score','?')}")
    print("  advisory_only            : True")
    print("  vault_modified           : No")
    print("  runtime_modified         : No")
    return result


def cmd_memory_pressure() -> dict:
    """Read-only memory pressure check from last saved outputs."""
    _section("MEMORY-PRESSURE")
    result = memory_pressure_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  overall_health           : {result.get('overall_health', 'N/A')}")
    print(f"  stale_pct                : {result.get('stale_pct', 'N/A')}")
    print(f"  stale_count              : {result.get('stale_count', 'N/A')}")
    print(f"  archived_count           : {result.get('archived_count', 'N/A')}")
    print(f"  avg_decay_score          : {result.get('avg_decay_score', 'N/A')}")
    print("  vault_modified           : No")
    print("  runtime_modified         : No")
    return result


# ---------------------------------------------------------------------------
# Phase 59D — Ontology Pressure commands
# ---------------------------------------------------------------------------

def cmd_ontology_pressure(notify_telegram: bool = False) -> dict:
    """Scan vault and build full ontology pressure status. Writes 5 JSON outputs."""
    _section("ONTOLOGY-PRESSURE")
    result = build_ontology_pressure_status()
    states = result.get("pressure_states", {})
    metrics = result.get("tracked_metrics", {})
    print(f"  overall_health           : {result.get('overall_health', 'UNKNOWN')}")
    print(f"  note_count               : {metrics.get('note_count', 0)}")
    print(f"  entity_count             : {metrics.get('entity_count', 0)}")
    print(f"  frontier_count           : {metrics.get('frontier_count', 0)}")
    print(f"  external_queue_size      : {metrics.get('external_queue_size', 0)}")
    print(f"  decision_volume          : {metrics.get('decision_volume', 0)}")
    print(f"  contradiction_volume     : {metrics.get('contradiction_volume', 0)}")
    print(f"  ENTITY_CAPACITY          : {states.get('ENTITY_CAPACITY', '?')}")
    print(f"  ENTITY_MEMORY_DEBT       : {states.get('ENTITY_MEMORY_DEBT', '?')}")
    print(f"  ENTITY_PRESSURE          : {states.get('ENTITY_PRESSURE', '?')}")
    print(f"  FRONTIER_PRESSURE        : {states.get('FRONTIER_PRESSURE', '?')}")
    print(f"  QUEUE_PRESSURE           : {states.get('QUEUE_PRESSURE', '?')}")
    print(f"  GRAPH_PRESSURE           : {states.get('GRAPH_PRESSURE', '?')}")
    print(f"  EXTERNAL_RESEARCH        : {states.get('EXTERNAL_RESEARCH_PRESSURE', '?')}")
    print("  runtime_modified         : No")
    print("  entity_created           : No")
    print("  ontology_expanded        : No")
    print("  vault_modified           : No")
    if notify_telegram:
        status_for_card = ontology_pressure_check()
        message = format_ontology_pressure_card(status_for_card)
        anti_spam = anti_spam_decision("ontology-pressure", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "status": anti_spam["status"], "notification_sent": False}
        result["telegram_notification"] = notification
        print(f"  notify_telegram          : Yes")
        print(f"  notification_status      : {notification['status']}")
    else:
        print("  notify_telegram          : No")
    return result


def cmd_entity_capacity() -> dict:
    """Read-only entity capacity check from last saved outputs."""
    _section("ENTITY-CAPACITY")
    result = entity_capacity_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  pressure_state           : {result.get('pressure_state', 'N/A')}")
    print(f"  entity_count             : {result.get('entity_count', 'N/A')}")
    print(f"  capacity_pct             : {result.get('capacity_pct', 'N/A')}%")
    names = result.get("entity_names", [])
    if names:
        print(f"  entities: {', '.join(names)}")
    print("  entity_created           : No")
    print("  vault_modified           : No")
    return result


def cmd_memory_debt() -> dict:
    """Read-only memory debt check from last saved outputs."""
    _section("MEMORY-DEBT")
    result = memory_debt_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  pressure_state           : {result.get('pressure_state', 'N/A')}")
    print(f"  note_count               : {result.get('note_count', 'N/A')}")
    print(f"  external_queue_size      : {result.get('external_queue_size', 'N/A')}")
    print(f"  external_queue_share_pct : {result.get('external_queue_share_pct', 'N/A')}%")
    print(f"  decision_volume          : {result.get('decision_volume', 'N/A')}")
    print("  vault_modified           : No")
    print("  runtime_modified         : No")
    return result


def cmd_growth_pressure() -> dict:
    """Read-only growth pressure check from last saved outputs."""
    _section("GROWTH-PRESSURE")
    result = growth_pressure_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  growth_pressure_label    : {result.get('growth_pressure_label', 'N/A')}")
    print(f"  note_count               : {result.get('note_count', 'N/A')}")
    print(f"  external_queue_size      : {result.get('external_queue_size', 'N/A')}")
    print(f"  external_queue_pct       : {result.get('external_queue_pct', 'N/A')}%")
    print(f"  decision_volume          : {result.get('decision_volume', 'N/A')}")
    print(f"  frontier_count           : {result.get('frontier_count', 'N/A')}")
    print(f"  active_folder_count      : {result.get('active_folder_count', 'N/A')}")
    print("  vault_modified           : No")
    print("  runtime_modified         : No")
    return result


def cmd_compression_status(notify_telegram: bool = False) -> dict:
    """Build compression status and write 4 JSON outputs. Advisory only."""
    _section("COMPRESSION-STATUS")
    result = build_compression_status()
    print(f"  compression_state        : {result.get('compression_state', 'UNKNOWN')}")
    print(f"  total_notes_scanned      : {result.get('total_notes_scanned', 0)}")
    print(f"  duplicate_pair_count     : {result.get('duplicate_pair_count', 0)}")
    print(f"  compression_candidate_count: {result.get('compression_candidate_count', 0)}")
    print(f"  external_repeat_count    : {result.get('external_repeat_count', 0)}")
    print(f"  cluster_density_avg      : {result.get('cluster_density_avg', 0.0):.4f}")
    print("  vault_mutated            : No")
    print("  runtime_modified         : No")
    if notify_telegram:
        message = format_cognition_compression_card(result)
        anti_spam = anti_spam_decision("compression-status", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "status": anti_spam["status"], "notification_sent": False}
        result["telegram_notification"] = notification
        print(f"  notify_telegram          : Yes")
        print(f"  notification_status      : {notification['status']}")
    else:
        print("  notify_telegram          : No")
    return result


def cmd_duplicate_report() -> dict:
    """Read-only duplicate report check from last saved outputs."""
    _section("DUPLICATE-REPORT")
    result = duplicate_report_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  pair_count               : {result.get('pair_count', 0)}")
    pairs = result.get("pairs", [])
    if pairs:
        print(f"  top_pair                 : {pairs[0].get('note_a', '')} ~ {pairs[0].get('note_b', '')} ({pairs[0].get('similarity', 0.0):.3f})")
    print("  vault_mutated            : No")
    print("  runtime_modified         : No")
    return result


def cmd_graph_repair_status(notify_telegram: bool = False) -> dict:
    """Build graph repair status and write 4 JSON outputs. Advisory only."""
    _section("GRAPH-REPAIR-STATUS")
    result = build_graph_repair_status()
    print(f"  graph_health             : {result.get('graph_health', 'UNKNOWN')}")
    print(f"  total_notes_scanned      : {result.get('total_notes_scanned', 0)}")
    print(f"  raw_orphan_count         : {result.get('raw_orphan_count', result.get('orphan_count', 0))}")
    print(f"  isolated_orphan_count    : {result.get('isolated_orphan_count', 0)}")
    print(f"  active_orphan_count      : {result.get('active_orphan_count', result.get('orphan_count', 0))}")
    print(f"  active_orphan_ratio      : {result.get('active_orphan_ratio', result.get('orphan_ratio', 0.0)):.3f}")
    print(f"  orphan_cluster_count     : {result.get('orphan_cluster_count', 0)}")
    print(f"  broken_entity_chains     : {result.get('broken_entity_chains', 0)}")
    print(f"  isolated_frontiers       : {result.get('isolated_frontiers', 0)}")
    print(f"  governance_gaps          : {result.get('governance_gaps', 0)}")
    print(f"  bidirectional_density    : {result.get('bidirectional_density', 0.0):.4f}")
    print("  vault_mutated            : No")
    print("  runtime_modified         : No")
    if notify_telegram:
        message = format_cognition_compression_card(result)
        anti_spam = anti_spam_decision("graph-repair-status", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "status": anti_spam["status"], "notification_sent": False}
        result["telegram_notification"] = notification
        print(f"  notify_telegram          : Yes")
        print(f"  notification_status      : {notification['status']}")
    else:
        print("  notify_telegram          : No")
    return result


def cmd_orphan_clusters() -> dict:
    """Read-only orphan cluster check from last saved outputs."""
    _section("ORPHAN-CLUSTERS")
    result = orphan_clusters_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  cluster_count            : {result.get('cluster_count', 0)}")
    clusters = result.get("clusters", [])
    for c in clusters[:5]:
        print(f"  cluster                  : {c.get('folder', '?')} ({c.get('size', 0)} orphans)")
    print("  vault_mutated            : No")
    print("  runtime_modified         : No")
    return result


def cmd_external_dedup_status(notify_telegram: bool = False) -> dict:
    """Build external research dedup status and write 4 JSON outputs. Advisory only."""
    _section("EXTERNAL-DEDUP-STATUS")
    result = build_external_dedup_status()
    print(f"  risk_state               : {result.get('risk_state', 'UNKNOWN')}")
    print(f"  total_notes_scanned      : {result.get('total_notes_scanned', 0)}")
    print(f"  cluster_count            : {result.get('cluster_count', 0)}")
    print(f"  dup_note_count           : {result.get('dup_note_count', 0)}")
    print(f"  dup_note_ratio           : {result.get('dup_note_ratio', 0.0):.3f}")
    print(f"  max_cluster_size         : {result.get('max_cluster_size', 0)}")
    print(f"  repeated_ingestion_batches: {result.get('repeated_ingestion_batch_count', 0)}")
    print(f"  url_duplicate_count      : {result.get('url_duplicate_count', 0)}")
    print(f"  near_duplicate_pairs     : {result.get('near_duplicate_pair_count', 0)}")
    print("  vault_mutated            : No")
    print("  runtime_modified         : No")
    if notify_telegram:
        message = format_external_dedup_card(result)
        anti_spam = anti_spam_decision("external-dedup-status", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "status": anti_spam["status"], "notification_sent": False}
        result["telegram_notification"] = notification
        print(f"  notify_telegram          : Yes")
        print(f"  notification_status      : {notification['status']}")
    else:
        print("  notify_telegram          : No")
    return result


def cmd_external_duplicate_report() -> dict:
    """Read-only duplicate cluster report from last saved outputs."""
    _section("EXTERNAL-DUPLICATE-REPORT")
    result = external_duplicate_report_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  cluster_count            : {result.get('cluster_count', 0)}")
    clusters = result.get("clusters", [])
    for c in clusters[:5]:
        print(f"  cluster                  : {c.get('cluster_key', '?')!r:.60} x {c.get('size', 0)}")
    print("  vault_mutated            : No")
    print("  runtime_modified         : No")
    return result


def cmd_external_compression_review() -> dict:
    """Read-only compression review queue check from last saved outputs."""
    _section("EXTERNAL-COMPRESSION-REVIEW")
    result = external_compression_review_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  review_count             : {result.get('review_count', 0)}")
    queue = result.get("queue", [])
    for item in queue[:5]:
        print(f"  [{item.get('priority','?'):6}] {item.get('cluster_key', '?')!r:.55} x {item.get('size', 0)}")
    print("  vault_mutated            : No")
    print("  runtime_modified         : No")
    return result


def cmd_external_ingestion_repeat_report() -> dict:
    """Read-only repeated ingestion report from last saved outputs."""
    _section("EXTERNAL-INGESTION-REPEAT-REPORT")
    result = external_ingestion_repeat_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  repeated_batch_count     : {result.get('repeated_batch_count', 0)}")
    for b in result.get("batches", [])[:5]:
        print(f"  batch                    : {b.get('cluster_key', '?')!r:.55} x {b.get('size', 0)} [{b.get('ingestion_repeat_signal', '?')}]")
    print("  vault_mutated            : No")
    print("  runtime_modified         : No")
    return result


def cmd_compression_executor_plan() -> dict:
    _section("COMPRESSION-EXECUTOR-PLAN")
    result = build_executor_compression_plan()
    print(f"  cluster_count            : {result.get('cluster_count', 0)}")
    print(f"  move_candidate_count     : {result.get('move_candidate_count', 0)}")
    print("  vault_mutated            : No")
    print("  files_deleted            : No")
    return result


def cmd_compression_executor_dry_run() -> dict:
    _section("COMPRESSION-EXECUTOR-DRY-RUN")
    result = dry_run_compression()
    print(f"  cluster_count            : {result.get('cluster_count', 0)}")
    print(f"  would_move_count         : {result.get('would_move_count', 0)}")
    print(f"  moved_count              : {result.get('moved_count', 0)}")
    print("  vault_mutated            : No")
    print("  files_deleted            : No")
    return result


def cmd_compression_executor_apply(operator_approved: bool = False) -> dict:
    _section("COMPRESSION-EXECUTOR-APPLY")
    result = apply_compression(operator_approved=operator_approved)
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  cluster_count            : {result.get('cluster_count', 0)}")
    print(f"  moved_count              : {result.get('moved_count', 0)}")
    print(f"  operator_approved        : {'Yes' if operator_approved else 'No'}")
    print("  files_deleted            : No")
    return result


def cmd_governance_notify() -> dict:
    """Run governance check across all channels. Send priority notifications only."""
    _section("GOVERNANCE-NOTIFY")
    ensure_utf8_stdout()
    result = run_governance_check()
    reality = result.get("executable_reality", {})
    print(f"  executable_reality       : {reality.get('overall_state', 'UNKNOWN')}")
    print(f"  channels_checked         : {len(result.get('channel_results', []))}")
    print(f"  notifications_to_send    : {result.get('notifications_to_send', 0)}")
    print(f"  action_required          : {'Yes' if reality.get('action_required') else 'No'}")
    print(f"  critical_channels        : {', '.join(reality.get('critical_channels', [])) or 'None'}")
    print(f"  high_channels            : {', '.join(reality.get('high_channels', [])) or 'None'}")
    print(f"  suppressed_kinds         : {len(SUPPRESSED_KINDS)}")
    sent_count = 0
    for ch in result.get("channel_results", []):
        state = ch.get("current_state", "?")
        reason = ch.get("reason", "?")
        cid = ch.get("channel_id", "?")
        should_send = ch.get("should_send", False)
        print(f"  [{cid:20}] {state:8} {reason:35} send={'YES' if should_send else 'no'}")
        if should_send and ch.get("message"):
            message = ch["message"]
            anti_spam = anti_spam_decision(f"governance-{cid}", message)
            if anti_spam["should_send"]:
                notification = send_telegram_notification(message)
                sent_count += 1
                print(f"  -> sent: {notification.get('status', '?')}")
            else:
                print(f"  -> anti-spam: {anti_spam['status']}")
    print(f"  notifications_sent       : {sent_count}")
    print("  runtime_modified         : No")
    print("  trading_modified         : No")
    return result


def cmd_governance_status() -> dict:
    """Read-only governance status across all channels. No notifications sent."""
    _section("GOVERNANCE-STATUS")
    ensure_utf8_stdout()
    result = governance_status_check()
    print(f"  executable_reality       : {result.get('executable_reality_state', 'UNKNOWN')}")
    print(f"  action_required          : {'Yes' if result.get('action_required') else 'No'}")
    print(f"  critical_channels        : {', '.join(result.get('critical_channels', [])) or 'None'}")
    print(f"  high_channels            : {', '.join(result.get('high_channels', [])) or 'None'}")
    print("")
    for cid, state in result.get("channel_states", {}).items():
        print(f"  {cid:30} {state}")
    print(f"  suppressed_kinds         : {len(result.get('suppressed_kinds', []))}")
    print("  notification_sent        : No")
    print("  runtime_modified         : No")
    return result


def cmd_operator_actions() -> dict:
    """Compute operator actions from governance state. Send prioritized Telegram card."""
    _section("OPERATOR-ACTIONS")
    ensure_utf8_stdout()
    result = run_operator_action_center()
    print(f"  overall_state            : {result.get('overall_state', 'UNKNOWN')}")
    print(f"  total_actions            : {result.get('total_actions', 0)}")
    print(f"  critical_actions         : {result.get('critical_actions', 0)}")
    print(f"  high_actions             : {result.get('high_actions', 0)}")
    print(f"  warning_actions          : {result.get('warning_actions', 0)}")
    print("")
    for item in result.get("action_queue", []):
        prio = item.get("priority", "INFO")
        cname = item.get("channel_name", item.get("channel_id", ""))
        action = item.get("action", "")
        eta = item.get("eta", "")
        print(f"  [{prio:8}] {cname:25} {action[:50]}")
        print(f"             ETA: {eta}")
    print("")
    msg = format_operator_action_card(result)
    decision = anti_spam_decision("operator-action-center", msg)
    sent = "SENT" if decision.get("should_send") else "suppressed"
    if decision.get("should_send"):
        send_telegram_notification(msg)
    print(f"  telegram                 : {sent}")
    print("  runtime_modified         : No")
    print("  trading_modified         : No")
    return result


def cmd_operator_action_status() -> dict:
    """Read-only operator action status from persisted outputs."""
    _section("OPERATOR-ACTION-STATUS")
    ensure_utf8_stdout()
    result = operator_action_status_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --operator-actions to generate.")
        return result
    print(f"  generated_at             : {result.get('generated_at', '')[:19]}")
    print(f"  total_actions            : {result.get('total_actions', 0)}")
    print(f"  critical_actions         : {result.get('critical_actions', 0)}")
    print(f"  high_actions             : {result.get('high_actions', 0)}")
    print(f"  warning_actions          : {result.get('warning_actions', 0)}")
    print(f"  escalation_required      : {'Yes' if result.get('escalation_required') else 'No'}")
    print("  runtime_modified         : No")
    return result


def cmd_ingestion_gate_status() -> dict:
    """Scan vault and build ingestion gate status. Writes 4 gate output files."""
    _section("INGESTION-GATE-STATUS")
    ensure_utf8_stdout()
    result = build_gate_status()
    print(f"  gate_health              : {result.get('gate_health', 'UNKNOWN')}")
    print(f"  total_cluster_keys       : {result.get('total_cluster_keys', 0)}")
    print(f"  blocked_cluster_count    : {result.get('blocked_cluster_count', 0)}")
    print(f"  warning_cluster_count    : {result.get('warning_cluster_count', 0)}")
    print(f"  active_cooldown_count    : {result.get('active_cooldown_count', 0)}")
    top = result.get("top_repeated_clusters", [])[:5]
    if top:
        print("")
        print("  Top repeated clusters:")
        for k, count in top:
            print(f"    [{count:3d}] {k[:60]}")
    print("")
    msg = format_ingestion_gate_card(result)
    decision = anti_spam_decision("ingestion-gate", msg)
    sent = "SENT" if decision.get("should_send") else "suppressed"
    if decision.get("should_send"):
        send_telegram_notification(msg)
    print(f"  telegram                 : {sent}")
    print("  vault_mutated            : No")
    return result


def cmd_blocked_ingestions() -> dict:
    """Show blocked ingestion log (read-only)."""
    _section("BLOCKED-INGESTIONS")
    ensure_utf8_stdout()
    result = blocked_ingestions_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --ingestion-gate-status first.")
        return result
    print(f"  total_entries            : {result.get('total_entries', 0)}")
    for entry in result.get("blocked", [])[-10:]:
        ts = entry.get("timestamp", "")[:19]
        cid = entry.get("cluster_key", "")[:40]
        dec = entry.get("decision", "")
        print(f"  [{ts}] {dec:8} {cid}")
    print("  vault_mutated            : No")
    return result


def cmd_cooldown_status() -> dict:
    """Show active and expired cooldowns (read-only)."""
    _section("COOLDOWN-STATUS")
    ensure_utf8_stdout()
    result = cooldown_status_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --ingestion-gate-status first.")
        return result
    print(f"  active_cooldowns         : {result.get('active_cooldown_count', 0)}")
    print(f"  expired_cooldowns        : {result.get('expired_cooldown_count', 0)}")
    for entry in result.get("active_cooldowns", []):
        cid = entry.get("cluster_key", "")[:40]
        hrs = entry.get("hours_remaining", 0)
        until = entry.get("until_iso", "")[:19]
        print(f"  ACTIVE  {cid:40} {hrs:.1f}h remaining (until {until})")
    print("  vault_mutated            : No")
    return result


def cmd_cooldown_frontiers() -> dict:
    """Scan vault + gate data and build discovery cooldown status. Writes 4 cooldown output files."""
    _section("COOLDOWN-FRONTIERS")
    ensure_utf8_stdout()
    result = build_discovery_cooldown_status()
    print(f"  gate_health              : {result.get('gate_health', 'UNKNOWN')}")
    print(f"  total_frontiers          : {result.get('total_frontiers', 0)}")
    print(f"  blocked_count            : {result.get('blocked_count', 0)}")
    print(f"  cooldown_count           : {result.get('cooldown_count', 0)}")
    print(f"  warning_count            : {result.get('warning_count', 0)}")
    telegram_result = send_telegram_notification(
        format_discovery_cooldown_card(result)
    )
    print(f"  telegram                 : {telegram_result.get('status', 'NOT_SENT')}")
    print("  vault_mutated            : No")
    return result


def cmd_frontier_saturation() -> dict:
    """Read-only: show frontier saturation summary."""
    _section("FRONTIER-SATURATION")
    ensure_utf8_stdout()
    result = frontier_saturation_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --cooldown-frontiers first.")
        return result
    print(f"  total_frontiers          : {result.get('total_frontiers', 0)}")
    print(f"  saturated_count          : {result.get('saturated_count', 0)}")
    print(f"  cooldown_count           : {result.get('cooldown_count', 0)}")
    print(f"  warning_count            : {result.get('warning_count', 0)}")
    print(f"  open_count               : {result.get('open_count', 0)}")
    for entry in result.get("top_saturated", [])[:5]:
        key = entry.get("key", "")[:40]
        count = entry.get("total_submissions", 0)
        print(f"  SATURATED {key:40} submissions={count}")
    print("  vault_mutated            : No")
    return result


def cmd_blocked_frontiers() -> dict:
    """Read-only: show blocked and cooldown frontiers."""
    _section("BLOCKED-FRONTIERS")
    ensure_utf8_stdout()
    result = blocked_frontiers_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --cooldown-frontiers first.")
        return result
    print(f"  total_blocked            : {result.get('total_blocked', 0)}")
    print(f"  total_cooldown           : {result.get('total_cooldown', 0)}")
    for entry in result.get("blocked", [])[:10]:
        key = (entry.get("key") or "")[:40]
        reason = (entry.get("reason") or "")[:50]
        print(f"  BLOCKED  {key:40} {reason}")
    for entry in result.get("cooldown", [])[:5]:
        key = (entry.get("key") or "")[:40]
        until = (entry.get("cooldown_until_iso") or "")[:19]
        print(f"  COOLDOWN {key:40} until={until}")
    print("  vault_mutated            : No")
    return result


def cmd_cooldown_actions() -> dict:
    """Read-only: show recommended cooldown actions."""
    _section("COOLDOWN-ACTIONS")
    ensure_utf8_stdout()
    result = cooldown_actions_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --cooldown-frontiers first.")
        return result
    print(f"  total_actions            : {result.get('total_actions', 0)}")
    print(f"  critical_count           : {result.get('critical_count', 0)}")
    print(f"  high_count               : {result.get('high_count', 0)}")
    print(f"  warning_count            : {result.get('warning_count', 0)}")
    for action in result.get("actions", [])[:10]:
        prio = action.get("priority", "?")
        key = (action.get("frontier_key") or "")[:36]
        act = (action.get("action") or "")[:50]
        print(f"  [{prio:8}] {key:36} {act}")
    print("  vault_mutated            : No")
    return result


def cmd_post_compression_graph_status() -> dict:
    """Scan decision-memory graph for orphans after external compression. Advisory only."""
    _section("POST-COMPRESSION-GRAPH-STATUS")
    ensure_utf8_stdout()
    result = build_post_compression_status()
    print(f"  repair_health            : {result.get('repair_health', 'UNKNOWN')}")
    print(f"  total_decision_notes     : {result.get('total_decision_notes', 0)}")
    print(f"  orphan_count             : {result.get('orphan_count', 0)}")
    print(f"  orphan_ratio             : {result.get('orphan_ratio', 0.0):.1%}")
    print(f"  high_priority_repairs    : {result.get('high_priority_repairs', 0)}")
    print(f"  medium_priority_repairs  : {result.get('medium_priority_repairs', 0)}")
    print(f"  low_priority_repairs     : {result.get('low_priority_repairs', 0)}")
    counts = result.get("classification_counts", {})
    for cls, cnt in counts.items():
        print(f"  {cls:24}: {cnt}")
    card = format_post_compression_graph_card(result)
    write_telegram_preview("post_compression_graph", card)
    print("  vault_mutated            : No")
    return result


def cmd_decision_orphan_report() -> dict:
    """Read-only: classified orphan list from last post-compression scan."""
    _section("DECISION-ORPHAN-REPORT")
    ensure_utf8_stdout()
    result = decision_orphan_report_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --post-compression-graph-status first.")
        return result
    print(f"  orphan_count             : {result.get('orphan_count', 0)}")
    counts = result.get("classification_counts", {})
    for cls, cnt in counts.items():
        print(f"  {cls:24}: {cnt}")
    for orphan in result.get("top_orphans", [])[:5]:
        stem = (orphan.get("note_stem") or "")[:40]
        cls = orphan.get("classification", "?")
        proposed = len(orphan.get("proposed_links", []))
        print(f"  [{cls:16}] {stem:40} proposals={proposed}")
    print("  vault_mutated            : No")
    return result


def cmd_graph_repair_plan() -> dict:
    """Read-only: advisory repair plan from last post-compression scan."""
    _section("GRAPH-REPAIR-PLAN")
    ensure_utf8_stdout()
    result = graph_repair_plan_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --post-compression-graph-status first.")
        return result
    print(f"  total_actions            : {result.get('total_actions', 0)}")
    print(f"  high_priority            : {result.get('high_priority', 0)}")
    print(f"  medium_priority          : {result.get('medium_priority', 0)}")
    print(f"  low_priority             : {result.get('low_priority', 0)}")
    for action in result.get("top_actions", [])[:10]:
        prio = action.get("priority", "?")
        stem = (action.get("note_stem") or "")[:36]
        act = (action.get("action") or "")[:40]
        print(f"  [{prio:6}] {stem:36} {act}")
    print("  vault_mutated            : No")
    return result


def cmd_decision_orphan_isolation_plan() -> dict:
    """Build isolation plan from Phase 60I orphan report. Dry-run — no registry changes."""
    _section("DECISION-ORPHAN-ISOLATION-PLAN")
    ensure_utf8_stdout()
    result = build_isolation_dry_run()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  total_orphans            : {result.get('total_orphans', 0)}")
    print(f"  eligible_count           : {result.get('eligible_count', 0)}")
    print(f"  protected_count          : {result.get('protected_count', 0)}")
    for reason, cnt in result.get("reason_counts", {}).items():
        print(f"  {reason:24}: {cnt}")
    plan_path = result.get("plan_path", "")
    if plan_path:
        print(f"  plan_path                : {plan_path}")
    print("  vault_mutated            : No")
    return result


def cmd_decision_orphan_isolation_dry_run() -> dict:
    """Read-only: show isolation plan summary from last dry-run."""
    _section("DECISION-ORPHAN-ISOLATION-DRY-RUN")
    ensure_utf8_stdout()
    result = isolation_plan_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --decision-orphan-isolation-plan first.")
        return result
    print(f"  eligible_count           : {result.get('eligible_count', 0)}")
    print(f"  protected_count          : {result.get('protected_count', 0)}")
    for reason, cnt in result.get("reason_counts", {}).items():
        print(f"  {reason:24}: {cnt}")
    for entry in result.get("top_eligible", [])[:5]:
        stem = (entry.get("note_stem") or "")[:40]
        reason = entry.get("isolation_reason", "?")
        print(f"  [ISOLATE] {stem:40} {reason}")
    for entry in result.get("top_protected", [])[:3]:
        stem = (entry.get("note_stem") or "")[:40]
        print(f"  [PROTECT] {stem:40}")
    print("  vault_mutated            : No")
    return result


def cmd_decision_orphan_isolation_apply(operator_approved: bool = False) -> dict:
    """Apply orphan isolation. Writes isolation registry. Requires --operator-approved."""
    _section("DECISION-ORPHAN-ISOLATION-APPLY")
    ensure_utf8_stdout()
    if not operator_approved:
        print("  status                   : DRY_RUN")
        print("  message                  : Pass --operator-approved to apply isolation.")
        print("  vault_mutated            : No")
        return {"status": "DRY_RUN", "vault_mutated": False}
    result = build_isolation_apply(operator_approved=True)
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  total_isolated_ever      : {result.get('total_isolated_ever', 0)}")
    print(f"  newly_isolated           : {result.get('newly_isolated', 0)}")
    print(f"  protected_count          : {result.get('protected_count', 0)}")
    print("  vault_mutated            : No")
    return result


def cmd_memory_debt_status() -> dict:
    """Scan vault folders, classify debt tiers, write 3 advisory JSON outputs."""
    _section("MEMORY-DEBT-STATUS")
    ensure_utf8_stdout()
    result = build_memory_debt_observatory_status()
    print(f"  debt_health              : {result.get('debt_health', 'UNKNOWN')}")
    print(f"  total_notes              : {result.get('total_notes', 0)}")
    print(f"  total_folders            : {result.get('total_folders', 0)}")
    print(f"  hot_folder_count         : {result.get('hot_folder_count', 0)}")
    print(f"  warm_folder_count        : {result.get('warm_folder_count', 0)}")
    print(f"  cold_folder_count        : {result.get('cold_folder_count', 0)}")
    print(f"  top_5_share_pct          : {result.get('top_5_share_pct', 0.0):.1f}%")
    print(f"  archive_candidate_count  : {result.get('archive_candidate_count', 0)}")
    print("  vault_mutated            : No")
    return result


def cmd_memory_hotspots() -> dict:
    """Read-only: show top folders by note count from last debt scan."""
    _section("MEMORY-HOTSPOTS")
    ensure_utf8_stdout()
    result = memory_hotspots_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --memory-debt-status first.")
        return result
    print(f"  total_notes              : {result.get('total_notes', 0)}")
    print(f"  total_folders            : {result.get('total_folders', 0)}")
    conc = result.get("concentration", {})
    print(f"  top_5_share_pct          : {conc.get('top_5_share_pct', 0.0):.1f}%")
    for entry in result.get("top_folders", []):
        tier   = entry.get("tier", "?")
        folder = (entry.get("folder") or "")[:40]
        count  = entry.get("note_count", 0)
        pct    = entry.get("debt_share_pct", 0.0)
        print(f"  [{tier:6}] {folder:40} {count:4} notes  {pct:.1f}%")
    print("  vault_mutated            : No")
    return result


def cmd_memory_archive_plan() -> dict:
    """Read-only: advisory archive candidates from last debt scan."""
    _section("MEMORY-ARCHIVE-PLAN")
    ensure_utf8_stdout()
    result = memory_archive_plan_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --memory-debt-status first.")
        return result
    print(f"  total_candidates         : {result.get('total_candidates', 0)}")
    for cand in result.get("top_candidates", []):
        tier   = cand.get("tier", "?")
        folder = (cand.get("folder") or "")[:38]
        count  = cand.get("note_count", 0)
        action = (cand.get("recommended_action") or "")[:28]
        print(f"  [{tier:4}] {folder:38} {count:4} notes  {action}")
    print("  vault_mutated            : No")
    return result


def cmd_compression_archive_status() -> dict:
    """Scan ARCHIVED_DUPLICATES, build plan + status. Dry-run by default."""
    _section("COMPRESSION-ARCHIVE-STATUS")
    ensure_utf8_stdout()
    result = build_compression_archive_status()
    print(f"  total_vault_notes        : {result.get('total_vault_notes', 0)}")
    print(f"  total_archived           : {result.get('total_archived', 0)}")
    print(f"  total_registered         : {result.get('total_registered', 0)}")
    print(f"  pending_count            : {result.get('pending_count', 0)}")
    print(f"  active_note_count        : {result.get('active_note_count', 0)}")
    print(f"  health_before            : {result.get('health_before_registration', 'UNKNOWN')}")
    print(f"  health_after             : {result.get('health_after_registration', 'UNKNOWN')}")
    type_counts = result.get("archive_type_counts", {})
    for atype, cnt in sorted(type_counts.items()):
        print(f"  [{atype:20}]       : {cnt}")
    print("  vault_mutated            : No")
    return result


def cmd_compression_archive_plan() -> dict:
    """Read-only: show last saved archive plan."""
    _section("COMPRESSION-ARCHIVE-PLAN")
    ensure_utf8_stdout()
    result = compression_archive_plan_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --compression-archive-status first.")
        return result
    print(f"  total_candidates         : {result.get('total_candidates', 0)}")
    print(f"  already_registered       : {result.get('already_registered', 0)}")
    print(f"  pending_count            : {result.get('pending_count', 0)}")
    for entry in result.get("top_pending", []):
        stem = (entry.get("stem") or "")[:50]
        atype = (entry.get("archive_type") or "")[:22]
        print(f"  [{atype:22}] {stem}")
    print("  vault_mutated            : No")
    return result


def cmd_compression_archive_apply(operator_approved: bool = False) -> dict:
    """Apply archive registration (append-only). Requires --operator-approved."""
    _section("COMPRESSION-ARCHIVE-APPLY")
    ensure_utf8_stdout()
    result = build_compression_archive_status(operator_approved=operator_approved)
    print(f"  operator_approved        : {operator_approved}")
    print(f"  total_vault_notes        : {result.get('total_vault_notes', 0)}")
    print(f"  total_archived           : {result.get('total_archived', 0)}")
    print(f"  total_registered         : {result.get('total_registered', 0)}")
    print(f"  pending_count            : {result.get('pending_count', 0)}")
    print(f"  active_note_count        : {result.get('active_note_count', 0)}")
    print(f"  health_before            : {result.get('health_before_registration', 'UNKNOWN')}")
    print(f"  health_after             : {result.get('health_after_registration', 'UNKNOWN')}")
    print("  vault_mutated            : No")
    if not operator_approved:
        print("  [DRY_RUN] Pass --operator-approved to register.")
    return result


def cmd_secondary_memory_status() -> dict:
    """Scan INGESTION_QUEUE artifacts, build plan + status. Dry-run by default."""
    _section("SECONDARY-MEMORY-STATUS")
    ensure_utf8_stdout()
    result = build_secondary_memory_status()
    print(f"  total_vault_notes        : {result.get('total_vault_notes', 0)}")
    print(f"  total_61b_registered     : {result.get('total_61b_registered', 0)}")
    print(f"  total_candidates         : {result.get('total_candidates', 0)}")
    print(f"  total_registered         : {result.get('total_registered', 0)}")
    print(f"  pending_count            : {result.get('pending_count', 0)}")
    print(f"  active_before_reduction  : {result.get('active_before_reduction', 0)}")
    print(f"  active_after_reduction   : {result.get('active_after_reduction', 0)}")
    print(f"  health_before            : {result.get('health_before', 'UNKNOWN')}")
    print(f"  health_projected         : {result.get('health_projected', 'UNKNOWN')}")
    type_counts = result.get("reduction_type_counts", {})
    for rtype, cnt in sorted(type_counts.items()):
        print(f"  [{rtype:24}]     : {cnt}")
    print("  vault_mutated            : No")
    return result


def cmd_secondary_memory_plan() -> dict:
    """Read-only: show last saved secondary reduction plan."""
    _section("SECONDARY-MEMORY-PLAN")
    ensure_utf8_stdout()
    result = secondary_memory_plan_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --secondary-memory-status first.")
        return result
    print(f"  total_candidates         : {result.get('total_candidates', 0)}")
    print(f"  already_registered       : {result.get('already_registered', 0)}")
    print(f"  pending_count            : {result.get('pending_count', 0)}")
    for entry in result.get("top_pending", []):
        stem  = (entry.get("stem") or "")[:50]
        rtype = (entry.get("reduction_type") or "")[:24]
        print(f"  [{rtype:24}] {stem}")
    print("  vault_mutated            : No")
    return result


def cmd_secondary_memory_apply(operator_approved: bool = False) -> dict:
    """Apply secondary reduction registration. Requires --operator-approved."""
    _section("SECONDARY-MEMORY-APPLY")
    ensure_utf8_stdout()
    result = build_secondary_memory_status(operator_approved=operator_approved)
    print(f"  operator_approved        : {operator_approved}")
    print(f"  total_vault_notes        : {result.get('total_vault_notes', 0)}")
    print(f"  total_candidates         : {result.get('total_candidates', 0)}")
    print(f"  total_registered         : {result.get('total_registered', 0)}")
    print(f"  pending_count            : {result.get('pending_count', 0)}")
    print(f"  active_before_reduction  : {result.get('active_before_reduction', 0)}")
    print(f"  active_after_reduction   : {result.get('active_after_reduction', 0)}")
    print(f"  health_before            : {result.get('health_before', 'UNKNOWN')}")
    print(f"  health_projected         : {result.get('health_projected', 'UNKNOWN')}")
    print("  vault_mutated            : No")
    if not operator_approved:
        print("  [DRY_RUN] Pass --operator-approved to register.")
    return result


def cmd_manual_memory_review_status() -> dict:
    """Scan 04_REPLAY, 10_REPORTS, 20_SESSION_INTELLIGENCE and classify notes. Advisory only."""
    _section("MANUAL-MEMORY-REVIEW-STATUS")
    ensure_utf8_stdout()
    result = build_manual_memory_review_status()
    print(f"  total_vault_notes        : {result.get('total_vault_notes', 0)}")
    print(f"  total_isolated           : {result.get('total_isolated', 0)}")
    print(f"  active_now               : {result.get('active_now', 0)}")
    print(f"  gap_to_600               : {result.get('gap_to_600', 0)}")
    print(f"  total_candidates         : {result.get('total_candidates', 0)}")
    print(f"  safe_review_count        : {result.get('safe_review_count', 0)}")
    print(f"  needs_operator_count     : {result.get('needs_operator_count', 0)}")
    print(f"  protected_count          : {result.get('protected_count', 0)}")
    print(f"  projected_safe_only      : {result.get('projected_if_safe_only', 0)}")
    print(f"  projected_safe_plus_op   : {result.get('projected_if_safe_plus_needs', 0)}")
    print(f"  projected_all_candidates : {result.get('projected_if_all_candidates', 0)}")
    print("  vault_mutated            : No")
    print("  [ADVISORY] Review-only. No notes isolated or moved.")
    return result


def cmd_manual_memory_review_plan() -> dict:
    """Read-only: show last saved manual memory review plan."""
    _section("MANUAL-MEMORY-REVIEW-PLAN")
    ensure_utf8_stdout()
    result = manual_review_plan_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --manual-memory-review-status first.")
        return result
    print(f"  total_candidates         : {result.get('total_candidates', 0)}")
    print(f"  safe_review_count        : {result.get('safe_review_count', 0)}")
    print(f"  needs_operator_count     : {result.get('needs_operator_count', 0)}")
    print(f"  protected_count          : {result.get('protected_count', 0)}")
    proj = result.get("projections", {})
    print(f"  proj_safe_only           : {proj.get('safe_only', 'N/A')}")
    print(f"  proj_safe_plus_op        : {proj.get('safe_plus_needs_operator', 'N/A')}")
    print(f"  proj_all_candidates      : {proj.get('all_candidates', 'N/A')}")
    safe_notes = result.get("safe_review_notes", [])
    print(f"  --- SAFE_REVIEW notes ({len(safe_notes)}) ---")
    for n in safe_notes:
        print(f"    {n['stem']} [{n['folder']}]")
    op_notes = result.get("needs_operator_notes", [])
    print(f"  --- NEEDS_OPERATOR notes ({len(op_notes)}) ---")
    for n in op_notes:
        print(f"    {n['stem']} [{n['folder']}] — {n['reason']}")
    print("  vault_mutated            : No")
    return result


def cmd_contradiction_status() -> dict:
    """Scan contradiction memory and write advisory status outputs."""
    _section("CONTRADICTION-STATUS")
    ensure_utf8_stdout()
    result = build_contradiction_status()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  total_contradictions     : {result.get('total_contradictions', 0)}")
    print(f"  open_count               : {result.get('open_count', 0)}")
    print(f"  operator_review_required : {result.get('operator_review_required_count', 0)}")
    print("  truth_promoted           : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")
    print("  auto_resolved            : No")
    return result


def cmd_contradiction_create(
    claim_a: str,
    claim_b: str,
    source_a: str,
    source_b: str,
    conflict_type: str,
    severity: str,
) -> dict:
    """Create an OPEN contradiction note. Advisory only; no resolution."""
    _section("CONTRADICTION-CREATE")
    ensure_utf8_stdout()
    result = create_contradiction(claim_a, claim_b, source_a, source_b, conflict_type, severity)
    print(f"  contradiction_id         : {result.get('contradiction_id', '')}")
    print(f"  state                    : {result.get('state', 'UNKNOWN')}")
    print(f"  severity                 : {result.get('severity', 'UNKNOWN')}")
    print(f"  note_path                : {result.get('note_path', '')}")
    print("  operator_review_required : Yes")
    print("  truth_promoted           : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")
    print("  auto_resolved            : No")
    return result


def cmd_contradiction_summary() -> dict:
    """Read-only summary from last saved contradiction outputs."""
    _section("CONTRADICTION-SUMMARY")
    ensure_utf8_stdout()
    result = contradiction_summary_check()
    status = result.get("status", "UNKNOWN")
    print(f"  status                   : {status}")
    if status == "NOT_RUN":
        print("  Run --contradiction-status first.")
        return result
    print(f"  total_contradictions     : {result.get('total_contradictions', 0)}")
    print(f"  open_count               : {result.get('open_count', 0)}")
    for state, count in sorted(result.get("state_counts", {}).items()):
        print(f"  [{state:11}]             : {count}")
    print("  vault_mutated            : No")
    return result


def cmd_contradiction_graph_status() -> dict:
    """Build contradiction graph status outputs. Advisory only."""
    _section("CONTRADICTION-GRAPH-STATUS")
    ensure_utf8_stdout()
    result = build_contradiction_graph()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  contradiction_count      : {result.get('contradiction_count', 0)}")
    print(f"  open_count               : {result.get('open_count', 0)}")
    print(f"  total_link_count         : {result.get('total_link_count', 0)}")
    print(f"  orphan_count             : {result.get('orphan_count', 0)}")
    print(f"  decision_links           : {result.get('decision_link_count', 0)}")
    print(f"  frontier_links           : {result.get('frontier_link_count', 0)}")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")
    return result


def cmd_contradiction_links() -> dict:
    """Read-only contradiction graph link summary."""
    _section("CONTRADICTION-LINKS")
    ensure_utf8_stdout()
    result = contradiction_links_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --contradiction-graph-status first.")
        return result
    print(f"  total_links              : {result.get('total_links', 0)}")
    print(f"  decision_links           : {result.get('decision_link_count', 0)}")
    print(f"  frontier_links           : {result.get('frontier_link_count', 0)}")
    print(f"  quant_reasoning_links    : {result.get('quant_reasoning_link_count', 0)}")
    print(f"  novel_synthesis_links    : {result.get('novel_synthesis_link_count', 0)}")
    print(f"  evidence_doc_links       : {result.get('evidence_doc_link_count', 0)}")
    print(f"  orphans                  : {len(result.get('orphans', []))}")
    print("  vault_mutated            : No")
    return result


def cmd_contradiction_summary_graph() -> dict:
    """Read-only contradiction graph summary."""
    _section("CONTRADICTION-SUMMARY-GRAPH")
    ensure_utf8_stdout()
    result = contradiction_summary_graph_check()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --contradiction-graph-status first.")
        return result
    print(f"  contradiction_count      : {result.get('contradiction_count', 0)}")
    print(f"  open_count               : {result.get('open_count', 0)}")
    print(f"  total_link_count         : {result.get('total_link_count', 0)}")
    print(f"  orphan_count             : {result.get('orphan_count', 0)}")
    print(f"  decision_links           : {result.get('decision_link_count', 0)}")
    print(f"  frontier_links           : {result.get('frontier_link_count', 0)}")
    print("  advisory_only            : Yes")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")
    return result


def cmd_contradiction_review_queue() -> dict:
    """Build OPEN contradiction operator review queue."""
    _section("CONTRADICTION-REVIEW-QUEUE")
    ensure_utf8_stdout()
    result = build_contradiction_review_queue()
    top = result.get("top_priority_contradiction", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  queue_count              : {result.get('queue_count', 0)}")
    print(f"  top_contradiction        : {top.get('contradiction_id', 'NONE')}")
    print(f"  top_priority_score       : {top.get('priority_score', 0)}")
    print(f"  priority_reasons         : {', '.join(top.get('priority_reasons', []))}")
    print("  advisory_only            : Yes")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")
    return result


def cmd_contradiction_review_status() -> dict:
    """Read-only contradiction review queue status."""
    _section("CONTRADICTION-REVIEW-STATUS")
    ensure_utf8_stdout()
    result = contradiction_review_status_check()
    top = result.get("top_priority_contradiction", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --contradiction-review-queue first.")
        return result
    print(f"  queue_count              : {result.get('queue_count', 0)}")
    print(f"  top_contradiction        : {top.get('contradiction_id', 'NONE')}")
    print(f"  priority_reasons         : {', '.join(top.get('priority_reasons', []))}")
    print("  vault_mutated            : No")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    return result


def cmd_contradiction_review_alert(notify_telegram: bool = False) -> dict:
    """Build concise operator alert for top-priority OPEN contradiction."""
    _section("CONTRADICTION-REVIEW-ALERT")
    ensure_utf8_stdout()
    result = build_contradiction_review_queue()
    message = format_contradiction_review_card(result)
    result["alert_message"] = message
    top = result.get("top_priority_contradiction", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  queue_count              : {result.get('queue_count', 0)}")
    print(f"  top_contradiction        : {top.get('contradiction_id', 'NONE')}")
    print(f"  severity                 : {top.get('severity', 'UNKNOWN')}")
    print(f"  conflict_type            : {top.get('conflict_type', 'UNKNOWN')}")
    print(f"  linked_evidence_count    : {top.get('graph_link_count', 0)}")
    print(f"  evidence_doc_count       : {top.get('evidence_doc_count', 0)}")
    print(f"  priority_reasons         : {', '.join(top.get('priority_reasons', []))}")
    print(f"  operator_action          : {top.get('operator_action', 'Review evidence manually.')}")
    print("  advisory_only            : Yes")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")

    notification = None
    if notify_telegram:
        anti_spam = anti_spam_decision("contradiction-review-alert", message)
        if anti_spam.get("should_send"):
            notification = send_telegram_notification(message)
        else:
            notification = {
                "ok": True,
                "notification_sent": False,
                "status": anti_spam.get("status", "SUPPRESSED"),
            }
        result["anti_spam"] = anti_spam
        print("  notify_telegram          : Yes")
        print(f"  telegram_status          : {notification.get('status', 'UNKNOWN')}")
    else:
        print("  notify_telegram          : No")
    result["notification"] = notification
    return result


def cmd_contradiction_transition(contradiction_id: str, new_state: str, reason: str = "") -> dict:
    """Apply operator-reviewed contradiction state transition."""
    _section(f"CONTRADICTION-MARK-{new_state}")
    ensure_utf8_stdout()
    result = transition_contradiction_state(
        contradiction_id=contradiction_id,
        new_state=new_state,
        reason=reason or "",
    )
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  contradiction_id         : {result.get('contradiction_id', '')}")
    print(f"  previous_state           : {result.get('previous_state', '')}")
    print(f"  new_state                : {result.get('new_state', '')}")
    if reason:
        print(f"  reason                   : {reason}")
    queue = result.get("review_queue_status", {}) or {}
    print(f"  review_queue_count       : {queue.get('queue_count', 0)}")
    resolution_note = result.get("resolution_note") or {}
    if resolution_note:
        print("  resolution_note_created  : Yes")
        print(f"  resolution_note_path     : {resolution_note.get('note_path', '')}")
    print("  audit_trail_updated      : Yes")
    print("  advisory_only            : Yes")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")
    return result


def cmd_contradiction_resolution_status() -> dict:
    """Build governed contradiction resolution status outputs."""
    _section("CONTRADICTION-RESOLUTION-STATUS")
    result = build_contradiction_resolution_status()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  resolution_note_count    : {result.get('resolution_note_count', 0)}")
    print(f"  lineage_link_count       : {result.get('lineage_link_count', 0)}")
    print(f"  linked_decision_count    : {result.get('linked_decision_count', 0)}")
    print(f"  linked_evidence_count    : {result.get('linked_evidence_count', 0)}")
    print(f"  linked_frontier_count    : {result.get('linked_frontier_count', 0)}")
    print("  operator_only            : Yes")
    print("  advisory_only            : Yes")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")
    return result


def cmd_contradiction_resolution_summary() -> dict:
    """Read last saved contradiction resolution summary."""
    _section("CONTRADICTION-RESOLUTION-SUMMARY")
    result = contradiction_resolution_summary_check()
    if result.get("status") == "NOT_RUN":
        print("  status                   : NOT_RUN")
        print("  Run --contradiction-resolution-status first.")
        return result
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  resolution_note_count    : {result.get('resolution_note_count', 0)}")
    print(f"  lineage_link_count       : {result.get('lineage_link_count', 0)}")
    print(f"  linked_decision_count    : {result.get('linked_decision_count', 0)}")
    print(f"  linked_evidence_count    : {result.get('linked_evidence_count', 0)}")
    print(f"  linked_frontier_count    : {result.get('linked_frontier_count', 0)}")
    print("  vault_mutated            : No")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    return result


def cmd_contradiction_dashboard(notify_telegram: bool = False) -> dict:
    """Build compact contradiction dashboard and optionally notify Telegram."""
    _section("CONTRADICTION-DASHBOARD")
    ensure_utf8_stdout()
    result = build_contradiction_dashboard()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  total_contradictions     : {result.get('total_contradictions', 0)}")
    print(f"  open                     : {result.get('open', 0)}")
    print(f"  reviewing                : {result.get('reviewing', 0)}")
    print(f"  resolved                 : {result.get('resolved', 0)}")
    print(f"  invalidated              : {result.get('invalidated', 0)}")
    print(f"  archived                 : {result.get('archived', 0)}")
    print(f"  queue_count              : {result.get('queue_count', 0)}")
    top = result.get("top_priority_open_contradiction", {}) or {}
    print(f"  top_priority             : {top.get('contradiction_id', 'NONE')}")
    print(f"  resolution_note_count    : {result.get('resolution_note_count', 0)}")
    print(f"  frontier_links           : {result.get('frontier_links', 0)}")
    print(f"  decision_links           : {result.get('decision_links', 0)}")
    print(f"  evidence_links           : {result.get('evidence_links', 0)}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    message = format_contradiction_dashboard_card(result)
    result["dashboard_message"] = message
    notification = None
    if notify_telegram:
        anti_spam = anti_spam_decision("contradiction-dashboard", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "notification_sent": False, "status": anti_spam.get("status", "SUPPRESSED")}
        result["anti_spam"] = anti_spam
        print("  notify_telegram          : Yes")
        print(f"  telegram_status          : {notification.get('status', 'UNKNOWN')}")
    else:
        print("  notify_telegram          : No")
    result["notification"] = notification
    print("  advisory_only            : Yes")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")
    return result


def cmd_contradiction_governance_status() -> dict:
    """Build contradiction-informed governance routing status."""
    _section("CONTRADICTION-GOVERNANCE-STATUS")
    result = build_contradiction_governance_status()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  governance_pressure      : {result.get('governance_pressure', 'UNKNOWN')}")
    print(f"  pressure_delta           : {result.get('pressure_delta', 0)}")
    print(f"  unresolved_count         : {result.get('unresolved_count', 0)}")
    print(f"  open_high_count          : {result.get('open_high_count', 0)}")
    print(f"  open_critical_count      : {result.get('open_critical_count', 0)}")
    print(f"  resolved_count           : {result.get('resolved_count', 0)}")
    print(f"  runtime_promotion_block  : {'Yes' if result.get('runtime_promotion_blocked') else 'No'}")
    print(f"  truth_promotion_block    : {'Yes' if result.get('truth_promotion_blocked') else 'No'}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  advisory_only            : Yes")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")
    return result


def cmd_contradiction_governance_routing() -> dict:
    """Read last saved contradiction governance routing output."""
    _section("CONTRADICTION-GOVERNANCE-ROUTING")
    result = contradiction_governance_routing_check()
    if result.get("status") == "NOT_RUN":
        print("  status                   : NOT_RUN")
        print("  Run --contradiction-governance-status first.")
        return result
    blocks = result.get("promotion_blocks", {})
    runtime_block = blocks.get("runtime_promotion", {}) if isinstance(blocks, dict) else {}
    truth_block = blocks.get("truth_promotion", {}) if isinstance(blocks, dict) else {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  governance_pressure      : {result.get('governance_pressure', 'UNKNOWN')}")
    print(f"  pressure_delta           : {result.get('pressure_delta', 0)}")
    print(f"  runtime_promotion_block  : {'Yes' if runtime_block.get('blocked') else 'No'}")
    print(f"  truth_promotion_block    : {'Yes' if truth_block.get('blocked') else 'No'}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  vault_mutated            : No")
    print("  advisory_only            : Yes")
    print("  auto_resolved            : No")
    return result


def cmd_contradiction_governance_alert(notify_telegram: bool = False) -> dict:
    """Show read-only contradiction governance alert card."""
    _section("CONTRADICTION-GOVERNANCE-ALERT")
    ensure_utf8_stdout()
    result = contradiction_governance_status_check()
    if result.get("status") == "NOT_RUN":
        print("  status                   : NOT_RUN")
        print("  Run --contradiction-governance-status first.")
        return result
    message = format_contradiction_governance_card(result)
    result["alert_message"] = message
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  governance_pressure      : {result.get('governance_pressure', 'UNKNOWN')}")
    print(f"  unresolved_count         : {result.get('unresolved_count', 0)}")
    print(f"  resolved_count           : {result.get('resolved_count', 0)}")
    print(f"  runtime_promotion_block  : {'Yes' if result.get('runtime_promotion_blocked') else 'No'}")
    print(f"  truth_promotion_block    : {'Yes' if result.get('truth_promotion_blocked') else 'No'}")
    blockers = result.get("truth_promotion_blockers") or result.get("runtime_promotion_blockers") or []
    print(f"  blocker                  : {blockers[0] if blockers else 'NONE'}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    notification = None
    if notify_telegram:
        anti_spam = anti_spam_decision("contradiction-governance-alert", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "notification_sent": False, "status": anti_spam.get("status", "SUPPRESSED")}
        result["anti_spam"] = anti_spam
        print("  notify_telegram          : Yes")
        print(f"  telegram_status          : {notification.get('status', 'UNKNOWN')}")
    else:
        print("  notify_telegram          : No")
    result["notification"] = notification
    print("  advisory_only            : Yes")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    print("  runtime_modified         : No")
    print("  replay_modified          : No")
    print("  trading_modified         : No")
    return result


def cmd_session_edge_review_plan() -> dict:
    """Build SESSION_EDGE evidence review plan without resolving contradiction."""
    _section("SESSION-EDGE-REVIEW-PLAN")
    result = build_session_edge_review_plan()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  contradiction_id         : {result.get('contradiction_id', '')}")
    print(f"  contradiction_state      : {result.get('contradiction_state', '')}")
    print(f"  evidence_requirements    : {len(result.get('evidence_requirements', []))}")
    print(f"  recommended_next_action  : {result.get('recommended_next_action', '')}")
    print("  resolution_allowed       : No")
    print("  review_plan_only         : Yes")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  trading_modified         : No")
    return result


def cmd_session_edge_review_status() -> dict:
    """Read last saved SESSION_EDGE review status."""
    _section("SESSION-EDGE-REVIEW-STATUS")
    result = session_edge_review_status_check()
    if result.get("status") == "NOT_RUN":
        print("  status                   : NOT_RUN")
        print("  Run --session-edge-review-plan first.")
        return result
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  contradiction_id         : {result.get('contradiction_id', '')}")
    print(f"  contradiction_state      : {result.get('contradiction_state', '')}")
    print(f"  evidence_requirements    : {result.get('evidence_requirement_count', 0)}")
    print(f"  recommended_next_action  : {result.get('recommended_next_action', '')}")
    print("  vault_mutated            : No")
    print("  resolution_allowed       : No")
    print("  truth_promoted           : No")
    print("  replay_executed          : No")
    return result


def cmd_session_edge_collector_plan() -> dict:
    """Build SESSION_EDGE evidence collector plan without executing replay."""
    _section("SESSION-EDGE-COLLECTOR-PLAN")
    result = build_session_edge_collector_plan()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  contradiction_id         : {result.get('contradiction_id', '')}")
    print(f"  collection_mode          : {result.get('collection_mode', '')}")
    print(f"  metric_count             : {result.get('metric_count', 0)}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  replay_executed          : No")
    print("  runtime_repo_mutated     : No")
    print("  trading_modified         : No")
    print("  contradiction_resolved   : No")
    print("  truth_promoted           : No")
    return result


def cmd_session_edge_collector_status() -> dict:
    """Read last saved SESSION_EDGE collector status."""
    _section("SESSION-EDGE-COLLECTOR-STATUS")
    result = session_edge_collector_status_check()
    if result.get("status") == "NOT_RUN":
        print("  status                   : NOT_RUN")
        print("  Run --session-edge-collector-plan first.")
        return result
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  contradiction_id         : {result.get('contradiction_id', '')}")
    print(f"  collection_mode          : {result.get('collection_mode', '')}")
    print(f"  metric_count             : {result.get('metric_count', 0)}")
    print("  vault_mutated            : No")
    print("  replay_executed          : No")
    print("  runtime_repo_mutated     : No")
    print("  truth_promoted           : No")
    return result


def cmd_session_edge_intake_schema() -> dict:
    """Build SESSION_EDGE evidence intake schema without ingesting evidence."""
    _section("SESSION-EDGE-INTAKE-SCHEMA")
    result = build_session_edge_intake_schema()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  contradiction_id         : {result.get('contradiction_id', '')}")
    print(f"  schema_mode              : {result.get('schema_mode', '')}")
    print(f"  field_count              : {result.get('field_count', 0)}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  replay_executed          : No")
    print("  runtime_read             : No")
    print("  runtime_repo_mutated     : No")
    print("  contradiction_resolved   : No")
    print("  truth_promoted           : No")
    return result


def cmd_session_edge_intake_status() -> dict:
    """Read last saved SESSION_EDGE intake schema status."""
    _section("SESSION-EDGE-INTAKE-STATUS")
    result = session_edge_intake_status_check()
    if result.get("status") == "NOT_RUN":
        print("  status                   : NOT_RUN")
        print("  Run --session-edge-intake-schema first.")
        return result
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  contradiction_id         : {result.get('contradiction_id', '')}")
    print(f"  schema_mode              : {result.get('schema_mode', '')}")
    print(f"  field_count              : {result.get('field_count', 0)}")
    print("  vault_mutated            : No")
    print("  replay_executed          : No")
    print("  runtime_read             : No")
    print("  truth_promoted           : No")
    return result


def cmd_session_edge_dashboard(notify_telegram: bool = False) -> dict:
    """Build SESSION_EDGE unified review dashboard."""
    _section("SESSION-EDGE-DASHBOARD")
    result = build_session_edge_dashboard()
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  contradiction_id         : {result.get('contradiction_id', '')}")
    print(f"  contradiction_state      : {result.get('contradiction_state', '')}")
    print(f"  evidence_requirements    : {result.get('evidence_requirement_count', 0)}")
    print(f"  collector_metrics        : {result.get('collector_metric_count', 0)}")
    print(f"  intake_fields            : {result.get('intake_field_count', 0)}")
    print(f"  resolution_allowed       : {'Yes' if result.get('resolution_allowed') else 'No'}")
    print(f"  governance_pressure      : {result.get('governance_pressure', '')}")
    print(f"  review_status            : {result.get('review_status', '')}")
    print(f"  recommended_next_action  : {result.get('recommended_next_action', '')}")
    message = format_session_edge_dashboard_card(result)
    result["dashboard_message"] = message
    notification = None
    if notify_telegram:
        anti_spam = anti_spam_decision("session-edge-dashboard", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "notification_sent": False, "status": anti_spam.get("status", "SUPPRESSED")}
        result["anti_spam"] = anti_spam
        print("  notify_telegram          : Yes")
        print(f"  telegram_status          : {notification.get('status', 'UNKNOWN')}")
    else:
        print("  notify_telegram          : No")
    result["notification"] = notification
    print("  dashboard_only           : Yes")
    print("  runtime_read             : No")
    print("  replay_executed          : No")
    print("  contradiction_resolved   : No")
    print("  truth_promoted           : No")
    return result


def cmd_executable_review_queue() -> dict:
    """Build executable cognition operator review queue."""
    _section("EXECUTABLE-REVIEW-QUEUE")
    ensure_utf8_stdout()
    result = build_executable_review_queue()
    top = result.get("top_priority", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  queue_count              : {result.get('queue_count', 0)}")
    print(f"  top_priority             : {top.get('item_id', 'NONE')}")
    print(f"  priority_reason          : {result.get('priority_reason', '')}")
    print(f"  blocked_count            : {result.get('blocked_count', 0)}")
    print(f"  unlock_count             : {result.get('unlock_count', 0)}")
    print(f"  frontier_count           : {result.get('frontier_count', 0)}")
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  truth_promoted           : No")
    print("  executable_approved      : No")
    print("  operator_required        : Yes")
    return result


def cmd_executable_review_status() -> dict:
    """Read-only executable cognition review queue status."""
    _section("EXECUTABLE-REVIEW-STATUS")
    ensure_utf8_stdout()
    result = executable_review_status_check()
    top = result.get("top_priority", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --executable-review-queue first.")
        return result
    print(f"  queue_count              : {result.get('queue_count', 0)}")
    print(f"  top_priority             : {top.get('item_id', 'NONE')}")
    print(f"  priority_reason          : {result.get('priority_reason', '')}")
    print(f"  blocked_count            : {result.get('blocked_count', 0)}")
    print(f"  unlock_count             : {result.get('unlock_count', 0)}")
    print(f"  frontier_count           : {result.get('frontier_count', 0)}")
    print("  vault_mutated            : No")
    print("  truth_promoted           : No")
    print("  executable_approved      : No")
    return result


def cmd_executable_approval_gate() -> dict:
    """Build executable cognition approval gate."""
    _section("EXECUTABLE-APPROVAL-GATE")
    ensure_utf8_stdout()
    result = build_executable_approval_gate()
    top = result.get("top_blocker", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  gate_status              : {result.get('gate_status', 'UNKNOWN')}")
    print(f"  blocked_items            : {len(result.get('blocked_items', []))}")
    print(f"  needs_evidence_items     : {len(result.get('needs_evidence_items', []))}")
    print(f"  approved_for_review_items: {len(result.get('approved_for_review_items', []))}")
    print(f"  top_blocker              : {top.get('item_id', 'NONE')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    print("  auto_resolved            : No")
    return result


def cmd_executable_approval_status() -> dict:
    """Read-only executable cognition approval gate status."""
    _section("EXECUTABLE-APPROVAL-STATUS")
    ensure_utf8_stdout()
    result = executable_approval_status_check()
    top = result.get("top_blocker", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --executable-approval-gate first.")
        return result
    print(f"  gate_status              : {result.get('gate_status', 'UNKNOWN')}")
    print(f"  blocked_items            : {result.get('blocked_count', 0)}")
    print(f"  needs_evidence_items     : {result.get('needs_evidence_count', 0)}")
    print(f"  approved_for_review_items: {result.get('approved_for_review_count', 0)}")
    print(f"  top_blocker              : {top.get('item_id', 'NONE')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  vault_mutated            : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    return result


def cmd_executable_blocker_registry() -> dict:
    """Build executable truth blocker registry."""
    _section("EXECUTABLE-BLOCKER-REGISTRY")
    ensure_utf8_stdout()
    result = build_executable_blocker_registry()
    top = result.get("top_blocker", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  blocker_count            : {result.get('blocker_count', 0)}")
    print(f"  active_count             : {result.get('active_count', 0)}")
    print(f"  watching_count           : {result.get('watching_count', 0)}")
    print(f"  resolved_count           : {result.get('resolved_count', 0)}")
    print(f"  top_blocker              : {top.get('blocker_id', 'NONE')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    print("  auto_unblocked           : No")
    print("  operator_required        : Yes")
    return result


def cmd_executable_blocker_status() -> dict:
    """Read-only executable truth blocker registry status."""
    _section("EXECUTABLE-BLOCKER-STATUS")
    ensure_utf8_stdout()
    result = executable_blocker_status_check()
    top = result.get("top_blocker", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --executable-blocker-registry first.")
        return result
    print(f"  blocker_count            : {result.get('blocker_count', 0)}")
    print(f"  active_count             : {result.get('active_count', 0)}")
    print(f"  watching_count           : {result.get('watching_count', 0)}")
    print(f"  resolved_count           : {result.get('resolved_count', 0)}")
    print(f"  top_blocker              : {top.get('blocker_id', 'NONE')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  vault_mutated            : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    return result


def cmd_executable_unlock_tracker() -> dict:
    """Build executable truth unlock tracker."""
    _section("EXECUTABLE-UNLOCK-TRACKER")
    ensure_utf8_stdout()
    result = build_executable_unlock_tracker()
    top = result.get("top_unlock_requirement", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  unlock_state             : {result.get('unlock_state', 'UNKNOWN')}")
    print(f"  progress_count           : {result.get('progress_count', 0)}")
    print(f"  blocked_count            : {result.get('blocked_count', 0)}")
    print(f"  ready_for_review_count   : {result.get('ready_for_review_count', 0)}")
    print(f"  top_unlock_requirement   : {top.get('requirement_id', 'NONE')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    print("  auto_unlocked            : No")
    print("  operator_required        : Yes")
    return result


def cmd_executable_unlock_status() -> dict:
    """Read-only executable truth unlock tracker status."""
    _section("EXECUTABLE-UNLOCK-STATUS")
    ensure_utf8_stdout()
    result = executable_unlock_status_check()
    top = result.get("top_unlock_requirement", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --executable-unlock-tracker first.")
        return result
    print(f"  unlock_state             : {result.get('unlock_state', 'UNKNOWN')}")
    print(f"  progress_count           : {result.get('progress_count', 0)}")
    print(f"  blocked_count            : {result.get('blocked_count', 0)}")
    print(f"  ready_for_review_count   : {result.get('ready_for_review_count', 0)}")
    print(f"  top_unlock_requirement   : {top.get('requirement_id', 'NONE')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  vault_mutated            : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    return result


def cmd_executable_dashboard(notify_telegram: bool = False) -> dict:
    """Build executable cognition dashboard."""
    _section("EXECUTABLE-DASHBOARD")
    ensure_utf8_stdout()
    result = build_executable_dashboard()
    top_blocker = result.get("top_blocker", {}) or {}
    top_unlock = result.get("top_unlock_requirement", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  review_queue_count       : {result.get('review_queue_count', 0)}")
    print(f"  gate_status              : {result.get('gate_status', 'UNKNOWN')}")
    print(f"  blocker_count            : {result.get('blocker_count', 0)}")
    print(f"  unlock_state             : {result.get('unlock_state', 'UNKNOWN')}")
    print(f"  top_blocker              : {top_blocker.get('blocker_id', 'NONE')}")
    print(f"  top_unlock_requirement   : {top_unlock.get('requirement_id', 'NONE')}")
    print(f"  executable_truth_state   : {result.get('executable_truth_state', 'UNKNOWN')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    notification = {"ok": False, "notification_sent": False, "status": "NOT_REQUESTED"}
    if notify_telegram:
        message = format_executable_dashboard_card(result)
        anti_spam = anti_spam_decision("executable-dashboard", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "notification_sent": False, "status": anti_spam.get("status", "SUPPRESSED")}
        result["anti_spam"] = anti_spam
        print("  notify_telegram          : Yes")
        print(f"  telegram_status          : {notification.get('status', 'UNKNOWN')}")
    else:
        print("  notify_telegram          : No")
    result["notification"] = notification
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    return result


def cmd_executable_operator_review() -> dict:
    """Build executable operator review workflow."""
    _section("EXECUTABLE-OPERATOR-REVIEW")
    ensure_utf8_stdout()
    result = build_executable_operator_review()
    print(f"  review_status            : {result.get('review_status', 'UNKNOWN')}")
    print(f"  default_decision         : {result.get('default_decision', 'KEEP_BLOCKED')}")
    print(f"  dashboard_state          : {result.get('dashboard_state', 'UNKNOWN')}")
    print(f"  reviewable_items         : {len(result.get('reviewable_items', []))}")
    print(f"  blocked_items            : {len(result.get('blocked_items', []))}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    print("  auto_unlocked            : No")
    return result


def cmd_executable_operator_review_status() -> dict:
    """Read-only executable operator review workflow status."""
    _section("EXECUTABLE-OPERATOR-REVIEW-STATUS")
    ensure_utf8_stdout()
    result = executable_operator_review_status_check()
    print(f"  review_status            : {result.get('review_status', 'UNKNOWN')}")
    if result.get("review_status") == "NOT_RUN":
        print("  Run --executable-operator-review first.")
        return result
    print(f"  default_decision         : {result.get('default_decision', 'KEEP_BLOCKED')}")
    print(f"  dashboard_state          : {result.get('dashboard_state', 'UNKNOWN')}")
    print(f"  reviewable_items         : {result.get('reviewable_count', 0)}")
    print(f"  blocked_items            : {result.get('blocked_count', 0)}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  vault_mutated            : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    return result


def cmd_executable_farming_observatory() -> dict:
    """Build executable evidence farming observatory."""
    _section("EXECUTABLE-EVIDENCE-FARMING")
    ensure_utf8_stdout()
    result = build_executable_farming_observatory()
    top = result.get("top_target", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  farming_state            : {result.get('farming_state', 'UNKNOWN')}")
    print(f"  target_count             : {result.get('target_count', 0)}")
    print(f"  unlock_candidates        : {result.get('unlock_candidate_count', 0)}")
    print(f"  top_target               : {top.get('target_id', 'NONE')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    print("  auto_unlocked            : No")
    return result


def cmd_executable_farming_status() -> dict:
    """Read-only executable evidence farming observatory status."""
    _section("EXECUTABLE-FARMING-STATUS")
    ensure_utf8_stdout()
    result = executable_farming_status_check()
    top = result.get("top_target", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --executable-farming-observatory first.")
        return result
    print(f"  farming_state            : {result.get('farming_state', 'UNKNOWN')}")
    print(f"  target_count             : {result.get('target_count', 0)}")
    print(f"  unlock_candidates        : {result.get('unlock_candidate_count', 0)}")
    print(f"  top_target               : {top.get('target_id', 'NONE')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  vault_mutated            : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    return result


def cmd_executable_farming_registry() -> dict:
    """Build executable farming target registry."""
    _section("EXECUTABLE-FARMING-REGISTRY")
    ensure_utf8_stdout()
    result = build_executable_farming_registry()
    top = result.get("top_target", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  target_count             : {result.get('target_count', 0)}")
    print(f"  top_target               : {top.get('target_id', 'NONE')}")
    print(f"  seeding_count            : {result.get('seeding_count', 0)}")
    print(f"  ready_for_review_count   : {result.get('ready_for_review_count', 0)}")
    print(f"  unlocked_count           : {result.get('unlocked_count', 0)}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    print("  auto_unlocked            : No")
    return result


def cmd_executable_farming_target_status() -> dict:
    """Read-only executable farming target registry status."""
    _section("EXECUTABLE-FARMING-TARGET-STATUS")
    ensure_utf8_stdout()
    result = executable_farming_target_status_check()
    top = result.get("top_target", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --executable-farming-registry first.")
        return result
    print(f"  target_count             : {result.get('target_count', 0)}")
    print(f"  top_target               : {top.get('target_id', 'NONE')}")
    print(f"  seeding_count            : {result.get('seeding_count', 0)}")
    print(f"  ready_for_review_count   : {result.get('ready_for_review_count', 0)}")
    print(f"  unlocked_count           : {result.get('unlocked_count', 0)}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  vault_mutated            : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    return result


def cmd_executable_farming_progress() -> dict:
    """Build executable farming progress tracker."""
    _section("EXECUTABLE-FARMING-PROGRESS")
    ensure_utf8_stdout()
    result = build_executable_farming_progress()
    top = result.get("top_progress_target", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  progress_state           : {result.get('progress_state', 'UNKNOWN')}")
    print(f"  target_count             : {result.get('target_count', 0)}")
    print(f"  growing_count            : {result.get('growing_count', 0)}")
    print(f"  ready_count              : {result.get('ready_count', 0)}")
    print(f"  top_progress_target      : {top.get('progress_id', 'NONE')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    print("  auto_unlocked            : No")
    return result


def cmd_executable_farming_progress_status() -> dict:
    """Read-only executable farming progress tracker status."""
    _section("EXECUTABLE-FARMING-PROGRESS-STATUS")
    ensure_utf8_stdout()
    result = executable_farming_progress_status_check()
    top = result.get("top_progress_target", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --executable-farming-progress first.")
        return result
    print(f"  progress_state           : {result.get('progress_state', 'UNKNOWN')}")
    print(f"  target_count             : {result.get('target_count', 0)}")
    print(f"  growing_count            : {result.get('growing_count', 0)}")
    print(f"  ready_count              : {result.get('ready_count', 0)}")
    print(f"  top_progress_target      : {top.get('progress_id', 'NONE')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  vault_mutated            : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    return result


def cmd_executable_farming_dashboard(notify_telegram: bool = False) -> dict:
    """Build executable farming dashboard."""
    _section("EXECUTABLE-FARMING-DASHBOARD")
    ensure_utf8_stdout()
    result = build_executable_farming_dashboard()
    top_target = result.get("top_target", {}) or {}
    top_progress = result.get("top_progress_target", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  farming_state            : {result.get('farming_state', 'UNKNOWN')}")
    print(f"  target_count             : {result.get('target_count', 0)}")
    print(f"  seeding_count            : {result.get('seeding_count', 0)}")
    print(f"  growing_count            : {result.get('growing_count', 0)}")
    print(f"  ready_count              : {result.get('ready_count', 0)}")
    print(f"  unlock_candidates        : {result.get('unlock_candidates', 0)}")
    print(f"  top_target               : {top_target.get('target_id', 'NONE')}")
    print(f"  top_progress_target      : {top_progress.get('progress_id', 'NONE')}")
    print(f"  executable_truth_state   : {result.get('executable_truth_state', 'UNKNOWN')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    notification = {"ok": False, "notification_sent": False, "status": "NOT_REQUESTED"}
    if notify_telegram:
        message = format_executable_farming_card(result)
        anti_spam = anti_spam_decision("executable-farming-dashboard", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "notification_sent": False, "status": anti_spam.get("status", "SUPPRESSED")}
        result["anti_spam"] = anti_spam
        print("  notify_telegram          : Yes")
        print(f"  telegram_status          : {notification.get('status', 'UNKNOWN')}")
    else:
        print("  notify_telegram          : No")
    result["notification"] = notification
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    print("  auto_unlocked            : No")
    return result


def cmd_executable_unlock_pressure(notify_telegram: bool = False) -> dict:
    """Build executable unlock pressure monitor."""
    _section("EXECUTABLE-UNLOCK-PRESSURE")
    ensure_utf8_stdout()
    result = build_executable_unlock_pressure()
    top = result.get("top_pressure_target", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    print(f"  pressure_state           : {result.get('pressure_state', 'UNKNOWN')}")
    print(f"  target_count             : {result.get('target_count', 0)}")
    print(f"  frontier_count           : {result.get('frontier_count', 0)}")
    print(f"  top_pressure_target      : {top.get('pressure_id', 'NONE')}")
    print(f"  unlock_readiness         : {result.get('unlock_readiness', 'UNKNOWN')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    notification = {"ok": False, "notification_sent": False, "status": "NOT_REQUESTED"}
    if notify_telegram:
        message = format_executable_farming_card(result)
        anti_spam = anti_spam_decision("executable-unlock-pressure", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "notification_sent": False, "status": anti_spam.get("status", "SUPPRESSED")}
        result["anti_spam"] = anti_spam
        print("  notify_telegram          : Yes")
        print(f"  telegram_status          : {notification.get('status', 'UNKNOWN')}")
    else:
        print("  notify_telegram          : No")
    result["notification"] = notification
    print("  advisory_only            : Yes")
    print("  runtime_modified         : No")
    print("  replay_executed          : No")
    print("  bot_run                  : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    print("  auto_unlocked            : No")
    return result


def cmd_executable_unlock_pressure_status() -> dict:
    """Read-only executable unlock pressure monitor status."""
    _section("EXECUTABLE-UNLOCK-PRESSURE-STATUS")
    ensure_utf8_stdout()
    result = executable_unlock_pressure_status_check()
    top = result.get("top_pressure_target", {}) or {}
    print(f"  status                   : {result.get('status', 'UNKNOWN')}")
    if result.get("status") == "NOT_RUN":
        print("  Run --executable-unlock-pressure first.")
        return result
    print(f"  pressure_state           : {result.get('pressure_state', 'UNKNOWN')}")
    print(f"  target_count             : {result.get('target_count', 0)}")
    print(f"  frontier_count           : {result.get('frontier_count', 0)}")
    print(f"  top_pressure_target      : {top.get('pressure_id', 'NONE')}")
    print(f"  unlock_readiness         : {result.get('unlock_readiness', 'UNKNOWN')}")
    print(f"  operator_action          : {result.get('operator_action', '')}")
    print("  vault_mutated            : No")
    print("  executable_approved      : No")
    print("  truth_promoted           : No")
    return result


def cmd_decision_link_enrich(notify_telegram: bool = False) -> dict:
    """Run decision link enrichment. Writes enrichment + orphan reduction reports."""
    _section("DECISION-LINK-ENRICH")
    result = run_link_enrichment()
    print(f"  total_decisions          : {result['total_decisions']}")
    print(f"  enriched_count           : {result['enriched_count']}")
    print(f"  links_added_total        : {result['links_added_total']}")
    print(f"  frontier_links_added     : {result['frontier_links_added']}")
    print(f"  reasoning_links_added    : {result['reasoning_links_added']}")
    print(f"  synthesis_links_added    : {result['synthesis_links_added']}")
    print(f"  proposal_links_added     : {result['proposal_links_added']}")
    print(f"  orphans_before           : {result['orphans_before']}")
    print(f"  orphans_after            : {result['orphans_after']}")
    print(f"  orphans_reduced          : {result['orphans_reduced']}")
    explanation = result.get("explanation", "")
    if explanation:
        print(f"  explanation              : {explanation[:120]}")
    print("  runtime_modified         : No")
    print("  trading_modified         : No")
    print("  replay_modified          : No")
    notification = None
    if notify_telegram:
        message = format_link_enrichment_card(result)
        anti_spam = anti_spam_decision("decision-link-enrich", message)
        if anti_spam["should_send"]:
            notification = send_telegram_notification(message)
        else:
            notification = {"ok": False, "status": anti_spam["status"], "notification_sent": False}
        result["telegram_notification"] = notification
        print(f"  notify_telegram          : Yes")
        print(f"  notification_status      : {notification['status']}")
        print(f"  notification_sent        : {'Yes' if notification.get('notification_sent') else 'No'}")
    else:
        print("  notify_telegram          : No")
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
        "--telegram-preview",
        choices=[
            "research-state", "daily-digest", "proposals",
            "external-bridge", "novel-synthesis", "discovery-bridge",
        ],
        help="Render a beautiful Telegram preview locally without sending.",
    )
    parser.add_argument(
        "--telegram-delivery-audit",
        action="store_true",
        help="Build and print the Telegram delivery audit report.",
    )
    parser.add_argument(
        "--semantic-note-refactor",
        action="store_true",
        help="Transform metadata-dump notes into readable Markdown with wikilinks.",
    )
    parser.add_argument(
        "--semantic-note-refactor-dry-run",
        action="store_true",
        help="Dry-run of semantic note refactor (compute only, no writes).",
    )
    parser.add_argument(
        "--semantic-note-refactor-status",
        action="store_true",
        help="Check state of the 4 target note directories without modifying them.",
    )
    parser.add_argument(
        "--graph-intelligence",
        action="store_true",
        help="Build graph entity index, link summary, clusters, and orphan report.",
    )
    parser.add_argument(
        "--graph-intelligence-status",
        action="store_true",
        help="Check graph intelligence output status.",
    )
    parser.add_argument(
        "--quant-reasoning",
        action="store_true",
        help=(
            "Build Phase 56 quant reasoning maps and notes linking formula, concept, "
            "replay, lifecycle, frontier, and novel synthesis. Advisory-only."
        ),
    )
    parser.add_argument(
        "--quant-reasoning-status",
        action="store_true",
        help="Check Phase 56 quant reasoning output status.",
    )
    parser.add_argument(
        "--graph-visual-taxonomy",
        action="store_true",
        help="Build graph color groups, color mapping, and filter presets.",
    )
    parser.add_argument(
        "--graph-visual-taxonomy-status",
        action="store_true",
        help="Check graph visual taxonomy output status.",
    )
    parser.add_argument(
        "--real-ingestion-status",
        action="store_true",
        help="Check real ingestion registry and output status.",
    )
    parser.add_argument(
        "--enable-real-discovery",
        action="store_true",
        help="Run real ingestion for all approved providers (YOUTUBE, X, GITHUB, POLYMARKET).",
    )
    parser.add_argument(
        "--real-provider",
        choices=["GITHUB", "RSS", "YOUTUBE", "X", "POLYMARKET"],
        help="Run real ingestion for a specific approved provider.",
    )
    parser.add_argument(
        "--real-discovery-dry-run",
        action="store_true",
        help="Dry-run of real ingestion (compute only, no notes or JSON written).",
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
        help="With --external-signal-bridge or --novel-synthesis, also create governed DRAFT proposal notes.",
    )
    parser.add_argument(
        "--create-frontiers",
        action="store_true",
        help="With --novel-synthesis, write DRAFT emergent frontier notes (max 3 per run).",
    )
    parser.add_argument(
        "--source-type",
        choices=["YOUTUBE", "X", "X_THREADS", "GITHUB", "BLOG", "BLOGS", "PAPERS", "POLYMARKET", "CRYPTO", "CRYPTO_MARKET_STRUCTURE", "INGESTION_QUEUE"],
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
        "--curated-learning-status",
        action="store_true",
        help="Report curated external learning queue status. No browsing.",
    )
    parser.add_argument(
        "--curated-add-source",
        action="store_true",
        help="Register an operator-curated source as CANDIDATE_SOURCE. Requires --source-type and --title.",
    )
    parser.add_argument(
        "--curated-learning-digest",
        action="store_true",
        help="Build mobile-readable curated learning digest.",
    )
    parser.add_argument(
        "--curated-learning-review",
        action="store_true",
        help="Build operator review queue for curated learning sources.",
    )
    parser.add_argument(
        "--curated-generate-proposals",
        action="store_true",
        help="Generate DRAFT proposal notes from curated learning weak signals.",
    )
    parser.add_argument(
        "--watchlist-status",
        action="store_true",
        help="Report governed external watchlist registry status. No browsing.",
    )
    parser.add_argument(
        "--watchlist-add-query",
        action="store_true",
        help="Add an operator-approved future discovery query. Requires --priority, --category, and --query.",
    )
    parser.add_argument(
        "--watchlist-summary",
        action="store_true",
        help="Summarize approved watchlist queries and priority distribution.",
    )
    parser.add_argument(
        "--watchlist-noise-status",
        action="store_true",
        help="Show governed noise filter terms for future discovery.",
    )
    parser.add_argument(
        "--discovery-provider-status",
        action="store_true",
        help="Report external discovery provider interface status. Mock-only, no browsing.",
    )
    parser.add_argument(
        "--watchlist-discover-mock",
        action="store_true",
        help="Run deterministic local mock discovery from approved watchlist queries.",
    )
    parser.add_argument(
        "--watchlist-discovery-digest",
        action="store_true",
        help="Build a mobile-readable digest of latest mock discovery candidates.",
    )
    parser.add_argument(
        "--discovery-bridge-status",
        action="store_true",
        help="Report discovery candidate bridge pipeline status.",
    )
    parser.add_argument(
        "--discovery-bridge",
        action="store_true",
        help="Bridge discovery candidates to weak-signal syntheses. Use --create-proposals for DRAFT proposals.",
    )
    parser.add_argument(
        "--watchlist-discover-github",
        action="store_true",
        help="Explicitly run controlled GitHub public search discovery. No auth, no scraping.",
    )
    parser.add_argument(
        "--watchlist-discover-rss",
        action="store_true",
        help="Explicitly run controlled RSS discovery from approved feed URLs only.",
    )
    parser.add_argument(
        "--watchlist-discover-real",
        action="store_true",
        help="Explicitly run a real controlled discovery provider. Requires --provider GITHUB or RSS.",
    )
    parser.add_argument(
        "--provider",
        choices=["GITHUB", "RSS"],
        help="Real discovery provider for --watchlist-discover-real.",
    )
    parser.add_argument(
        "--rss-feed-status",
        action="store_true",
        help="Report approved RSS feed registry status.",
    )
    parser.add_argument(
        "--rss-add-feed",
        action="store_true",
        help="Add an operator-approved RSS feed. Requires --name, --url, and --category.",
    )
    parser.add_argument(
        "--rss-discover",
        action="store_true",
        help="Run RSS discovery using only the approved RSS feed registry.",
    )
    parser.add_argument(
        "--rss-discovery-digest",
        action="store_true",
        help="Build a digest of latest RSS discovery candidates.",
    )
    parser.add_argument(
        "--rss-feed-candidates",
        action="store_true",
        help="List RSS feed candidates. No fetching, no approval.",
    )
    parser.add_argument(
        "--rss-approve-feed",
        action="store_true",
        help="Approve a named RSS feed candidate into the approved registry. Requires --name.",
    )
    parser.add_argument(
        "--rss-reject-feed",
        action="store_true",
        help="Reject a named RSS feed candidate. Requires --name and --reason.",
    )
    parser.add_argument(
        "--name",
        help="Name for RSS feed commands.",
    )
    parser.add_argument(
        "--reason",
        help="Reason for --rss-reject-feed.",
    )
    parser.add_argument(
        "--priority",
        choices=["P0", "P1", "P2"],
        help="Priority for --watchlist-add-query.",
    )
    parser.add_argument(
        "--category",
        help="Category for --watchlist-add-query.",
    )
    parser.add_argument(
        "--query",
        help="Approved research query for --watchlist-add-query.",
    )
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
    parser.add_argument(
        "--research-cycle-interval",
        type=int,
        default=900,
        help="Cycle interval in seconds for the unified --live research loop. Default: 900 (15 minutes).",
    )
    parser.add_argument(
        "--disable-research-loop",
        action="store_true",
        help="With --live, do not start the governed research loop scheduler.",
    )
    parser.add_argument(
        "--enable-watchlist-loop",
        action="store_true",
        help="Enable the MOCK-only watchlist discovery bridge stage in research/live loop. Default: enabled.",
    )
    parser.add_argument(
        "--disable-watchlist-loop",
        action="store_true",
        help="Disable the watchlist discovery bridge stage in research/live loop.",
    )
    parser.add_argument(
        "--watchlist-loop-provider",
        choices=["MOCK"],
        default="MOCK",
        help="Provider for watchlist loop stage. Only MOCK is allowed for automatic loop execution.",
    )
    parser.add_argument(
        "--watchlist-loop-create-proposals",
        action="store_true",
        help="Allow watchlist loop to create bounded DRAFT proposals. Default: off.",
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
        help="Build priority-ordered frontier list (P0 blocking -> P3 watchlist).",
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
    # Phase 52 — Novel Synthesis Engine
    parser.add_argument(
        "--novel-synthesis-status",
        action="store_true",
        help="Check novel synthesis engine structure and output status. No writes.",
    )
    parser.add_argument(
        "--novel-synthesis",
        action="store_true",
        help=(
            "Run multi-source novel synthesis pipeline. "
            "Merges discovery, bridge, frontier, contradiction, pressure, and entity sources. "
            "Use --create-frontiers to write DRAFT frontier notes (max 3). "
            "Use --create-proposals to write DRAFT proposal notes. "
            "Use --notify-telegram for Telegram digest."
        ),
    )
    parser.add_argument(
        "--max-source-candidates",
        type=int,
        default=25,
        help="Maximum source candidates for --generate-proposals-fast. Default: 25.",
    )
    # Phase 52A — Synthesis Observatory
    parser.add_argument(
        "--synthesis-observatory-status",
        action="store_true",
        help="Check synthesis observatory output structure and explanation counts. No writes.",
    )
    parser.add_argument(
        "--synthesis-observatory",
        action="store_true",
        help=(
            "Build frontier explainability layer from Phase 52 synthesis outputs. "
            "Generates source graph, reason chain, lineage, and confidence data per frontier. "
            "Use --notify-telegram for Observatory Telegram digest."
        ),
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

    # Phase 58B — Decision Memory CLI
    parser.add_argument(
        "--decision-memory-status",
        action="store_true",
        help=(
            "Read or build decision memory status. Shows state counts and operator attention queue. "
            "No records created. Offline-only. No runtime authority."
        ),
    )
    parser.add_argument(
        "--decision-capture-proposal",
        action="store_true",
        help=(
            "Capture a new DRAFT decision proposal. "
            "Requires --title, --reason, and at least one --source-link. "
            "Creates DRAFT record only. Operator must advance lifecycle manually."
        ),
    )
    parser.add_argument(
        "--decision-move",
        action="store_true",
        help=(
            "Move a decision record to a new lifecycle state. "
            "Requires --decision-id and --decision-state. "
            "Validates transition matrix from Phase 58A. "
            "Use --reason for operator notes. "
            "Use --invalidation-reason when moving to INVALIDATED."
        ),
    )
    parser.add_argument(
        "--decision-operator-summary",
        action="store_true",
        help=(
            "Build fresh operator summary across all decision records. "
            "Shows counts by state, pending reviews, and next action. "
            "Use --notify-telegram to send Telegram digest."
        ),
    )
    parser.add_argument(
        "--decision-id",
        metavar="DM-YYYYMMDD-XXXX",
        help="Decision record ID for --decision-move. Format: DM-YYYYMMDD-XXXX.",
    )
    parser.add_argument(
        "--decision-state",
        choices=["PROPOSED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "INVALIDATED", "ARCHIVED"],
        metavar="STATE",
        help=(
            "Target state for --decision-move. "
            "Choices: PROPOSED, UNDER_REVIEW, ACCEPTED, REJECTED, INVALIDATED, ARCHIVED."
        ),
    )
    parser.add_argument(
        "--source-link",
        action="append",
        dest="source_links",
        metavar="LINK",
        help=(
            "Source link for --decision-capture-proposal (vault path or reference). "
            "Repeat to add multiple: --source-link '[[NOTE_A]]' --source-link '[[NOTE_B]]'."
        ),
    )
    parser.add_argument(
        "--invalidation-reason",
        metavar="REASON",
        help="Required when --decision-move targets INVALIDATED. Name the contradicting evidence.",
    )

    # Phase 59A — Research Attention Engine
    parser.add_argument(
        "--attention-status",
        action="store_true",
        help=(
            "Read-only status of last saved attention outputs. "
            "Shows overall health, pressure labels, and tier distribution. No vault scan."
        ),
    )
    parser.add_argument(
        "--attention-summary",
        action="store_true",
        help=(
            "Scan vault and build full attention status. "
            "Writes attention_status.json, attention_budget.json, memory_pressure.json "
            "to outputs/governance/. Use --notify-telegram for Telegram digest."
        ),
    )

    # Phase 59C — Memory Decay Engine
    parser.add_argument(
        "--memory-decay-status",
        action="store_true",
        help=(
            "Read-only status of last saved memory decay outputs. "
            "Shows overall health, scored notes, stale percentage, archive candidates. No vault scan."
        ),
    )
    parser.add_argument(
        "--memory-stale-report",
        action="store_true",
        help="Read-only stale memory report. Lists STALE-state notes sorted by decay score.",
    )
    parser.add_argument(
        "--memory-archive-candidates",
        action="store_true",
        help="Read-only archive candidates list. Advisory only -- no vault mutations.",
    )
    parser.add_argument(
        "--memory-pressure",
        action="store_true",
        help="Read-only memory decay pressure check. Shows decay pressure label and stale percentage.",
    )

    # Phase 59D — Ontology Pressure Monitor
    parser.add_argument(
        "--ontology-pressure",
        action="store_true",
        help=(
            "Scan vault and build full ontology pressure status. "
            "Writes 5 JSON outputs to outputs/ontology_pressure/. Advisory only."
        ),
    )
    parser.add_argument(
        "--entity-capacity",
        action="store_true",
        help="Read-only entity capacity check from last saved outputs.",
    )
    parser.add_argument(
        "--memory-debt",
        action="store_true",
        help="Read-only memory debt check from last saved outputs.",
    )
    parser.add_argument(
        "--growth-pressure",
        action="store_true",
        help="Read-only growth pressure check from last saved outputs.",
    )

    # Phase 59E — Cognition Compression + Graph Repair
    parser.add_argument(
        "--compression-status",
        action="store_true",
        help=(
            "Scan vault for near-duplicate notes, repeated external research, "
            "and compression candidates. Writes 4 JSON outputs to "
            "outputs/compression/. Advisory only — no vault mutation."
        ),
    )
    parser.add_argument(
        "--duplicate-report",
        action="store_true",
        help="Read-only duplicate report check from last saved outputs/compression/duplicate_report.json.",
    )
    parser.add_argument(
        "--graph-repair-status",
        action="store_true",
        help=(
            "Scan vault graph for orphan notes, broken entity chains, "
            "isolated frontiers, and governance gaps. Writes 4 JSON outputs to "
            "outputs/graph_repair/. Advisory only — no vault mutation."
        ),
    )
    parser.add_argument(
        "--orphan-clusters",
        action="store_true",
        help="Read-only orphan cluster check from last saved outputs/graph_repair/orphan_clusters.json.",
    )

    # Phase 59F — External Research Dedup + Compression Plan
    parser.add_argument(
        "--external-dedup-status",
        action="store_true",
        help=(
            "Scan 50_EXTERNAL_RESEARCH for duplicate clusters, repeated ingestion "
            "batches, URL duplicates, and near-duplicate note pairs. "
            "Writes 4 JSON outputs to outputs/external_compression/. "
            "Advisory only — no vault mutation."
        ),
    )
    parser.add_argument(
        "--external-duplicate-report",
        action="store_true",
        help="Read-only duplicate cluster report from last saved outputs/external_compression/external_duplicate_clusters.json.",
    )
    parser.add_argument(
        "--external-compression-review",
        action="store_true",
        help="Read-only compression review queue from last saved outputs/external_compression/external_compression_review_queue.json.",
    )
    parser.add_argument(
        "--compression-executor-plan",
        action="store_true",
        help="Build operator-reviewed compression executor plan. Dry-run only.",
    )
    parser.add_argument(
        "--compression-executor-dry-run",
        action="store_true",
        help="Preview duplicate note archive moves. No vault mutation.",
    )
    parser.add_argument(
        "--compression-executor-apply",
        action="store_true",
        help="Apply compression moves only with --operator-approved. No deletion.",
    )
    parser.add_argument(
        "--operator-approved",
        action="store_true",
        help="Required with --compression-executor-apply.",
    )
    parser.add_argument(
        "--external-ingestion-repeat-report",
        action="store_true",
        help="Read-only repeated ingestion report from last saved outputs/external_compression/external_repeated_ingestion_report.json.",
    )

    # Phase 59G — Telegram Governance Upgrade
    parser.add_argument(
        "--governance-notify",
        action="store_true",
        help=(
            "Run governance check across all channels (Decision Memory, Ontology Pressure, "
            "Compression, External Queue, Graph Health). Send priority notifications only "
            "(CRITICAL/HIGH on state change; WARNING on entry; suppress discovery spam). "
            "Advisory only — no vault mutation."
        ),
    )
    parser.add_argument(
        "--governance-status",
        action="store_true",
        help=(
            "Read-only governance status: check all channel states, compute executable reality, "
            "report action-required channels. No notifications sent."
        ),
    )

    # Phase 59H — Operator Action Center
    parser.add_argument(
        "--operator-actions",
        action="store_true",
        help=(
            "Compute operator actions from current governance channel states. "
            "Maps CRITICAL/HIGH/WARNING states to concrete runbook actions. "
            "Sends prioritized Telegram card. Advisory only — no execution."
        ),
    )
    parser.add_argument(
        "--operator-action-status",
        action="store_true",
        help=(
            "Read-only: display current operator action queue from persisted outputs. "
            "Does not recompute. No notifications sent."
        ),
    )

    # Phase 60B — Ingestion Dedup Gate
    parser.add_argument(
        "--ingestion-gate-status",
        action="store_true",
        help=(
            "Scan vault and build ingestion dedup gate status. "
            "Identifies would-block clusters, warning clusters, active cooldowns. "
            "Writes gate outputs to outputs/ingestion_gate/. Advisory only — no vault mutation."
        ),
    )
    parser.add_argument(
        "--blocked-ingestions",
        action="store_true",
        help="Read-only: show blocked ingestion log. No recompute. No notifications.",
    )
    parser.add_argument(
        "--cooldown-status",
        action="store_true",
        help="Read-only: show active and expired ingestion cooldowns.",
    )

    # Phase 60C — Discovery Query Cooldown
    parser.add_argument(
        "--cooldown-frontiers",
        action="store_true",
        help=(
            "Scan gate data and build discovery query cooldown status. "
            "Bootstraps frontier escalation states from ingestion gate dedup report. "
            "Writes 4 outputs to outputs/discovery_cooldown/. Advisory only — no vault mutation."
        ),
    )
    parser.add_argument(
        "--frontier-saturation",
        action="store_true",
        help="Read-only: show frontier saturation summary. No recompute. No notifications.",
    )
    parser.add_argument(
        "--blocked-frontiers",
        action="store_true",
        help="Read-only: show blocked and cooldown frontiers.",
    )
    parser.add_argument(
        "--cooldown-actions",
        action="store_true",
        help="Read-only: show recommended discovery cooldown actions.",
    )

    # Phase 60I — Post-Compression Graph Repair
    parser.add_argument(
        "--post-compression-graph-status",
        action="store_true",
        help=(
            "Scan 57_DECISION_MEMORY for orphan notes after external compression. "
            "Classifies orphans and generates advisory repair plan. "
            "Writes 3 outputs to outputs/post_compression_graph_repair/. Advisory only — no vault mutation."
        ),
    )
    parser.add_argument(
        "--decision-orphan-report",
        action="store_true",
        help="Read-only: show classified orphan list from last post-compression scan.",
    )
    parser.add_argument(
        "--graph-repair-plan",
        action="store_true",
        help="Read-only: show advisory graph repair plan from last post-compression scan.",
    )

    # Phase 60J — Decision Orphan Isolation
    parser.add_argument(
        "--decision-orphan-isolation-plan",
        action="store_true",
        help=(
            "Build isolation plan from Phase 60I orphan report. "
            "Classifies ARCHIVED/test orphans as isolation candidates, protects real decisions. "
            "Writes isolation_plan.json. Advisory only — no registry changes."
        ),
    )
    parser.add_argument(
        "--decision-orphan-isolation-dry-run",
        action="store_true",
        help="Read-only: show isolation plan summary from last dry-run.",
    )
    parser.add_argument(
        "--decision-orphan-isolation-apply",
        action="store_true",
        help=(
            "Apply orphan isolation — write isolated_decisions.json registry. "
            "Requires --operator-approved. No file moves. No deletions. Append-only."
        ),
    )

    # Phase 61A — Memory Debt Observatory
    parser.add_argument(
        "--memory-debt-status",
        action="store_true",
        help=(
            "Scan vault folders by note count, classify HOT/WARM/COLD debt tiers, "
            "and generate advisory archive candidates. "
            "Writes 3 outputs to outputs/memory_debt_observatory/. Advisory only."
        ),
    )
    parser.add_argument(
        "--memory-hotspots",
        action="store_true",
        help="Read-only: show top folders by note count from last debt scan.",
    )
    parser.add_argument(
        "--memory-archive-plan",
        action="store_true",
        help="Read-only: show advisory archive candidate list from last debt scan.",
    )

    # Phase 61B — Compression Archive Lifecycle
    parser.add_argument(
        "--compression-archive-status",
        action="store_true",
        help=(
            "Scan ARCHIVED_DUPLICATES, classify artifacts, compute health projection. "
            "Writes 3 outputs to outputs/compression_archive_lifecycle/. Dry-run by default."
        ),
    )
    parser.add_argument(
        "--compression-archive-plan",
        action="store_true",
        help="Read-only: show last saved archive plan from compression archive lifecycle.",
    )
    parser.add_argument(
        "--compression-archive-apply",
        action="store_true",
        help=(
            "Apply archive registration for ARCHIVED_DUPLICATES files. "
            "Append-only registry. Requires --operator-approved."
        ),
    )

    # Phase 61C — Secondary Memory Debt Reducer
    parser.add_argument(
        "--secondary-memory-status",
        action="store_true",
        help=(
            "Scan INGESTION_QUEUE for machine-generated artifacts, build reduction plan. "
            "Writes 3 outputs to outputs/secondary_memory_debt_reducer/. Dry-run by default."
        ),
    )
    parser.add_argument(
        "--secondary-memory-plan",
        action="store_true",
        help="Read-only: show last saved secondary reduction plan.",
    )
    parser.add_argument(
        "--secondary-memory-apply",
        action="store_true",
        help=(
            "Apply secondary reduction registration for INGESTION_QUEUE artifacts. "
            "Append-only registry. Requires --operator-approved."
        ),
    )

    # Phase 61D — Manual Memory Review Planner
    parser.add_argument(
        "--manual-memory-review-status",
        action="store_true",
        help=(
            "Scan 04_REPLAY, 10_REPORTS, 20_SESSION_INTELLIGENCE and classify notes as "
            "SAFE_REVIEW / NEEDS_OPERATOR / PROTECTED. Advisory only — no mutation."
        ),
    )
    parser.add_argument(
        "--manual-memory-review-plan",
        action="store_true",
        help="Read-only: show last saved manual memory review plan.",
    )

    # Phase 62A — Contradiction Memory Layer
    parser.add_argument(
        "--contradiction-status",
        action="store_true",
        help="Scan contradiction memory and write advisory status outputs.",
    )
    parser.add_argument(
        "--contradiction-create",
        action="store_true",
        help="Create an OPEN contradiction memory record. Requires claim/source/conflict fields.",
    )
    parser.add_argument(
        "--contradiction-summary",
        action="store_true",
        help="Read-only: show last saved contradiction memory summary.",
    )
    parser.add_argument("--claim-a", help="First conflicting claim for --contradiction-create.")
    parser.add_argument("--claim-b", help="Second conflicting claim for --contradiction-create.")
    parser.add_argument("--source-a", help="Source for claim A.")
    parser.add_argument("--source-b", help="Source for claim B.")
    parser.add_argument("--conflict-type", help="Conflict type, e.g. RESEARCH_CLAIM, DECISION, FRONTIER_HYPOTHESIS.")
    parser.add_argument("--severity", help="Contradiction severity: LOW, MEDIUM, HIGH, or CRITICAL.")
    parser.add_argument("--contradiction-id", help="Contradiction record ID for review workflow commands.")
    parser.add_argument(
        "--contradiction-mark-reviewing",
        action="store_true",
        help="Move an OPEN contradiction to REVIEWING. Operator action only.",
    )
    parser.add_argument(
        "--contradiction-mark-resolved",
        action="store_true",
        help="Move a REVIEWING contradiction to RESOLVED. Requires --reason.",
    )
    parser.add_argument(
        "--contradiction-mark-invalidated",
        action="store_true",
        help="Move a REVIEWING contradiction to INVALIDATED. Requires --reason.",
    )
    parser.add_argument(
        "--contradiction-mark-archived",
        action="store_true",
        help="Move a REVIEWING contradiction to ARCHIVED. Requires --reason.",
    )

    # Phase 62C — Contradiction Graph Integration
    parser.add_argument(
        "--contradiction-graph-status",
        action="store_true",
        help="Build contradiction graph outputs linking contradictions to decisions, frontiers, reasoning, synthesis, and evidence.",
    )
    parser.add_argument(
        "--contradiction-links",
        action="store_true",
        help="Read-only: show last saved contradiction graph link counts and orphans.",
    )
    parser.add_argument(
        "--contradiction-summary-graph",
        action="store_true",
        help="Read-only: show last saved contradiction graph summary.",
    )

    # Phase 62D — Contradiction Operator Review Queue
    parser.add_argument(
        "--contradiction-review-queue",
        action="store_true",
        help="Prioritize OPEN contradictions for operator review. Advisory only.",
    )
    parser.add_argument(
        "--contradiction-review-status",
        action="store_true",
        help="Read-only: show last saved contradiction review queue status.",
    )
    parser.add_argument(
        "--contradiction-review-alert",
        action="store_true",
        help="Show top-priority OPEN contradiction alert. Use --notify-telegram to send.",
    )

    parser.add_argument(
        "--contradiction-resolution-status",
        action="store_true",
        help="Build governed contradiction resolution note status outputs.",
    )
    parser.add_argument(
        "--contradiction-resolution-summary",
        action="store_true",
        help="Read-only: show last saved contradiction resolution summary.",
    )
    parser.add_argument(
        "--contradiction-dashboard",
        action="store_true",
        help="Build compact contradiction dashboard summary. Use --notify-telegram to send.",
    )
    parser.add_argument(
        "--contradiction-governance-status",
        action="store_true",
        help="Build contradiction-informed governance pressure and promotion-block status.",
    )
    parser.add_argument(
        "--contradiction-governance-routing",
        action="store_true",
        help="Read-only: show last saved contradiction governance routing decisions.",
    )
    parser.add_argument(
        "--contradiction-governance-alert",
        action="store_true",
        help="Read-only: show contradiction governance alert card. Use --notify-telegram to send.",
    )
    parser.add_argument(
        "--session-edge-review-plan",
        action="store_true",
        help="Build SESSION_EDGE evidence review plan. Review-only; no resolution.",
    )
    parser.add_argument(
        "--session-edge-review-status",
        action="store_true",
        help="Read-only: show last saved SESSION_EDGE review plan status.",
    )
    parser.add_argument(
        "--session-edge-collector-plan",
        action="store_true",
        help="Build SESSION_EDGE evidence collector plan. Plan-only; no replay execution.",
    )
    parser.add_argument(
        "--session-edge-collector-status",
        action="store_true",
        help="Read-only: show last saved SESSION_EDGE evidence collector status.",
    )
    parser.add_argument(
        "--session-edge-intake-schema",
        action="store_true",
        help="Build SESSION_EDGE future evidence intake schema. Schema-only.",
    )
    parser.add_argument(
        "--session-edge-intake-status",
        action="store_true",
        help="Read-only: show last saved SESSION_EDGE intake schema status.",
    )
    parser.add_argument(
        "--session-edge-dashboard",
        action="store_true",
        help="Build unified SESSION_EDGE review dashboard. Use --notify-telegram to send.",
    )
    parser.add_argument(
        "--executable-review-status",
        action="store_true",
        help="Read-only: show last saved executable cognition review queue status.",
    )
    parser.add_argument(
        "--executable-review-queue",
        action="store_true",
        help="Build executable cognition review queue. Advisory only; no runtime, replay, bot, or approval.",
    )
    parser.add_argument(
        "--executable-approval-status",
        action="store_true",
        help="Read-only: show last saved executable cognition approval gate status.",
    )
    parser.add_argument(
        "--executable-approval-gate",
        action="store_true",
        help="Build executable cognition approval gate. Advisory only; no executable approval.",
    )

    # Phase 60D — Bridge Pipeline Gate Integration
    parser.add_argument(
        "--executable-blocker-status",
        action="store_true",
        help="Read-only: show last saved executable truth blocker registry status.",
    )
    parser.add_argument(
        "--executable-blocker-registry",
        action="store_true",
        help="Build executable truth blocker registry. Advisory only; no unblock or approval.",
    )
    parser.add_argument(
        "--executable-unlock-status",
        action="store_true",
        help="Read-only: show last saved executable truth unlock tracker status.",
    )
    parser.add_argument(
        "--executable-unlock-tracker",
        action="store_true",
        help="Build executable truth unlock tracker. Advisory only; no unlock or approval.",
    )
    parser.add_argument(
        "--executable-dashboard",
        action="store_true",
        help="Build executable cognition dashboard. Use --notify-telegram to send.",
    )
    parser.add_argument(
        "--executable-operator-review-status",
        action="store_true",
        help="Read-only: show last saved executable operator review workflow status.",
    )
    parser.add_argument(
        "--executable-operator-review",
        action="store_true",
        help="Build executable operator review workflow. Advisory only; no approval or unlock.",
    )
    parser.add_argument(
        "--executable-farming-status",
        action="store_true",
        help="Read-only: show last saved executable evidence farming observatory status.",
    )
    parser.add_argument(
        "--executable-farming-observatory",
        action="store_true",
        help="Build executable evidence farming observatory. Research-only; no runtime or approval.",
    )
    parser.add_argument(
        "--executable-farming-registry",
        action="store_true",
        help="Build executable evidence farming target registry. Research-only; no unlock or approval.",
    )
    parser.add_argument(
        "--executable-farming-target-status",
        action="store_true",
        help="Read-only: show last saved executable farming target registry status.",
    )
    parser.add_argument(
        "--executable-farming-progress",
        action="store_true",
        help="Build executable farming progress tracker. Research-only; no unlock or approval.",
    )
    parser.add_argument(
        "--executable-farming-progress-status",
        action="store_true",
        help="Read-only: show last saved executable farming progress tracker status.",
    )
    parser.add_argument(
        "--executable-farming-dashboard",
        action="store_true",
        help="Build executable farming dashboard. Use --notify-telegram to send.",
    )
    parser.add_argument(
        "--executable-unlock-pressure",
        action="store_true",
        help="Build executable farming unlock pressure monitor. Research-only.",
    )
    parser.add_argument(
        "--executable-unlock-pressure-status",
        action="store_true",
        help="Read-only: show last saved executable unlock pressure monitor status.",
    )

    parser.add_argument(
        "--bridge-gate-status",
        action="store_true",
        help="Read-only: show bridge pipeline gate decisions from governance output.",
    )
    parser.add_argument(
        "--bridge-gate-dry-run",
        action="store_true",
        help=(
            "Run bridge pipeline gate checks without creating bridge notes, "
            "candidate notes, proposals, replay, or trading actions."
        ),
    )

    # Phase 58D — Decision Link Enrichment
    parser.add_argument(
        "--historical-saturation-bootstrap",
        action="store_true",
        help=(
            "Bootstrap historical duplicate saturation registry and blocklist "
            "from saved compression/governance reports. No vault mutation."
        ),
    )
    parser.add_argument(
        "--historical-saturation-status",
        action="store_true",
        help="Read-only: show historical saturation registry status.",
    )

    parser.add_argument(
        "--decision-link-enrich-status",
        action="store_true",
        help=(
            "Read-only status of decision link enrichment outputs. "
            "Shows whether enrichment and orphan reports exist. No build."
        ),
    )
    parser.add_argument(
        "--decision-link-enrich",
        action="store_true",
        help=(
            "Enrich decision notes with semantic wikilinks to frontiers, "
            "QR chains, novel synthesis, and proposal notes. "
            "Idempotent: running twice does not duplicate links. "
            "Writes decision_link_enrichment_report.json and "
            "decision_orphan_reduction_report.json. "
            "Use --notify-telegram for Telegram digest."
        ),
    )

    # Phase 58C — Decision Memory Graph
    parser.add_argument(
        "--decision-graph-status",
        action="store_true",
        help=(
            "Check decision memory graph output status. Read-only — no build. "
            "Shows which JSON outputs exist and capture map record count."
        ),
    )
    parser.add_argument(
        "--decision-graph",
        action="store_true",
        help=(
            "Build decision memory graph from capture map. "
            "Extracts wikilinks, builds frontier/proposal/reasoning/synthesis edges. "
            "Writes decision_graph.json, decision_frontier_links.json, "
            "decision_reasoning_links.json, decision_synthesis_links.json, "
            "decision_graph_status.json, and DECISION_GRAPH_INDEX.md. "
            "Use --notify-telegram for Telegram digest."
        ),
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
        args.telegram_preview,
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
        args.curated_learning_status,
        args.curated_add_source,
        args.curated_learning_digest,
        args.curated_learning_review,
        args.curated_generate_proposals,
        args.watchlist_status,
        args.watchlist_add_query,
        args.watchlist_summary,
        args.watchlist_noise_status,
        args.discovery_provider_status,
        args.watchlist_discover_mock,
        args.watchlist_discovery_digest,
        args.discovery_bridge_status,
        args.discovery_bridge,
        args.watchlist_discover_github,
        args.watchlist_discover_rss,
        args.watchlist_discover_real,
        args.rss_feed_status,
        args.rss_add_feed,
        args.rss_discover,
        args.rss_discovery_digest,
        args.rss_feed_candidates,
        args.rss_approve_feed,
        args.rss_reject_feed,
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
        args.novel_synthesis_status,
        args.novel_synthesis,
        args.create_frontiers,
        args.synthesis_observatory_status,
        args.synthesis_observatory,
        args.telegram_delivery_audit,
        args.semantic_note_refactor,
        args.semantic_note_refactor_dry_run,
        args.semantic_note_refactor_status,
        args.graph_intelligence,
        args.graph_intelligence_status,
        args.quant_reasoning,
        args.quant_reasoning_status,
        args.graph_visual_taxonomy,
        args.graph_visual_taxonomy_status,
        args.real_ingestion_status,
        args.enable_real_discovery,
        args.real_provider,
        args.real_discovery_dry_run,
        args.decision_memory_status,
        args.decision_capture_proposal,
        args.decision_move,
        args.decision_operator_summary,
        args.decision_graph_status,
        args.decision_graph,
        args.decision_link_enrich_status,
        args.decision_link_enrich,
        args.attention_status,
        args.attention_summary,
        args.memory_decay_status,
        args.memory_stale_report,
        args.memory_archive_candidates,
        args.memory_pressure,
        args.ontology_pressure,
        args.entity_capacity,
        args.memory_debt,
        args.growth_pressure,
        args.compression_status,
        args.duplicate_report,
        args.graph_repair_status,
        args.orphan_clusters,
        args.external_dedup_status,
        args.external_duplicate_report,
        args.external_compression_review,
        args.compression_executor_plan,
        args.compression_executor_dry_run,
        args.compression_executor_apply,
        args.external_ingestion_repeat_report,
        args.governance_notify,
        args.governance_status,
        args.operator_actions,
        args.operator_action_status,
        args.ingestion_gate_status,
        args.blocked_ingestions,
        args.cooldown_status,
        args.cooldown_frontiers,
        args.frontier_saturation,
        args.blocked_frontiers,
        args.cooldown_actions,
        args.bridge_gate_status,
        args.bridge_gate_dry_run,
        args.historical_saturation_bootstrap,
        args.historical_saturation_status,
        args.post_compression_graph_status,
        args.decision_orphan_report,
        args.graph_repair_plan,
        args.decision_orphan_isolation_plan,
        args.decision_orphan_isolation_dry_run,
        args.decision_orphan_isolation_apply,
        args.memory_debt_status,
        args.memory_hotspots,
        args.memory_archive_plan,
        args.compression_archive_status,
        args.compression_archive_plan,
        args.compression_archive_apply,
        args.secondary_memory_status,
        args.secondary_memory_plan,
        args.secondary_memory_apply,
        args.manual_memory_review_status,
        args.manual_memory_review_plan,
        args.contradiction_status,
        args.contradiction_create,
        args.contradiction_summary,
        args.contradiction_mark_reviewing,
        args.contradiction_mark_resolved,
        args.contradiction_mark_invalidated,
        args.contradiction_mark_archived,
        args.contradiction_graph_status,
        args.contradiction_links,
        args.contradiction_summary_graph,
        args.contradiction_review_queue,
        args.contradiction_review_status,
        args.contradiction_review_alert,
        args.contradiction_resolution_status,
        args.contradiction_resolution_summary,
        args.contradiction_dashboard,
        args.contradiction_governance_status,
        args.contradiction_governance_routing,
        args.contradiction_governance_alert,
        args.session_edge_review_plan,
        args.session_edge_review_status,
        args.session_edge_collector_plan,
        args.session_edge_collector_status,
        args.session_edge_intake_schema,
        args.session_edge_intake_status,
        args.session_edge_dashboard,
        args.executable_review_status,
        args.executable_review_queue,
        args.executable_approval_status,
        args.executable_approval_gate,
        args.executable_blocker_status,
        args.executable_blocker_registry,
        args.executable_unlock_status,
        args.executable_unlock_tracker,
        args.executable_dashboard,
        args.executable_operator_review_status,
        args.executable_operator_review,
        args.executable_farming_status,
        args.executable_farming_observatory,
        args.executable_farming_registry,
        args.executable_farming_target_status,
        args.executable_farming_progress,
        args.executable_farming_progress_status,
        args.executable_farming_dashboard,
        args.executable_unlock_pressure,
        args.executable_unlock_pressure_status,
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

    if args.telegram_preview:
        cmd_telegram_preview(kind=args.telegram_preview)

    if args.telegram_delivery_audit:
        cmd_telegram_delivery_audit()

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

    if args.curated_learning_status:
        cmd_curated_learning_status()

    if args.curated_add_source:
        if not (args.source_type and args.title):
            parser.error("--curated-add-source requires --source-type and --title")
        cmd_curated_add_source(source_type=args.source_type, title=args.title)

    if args.curated_learning_digest:
        cmd_curated_learning_digest()

    if args.curated_learning_review:
        cmd_curated_learning_review()

    if args.curated_generate_proposals:
        cmd_curated_generate_proposals()

    if args.watchlist_status:
        cmd_watchlist_status()

    if args.watchlist_add_query:
        if not (args.priority and args.category and args.query):
            parser.error("--watchlist-add-query requires --priority, --category, and --query")
        cmd_watchlist_add_query(priority=args.priority, category=args.category, query=args.query)

    if args.watchlist_summary:
        cmd_watchlist_summary()

    if args.watchlist_noise_status:
        cmd_watchlist_noise_status()

    if args.discovery_provider_status:
        cmd_discovery_provider_status()

    if args.watchlist_discover_mock:
        cmd_watchlist_discover_mock(priority=args.priority)

    if args.watchlist_discovery_digest:
        cmd_watchlist_discovery_digest(notify_telegram=args.notify_telegram)

    if args.discovery_bridge_status:
        cmd_discovery_bridge_status()

    if args.discovery_bridge:
        cmd_discovery_bridge(
            create_proposals=args.create_proposals,
            notify_telegram=args.notify_telegram,
        )

    if args.watchlist_discover_github:
        cmd_watchlist_discover_real(provider="GITHUB", priority=args.priority)

    if args.watchlist_discover_rss:
        cmd_watchlist_discover_real(provider="RSS", priority=args.priority)

    if args.watchlist_discover_real:
        if not args.provider:
            parser.error("--watchlist-discover-real requires --provider GITHUB or RSS")
        cmd_watchlist_discover_real(provider=args.provider, priority=args.priority)

    if args.rss_feed_status:
        cmd_rss_feed_status()

    if args.rss_add_feed:
        if not (args.name and args.url and args.category):
            parser.error("--rss-add-feed requires --name, --url, and --category")
        cmd_rss_add_feed(name=args.name, url=args.url, category=args.category)

    if args.rss_discover:
        cmd_rss_discover()

    if args.rss_discovery_digest:
        cmd_rss_discovery_digest()

    if args.rss_feed_candidates:
        cmd_rss_feed_candidates()

    if args.rss_approve_feed:
        if not args.name:
            parser.error("--rss-approve-feed requires --name")
        cmd_rss_approve_feed(name=args.name)

    if args.rss_reject_feed:
        if not (args.name and args.reason):
            parser.error("--rss-reject-feed requires --name and --reason")
        cmd_rss_reject_feed(name=args.name, reason=args.reason)

    # Phase 39 — Scheduled Research Loop
    if args.research_loop_start:
        cmd_research_loop_start(
            telegram=args.notify_telegram,
            cycle_interval=args.cycle_interval,
            watchlist_loop_enabled=not args.disable_watchlist_loop,
            watchlist_loop_provider=args.watchlist_loop_provider,
            watchlist_loop_create_proposals=args.watchlist_loop_create_proposals,
        )

    if args.research_loop_stop:
        cmd_research_loop_stop()

    if args.research_loop_status:
        cmd_research_loop_status()

    if args.research_loop_once:
        cmd_research_loop_once(
            telegram=args.notify_telegram,
            watchlist_loop_enabled=not args.disable_watchlist_loop,
            watchlist_loop_provider=args.watchlist_loop_provider,
            watchlist_loop_create_proposals=args.watchlist_loop_create_proposals,
        )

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
            research_cycle_interval=args.research_cycle_interval,
            disable_research_loop=args.disable_research_loop,
            enable_watchlist_loop=not args.disable_watchlist_loop,
            watchlist_loop_provider=args.watchlist_loop_provider,
            watchlist_loop_create_proposals=args.watchlist_loop_create_proposals,
        )

    # Phase 52 — Novel Synthesis Engine
    if args.novel_synthesis_status:
        cmd_novel_synthesis_status()

    if args.novel_synthesis:
        cmd_novel_synthesis(
            create_frontiers=args.create_frontiers,
            create_proposals=args.create_proposals,
            notify_telegram=args.notify_telegram,
        )

    # Phase 52A — Synthesis Observatory
    if args.synthesis_observatory_status:
        cmd_synthesis_observatory_status()

    if args.synthesis_observatory:
        cmd_synthesis_observatory(notify_telegram=args.notify_telegram)

    # Phase 53B — Graph Visual Taxonomy
    if args.graph_visual_taxonomy_status:
        cmd_graph_visual_taxonomy_status()

    if args.graph_visual_taxonomy:
        cmd_graph_visual_taxonomy()

    # Phase 54 — Real External Ingestion
    if args.real_ingestion_status:
        cmd_real_ingestion_status()

    if args.real_discovery_dry_run:
        cmd_real_ingestion(provider=args.real_provider, dry_run=True)

    if args.real_provider and not args.real_discovery_dry_run and not args.enable_real_discovery:
        cmd_real_ingestion(provider=args.real_provider, dry_run=False)

    if args.enable_real_discovery:
        cmd_real_ingestion(provider=None, dry_run=False)

    # Phase 53A — Semantic Note Refactor + Graph Intelligence
    if args.semantic_note_refactor_status:
        cmd_semantic_note_refactor_status()

    if args.semantic_note_refactor_dry_run:
        cmd_semantic_note_refactor(dry_run=True)

    if args.semantic_note_refactor:
        cmd_semantic_note_refactor(dry_run=False)

    if args.graph_intelligence_status:
        cmd_graph_intelligence_status()

    if args.graph_intelligence:
        cmd_graph_intelligence()

    # Phase 56 - Quant Reasoning Layer
    if args.quant_reasoning_status:
        cmd_quant_reasoning_status()

    if args.quant_reasoning:
        cmd_quant_reasoning(notify_telegram=args.notify_telegram)

    # Phase 58B — Decision Memory CLI
    if args.decision_memory_status:
        cmd_decision_memory_status()

    if args.decision_capture_proposal:
        if not args.title or not args.reason or not args.source_links:
            parser.error(
                "--decision-capture-proposal requires --title, --reason, and at least one --source-link"
            )
        cmd_decision_capture_proposal(
            title=args.title,
            reason=args.reason,
            source_links=args.source_links,
        )

    if args.decision_move:
        if not args.decision_id or not args.decision_state:
            parser.error("--decision-move requires --decision-id and --decision-state")
        cmd_decision_move(
            decision_id=args.decision_id,
            new_state=args.decision_state,
            reason=args.reason or "",
            invalidation_reason=args.invalidation_reason or "",
        )

    if args.decision_operator_summary:
        cmd_decision_operator_summary(notify_telegram=args.notify_telegram)

    # Phase 58C — Decision Memory Graph
    if args.decision_graph_status:
        cmd_decision_graph_status()

    if args.decision_graph:
        cmd_decision_graph(notify_telegram=args.notify_telegram)

    # Phase 58D — Decision Link Enrichment
    if args.decision_link_enrich_status:
        cmd_decision_link_enrich_status()

    if args.decision_link_enrich:
        cmd_decision_link_enrich(notify_telegram=args.notify_telegram)

    # Phase 59A — Research Attention Engine
    if args.attention_status:
        cmd_attention_status()

    if args.attention_summary:
        cmd_attention_summary(notify_telegram=args.notify_telegram)

    # Phase 59C — Memory Decay Engine
    if args.memory_decay_status:
        cmd_memory_decay_status(notify_telegram=args.notify_telegram)

    if args.memory_stale_report:
        cmd_memory_stale_report()

    if args.memory_archive_candidates:
        cmd_memory_archive_candidates()

    if args.memory_pressure:
        cmd_memory_pressure()

    # Phase 59D — Ontology Pressure Monitor
    if args.ontology_pressure:
        cmd_ontology_pressure(notify_telegram=args.notify_telegram)

    if args.entity_capacity:
        cmd_entity_capacity()

    if args.memory_debt:
        cmd_memory_debt()

    if args.growth_pressure:
        cmd_growth_pressure()

    if args.compression_status:
        cmd_compression_status(notify_telegram=args.notify_telegram)

    if args.duplicate_report:
        cmd_duplicate_report()

    if args.graph_repair_status:
        cmd_graph_repair_status(notify_telegram=args.notify_telegram)

    if args.orphan_clusters:
        cmd_orphan_clusters()

    if args.external_dedup_status:
        cmd_external_dedup_status(notify_telegram=args.notify_telegram)

    if args.external_duplicate_report:
        cmd_external_duplicate_report()

    if args.external_compression_review:
        cmd_external_compression_review()

    if args.compression_executor_plan:
        cmd_compression_executor_plan()

    if args.compression_executor_dry_run:
        cmd_compression_executor_dry_run()

    if args.compression_executor_apply:
        cmd_compression_executor_apply(operator_approved=args.operator_approved)

    if args.external_ingestion_repeat_report:
        cmd_external_ingestion_repeat_report()

    if args.governance_notify:
        cmd_governance_notify()

    if args.governance_status:
        cmd_governance_status()

    if args.operator_actions:
        cmd_operator_actions()

    if args.operator_action_status:
        cmd_operator_action_status()

    if args.ingestion_gate_status:
        cmd_ingestion_gate_status()

    if args.blocked_ingestions:
        cmd_blocked_ingestions()

    if args.cooldown_status:
        cmd_cooldown_status()

    # Phase 60C — Discovery Query Cooldown
    if args.cooldown_frontiers:
        cmd_cooldown_frontiers()

    if args.frontier_saturation:
        cmd_frontier_saturation()

    if args.blocked_frontiers:
        cmd_blocked_frontiers()

    if args.cooldown_actions:
        cmd_cooldown_actions()

    if args.bridge_gate_status:
        cmd_bridge_gate_status()

    if args.bridge_gate_dry_run:
        cmd_bridge_gate_dry_run()

    if args.historical_saturation_bootstrap:
        cmd_historical_saturation_bootstrap()

    if args.historical_saturation_status:
        cmd_historical_saturation_status()

    # Phase 60I — Post-Compression Graph Repair
    if args.post_compression_graph_status:
        cmd_post_compression_graph_status()

    if args.decision_orphan_report:
        cmd_decision_orphan_report()

    if args.graph_repair_plan:
        cmd_graph_repair_plan()

    # Phase 60J — Decision Orphan Isolation
    if args.decision_orphan_isolation_plan:
        cmd_decision_orphan_isolation_plan()

    if args.decision_orphan_isolation_dry_run:
        cmd_decision_orphan_isolation_dry_run()

    if args.decision_orphan_isolation_apply:
        cmd_decision_orphan_isolation_apply(operator_approved=args.operator_approved)

    # Phase 61A — Memory Debt Observatory
    if args.memory_debt_status:
        cmd_memory_debt_status()

    if args.memory_hotspots:
        cmd_memory_hotspots()

    if args.memory_archive_plan:
        cmd_memory_archive_plan()

    # Phase 61B — Compression Archive Lifecycle
    if args.compression_archive_status:
        cmd_compression_archive_status()

    if args.compression_archive_plan:
        cmd_compression_archive_plan()

    if args.compression_archive_apply:
        cmd_compression_archive_apply(operator_approved=args.operator_approved)

    # Phase 61C — Secondary Memory Debt Reducer
    if args.secondary_memory_status:
        cmd_secondary_memory_status()

    if args.secondary_memory_plan:
        cmd_secondary_memory_plan()

    if args.secondary_memory_apply:
        cmd_secondary_memory_apply(operator_approved=args.operator_approved)

    # Phase 61D — Manual Memory Review Planner
    if args.manual_memory_review_status:
        cmd_manual_memory_review_status()

    if args.manual_memory_review_plan:
        cmd_manual_memory_review_plan()

    # Phase 62A — Contradiction Memory Layer
    if args.contradiction_status:
        cmd_contradiction_status()

    if args.contradiction_create:
        required = [
            args.claim_a,
            args.claim_b,
            args.source_a,
            args.source_b,
            args.conflict_type,
            args.severity,
        ]
        if not all(required):
            parser.error(
                "--contradiction-create requires --claim-a, --claim-b, "
                "--source-a, --source-b, --conflict-type, and --severity"
            )
        cmd_contradiction_create(
            args.claim_a,
            args.claim_b,
            args.source_a,
            args.source_b,
            args.conflict_type,
            args.severity,
        )

    if args.contradiction_summary:
        cmd_contradiction_summary()

    # Phase 62F — Contradiction Review Decision Workflow
    if args.contradiction_mark_reviewing:
        if not args.contradiction_id:
            parser.error("--contradiction-mark-reviewing requires --contradiction-id")
        cmd_contradiction_transition(args.contradiction_id, "REVIEWING")

    if args.contradiction_mark_resolved:
        if not args.contradiction_id or not args.reason:
            parser.error("--contradiction-mark-resolved requires --contradiction-id and --reason")
        cmd_contradiction_transition(args.contradiction_id, "RESOLVED", reason=args.reason)

    if args.contradiction_mark_invalidated:
        if not args.contradiction_id or not args.reason:
            parser.error("--contradiction-mark-invalidated requires --contradiction-id and --reason")
        cmd_contradiction_transition(args.contradiction_id, "INVALIDATED", reason=args.reason)

    if args.contradiction_mark_archived:
        if not args.contradiction_id or not args.reason:
            parser.error("--contradiction-mark-archived requires --contradiction-id and --reason")
        cmd_contradiction_transition(args.contradiction_id, "ARCHIVED", reason=args.reason)

    # Phase 62C — Contradiction Graph Integration
    if args.contradiction_graph_status:
        cmd_contradiction_graph_status()

    if args.contradiction_links:
        cmd_contradiction_links()

    if args.contradiction_summary_graph:
        cmd_contradiction_summary_graph()

    # Phase 62D — Contradiction Operator Review Queue
    if args.contradiction_review_queue:
        cmd_contradiction_review_queue()

    if args.contradiction_review_status:
        cmd_contradiction_review_status()

    if args.contradiction_review_alert:
        cmd_contradiction_review_alert(notify_telegram=args.notify_telegram)

    # Phase 62G - Contradiction Resolution Decision Notes
    if args.contradiction_resolution_status:
        cmd_contradiction_resolution_status()

    if args.contradiction_resolution_summary:
        cmd_contradiction_resolution_summary()

    # Phase 62I - Contradiction Dashboard Summary
    if args.contradiction_dashboard:
        cmd_contradiction_dashboard(notify_telegram=args.notify_telegram)

    # Phase 63A - Contradiction-Informed Governance Routing
    if args.contradiction_governance_status:
        cmd_contradiction_governance_status()

    if args.contradiction_governance_routing:
        cmd_contradiction_governance_routing()

    if args.contradiction_governance_alert:
        cmd_contradiction_governance_alert(notify_telegram=args.notify_telegram)

    # Phase 63F - Session Edge Evidence Review Plan
    if args.session_edge_review_plan:
        cmd_session_edge_review_plan()

    if args.session_edge_review_status:
        cmd_session_edge_review_status()

    # Phase 63G - Session Edge Evidence Collector Plan
    if args.session_edge_collector_plan:
        cmd_session_edge_collector_plan()

    if args.session_edge_collector_status:
        cmd_session_edge_collector_status()

    # Phase 63H - Session Edge Evidence Intake Schema
    if args.session_edge_intake_schema:
        cmd_session_edge_intake_schema()

    if args.session_edge_intake_status:
        cmd_session_edge_intake_status()

    # Phase 63I - Session Edge Review Dashboard
    if args.session_edge_dashboard:
        cmd_session_edge_dashboard(notify_telegram=args.notify_telegram)

    # Phase 65A - Executable Review Queue
    if args.executable_review_status:
        cmd_executable_review_status()

    if args.executable_review_queue:
        cmd_executable_review_queue()

    # Phase 65B - Executable Approval Gate
    if args.executable_approval_status:
        cmd_executable_approval_status()

    if args.executable_approval_gate:
        cmd_executable_approval_gate()

    # Phase 65C - Executable Blocker Registry
    if args.executable_blocker_status:
        cmd_executable_blocker_status()

    if args.executable_blocker_registry:
        cmd_executable_blocker_registry()

    # Phase 65D - Executable Unlock Tracker
    if args.executable_unlock_status:
        cmd_executable_unlock_status()

    if args.executable_unlock_tracker:
        cmd_executable_unlock_tracker()

    # Phase 65E - Executable Dashboard
    if args.executable_dashboard:
        cmd_executable_dashboard(notify_telegram=args.notify_telegram)

    # Phase 65F - Executable Operator Review Workflow
    if args.executable_operator_review_status:
        cmd_executable_operator_review_status()

    if args.executable_operator_review:
        cmd_executable_operator_review()

    # Phase 66A - Executable Evidence Farming Observatory
    if args.executable_farming_status:
        cmd_executable_farming_status()

    if args.executable_farming_observatory:
        cmd_executable_farming_observatory()

    # Phase 66B - Executable Farming Target Registry
    if args.executable_farming_registry:
        cmd_executable_farming_registry()

    if args.executable_farming_target_status:
        cmd_executable_farming_target_status()

    # Phase 66C - Executable Farming Progress Tracker
    if args.executable_farming_progress:
        cmd_executable_farming_progress()

    if args.executable_farming_progress_status:
        cmd_executable_farming_progress_status()

    # Phase 66D - Executable Farming Dashboard
    if args.executable_farming_dashboard:
        cmd_executable_farming_dashboard(notify_telegram=args.notify_telegram)

    # Phase 66E - Executable Farming Unlock Pressure
    if args.executable_unlock_pressure:
        cmd_executable_unlock_pressure(notify_telegram=args.notify_telegram)

    if args.executable_unlock_pressure_status:
        cmd_executable_unlock_pressure_status()


if __name__ == "__main__":
    main()
