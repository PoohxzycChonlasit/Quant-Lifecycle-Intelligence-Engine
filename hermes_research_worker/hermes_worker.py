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


if __name__ == "__main__":
    main()
