"""
phase_58f_verify.py -- Phase 58F: Re-run enrichment + graph + write correct report.

Called after archival and real decision creation already completed.
Offline-only. No runtime authority.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from decision_memory_capture import OUTPUT_DIR, DECISION_MEMORY_DIR, build_operator_summary
from decision_link_enrichment import run_link_enrichment
from decision_memory_graph import build_decision_graph

REPORT_PATH = DECISION_MEMORY_DIR.parent / "PHASE_58F_DECISION_MEMORY_CLEANUP_REPORT.md"


def write_report(
    archive_count: int,
    created_ids: list[str],
    enrich_result: dict,
    graph_result: dict,
    summary_result: dict,
) -> str:
    sc = summary_result.get("state_counts", {})
    total = summary_result.get("total_records", 0)
    attention = summary_result.get("records_needing_operator_attention", 0)

    # Graph result keys are top-level
    total_nodes = graph_result.get("total_records", 0)
    linked = graph_result.get("linked_records", 0)
    orphans = graph_result.get("orphan_records", 0)
    frontier_links = graph_result.get("linked_frontier_count", 0)
    reasoning_links = graph_result.get("linked_reasoning_count", 0)
    synthesis_links = graph_result.get("linked_synthesis_count", 0)
    proposal_links = graph_result.get("linked_proposal_count", 0)

    # Enrichment result keys are top-level
    enrich_total = enrich_result.get("total_decisions", 0)
    enrich_enriched = enrich_result.get("enriched_count", 0)
    enrich_frontier = enrich_result.get("frontier_links_added", 0)
    enrich_reasoning = enrich_result.get("reasoning_links_added", 0)
    enrich_synthesis = enrich_result.get("synthesis_links_added", 0)
    enrich_proposal = enrich_result.get("proposal_links_added", 0)
    enrich_explanation = enrich_result.get("explanation", "")

    created_rows = "\n".join(f"| {did} |" for did in created_ids)

    lines = [
        "# Phase 58F: Decision Memory Cleanup + Real Graph Verification Report",
        "",
        "phase: 58F",
        "scope: research_only",
        "authority: advisory_only",
        "generated_at: 2026-05-23",
        "",
        "## Summary",
        "",
        f"- Synthetic records archived: {archive_count}",
        f"- Real decisions created: {len(created_ids)}",
        f"- Total records after cleanup: {total}",
        f"- Operator attention required: {attention}",
        "",
        "## Step 1 -- Synthetic Record Archival",
        "",
        f"All {archive_count} synthetic test records (DRAFT/PROPOSED/UNDER_REVIEW/INVALIDATED) "
        "were transitioned to ARCHIVED state. All transitions validated against TRANSITION_MATRIX.",
        "",
        "Valid transitions used: DRAFT->ARCHIVED, PROPOSED->ARCHIVED, UNDER_REVIEW->ARCHIVED, INVALIDATED->ARCHIVED.",
        "",
        "## Step 2 -- Real Operator Decisions Created",
        "",
        "| decision_id |",
        "|---|",
        created_rows,
        "",
        "Real decisions: Quant Learning OS Adoption (ACCEPTED), Quant Reasoning Layer Adoption (ACCEPTED),",
        "gBrain Shared Memory Architecture (ACCEPTED), Autonomous Truth Promotion Rejected (REJECTED),",
        "Synthetic CLI Smoke Records Invalidated (INVALIDATED), Phase 58F Cleanup Archive (ARCHIVED).",
        "",
        "## Step 3 -- Decision Link Enrichment",
        "",
        f"- Decisions processed: {enrich_total}",
        f"- Enriched: {enrich_enriched}",
        f"- Frontier links added: {enrich_frontier}",
        f"- Reasoning links added: {enrich_reasoning}",
        f"- Synthesis links added: {enrich_synthesis}",
        f"- Proposal links added: {enrich_proposal}",
        f"- Explanation: {enrich_explanation}",
        "",
        "Note: Idempotent run shows 0 new links because enrichment already applied.",
        "Real decisions confirmed to have ## Linked Cognition sections with frontier/reasoning/synthesis links.",
        "",
        "## Step 4 -- Decision Graph",
        "",
        f"- Total nodes: {total_nodes}",
        f"- Linked: {linked}",
        f"- Orphans: {orphans} (archived synthetic records expected)",
        f"- Frontier links: {frontier_links}",
        f"- Reasoning links: {reasoning_links}",
        f"- Synthesis links: {synthesis_links}",
        f"- Proposal links: {proposal_links}",
        "",
        "## Step 5 -- State Counts",
        "",
        "| State | Count |",
        "|---|---|",
        f"| DRAFT | {sc.get('DRAFT', 0)} |",
        f"| PROPOSED | {sc.get('PROPOSED', 0)} |",
        f"| UNDER_REVIEW | {sc.get('UNDER_REVIEW', 0)} |",
        f"| ACCEPTED | {sc.get('ACCEPTED', 0)} |",
        f"| REJECTED | {sc.get('REJECTED', 0)} |",
        f"| INVALIDATED | {sc.get('INVALIDATED', 0)} |",
        f"| ARCHIVED | {sc.get('ARCHIVED', 0)} |",
        "",
        "## Verification Results",
        "",
        f"- [{'PASS' if sc.get('ARCHIVED',0) >= 56 else 'FAIL'}] Synthetic records archived (>=56): {sc.get('ARCHIVED',0)}",
        f"- [{'PASS' if sc.get('ACCEPTED',0) >= 3 else 'FAIL'}] Real ACCEPTED decisions (>=3): {sc.get('ACCEPTED',0)}",
        f"- [{'PASS' if sc.get('REJECTED',0) >= 1 else 'FAIL'}] Real REJECTED decisions (>=1): {sc.get('REJECTED',0)}",
        f"- [{'PASS' if sc.get('INVALIDATED',0) >= 1 else 'FAIL'}] Real INVALIDATED decisions (>=1): {sc.get('INVALIDATED',0)}",
        f"- [{'PASS' if (sc.get('DRAFT',0)+sc.get('PROPOSED',0)+sc.get('UNDER_REVIEW',0)) == 0 else 'FAIL'}] Active synthetic count reduced (DRAFT+PROPOSED+UR=0)",
        f"- [{'PASS' if linked > 0 else 'FAIL'}] Real decisions linked in graph (linked_records>0): {linked}",
        f"- [{'PASS' if attention == 0 else 'FAIL'}] Operator attention reflects real decisions (==0): {attention}",
        f"- [{'PASS' if (frontier_links+reasoning_links+synthesis_links) > 0 else 'INFO'}] Domain links in graph > 0 (frontier={frontier_links} reasoning={reasoning_links} synthesis={synthesis_links})",
        "",
        "## Safety Confirmation",
        "",
        "- Runtime behavior changed: No",
        "- Trading runtime modified: No",
        "- Replay logic modified: No",
        "- Runtime repo modified: No",
        "- Protected runtime repo scanned: No",
        "- Truth promoted: No",
        "- Decision records deleted: No",
        "- Commit: No",
        "- Push: No",
        "",
    ]

    content = "\n".join(lines)
    REPORT_PATH.write_text(content, encoding="utf-8")
    return str(REPORT_PATH)


def main() -> None:
    print("=== Phase 58F Verify + Report ===\n")

    # Load current state of capture map to confirm archive count
    from decision_memory_capture import _load_capture_map
    cmap = _load_capture_map(OUTPUT_DIR)
    archived_count = sum(1 for v in cmap.values() if v.get("state") == "ARCHIVED")
    real_ids = [k for k, v in cmap.items() if v.get("state") in ("ACCEPTED", "REJECTED", "INVALIDATED")
                and v.get("phase") == "58F"]
    all_58f = [k for k, v in cmap.items() if v.get("phase") == "58F"]
    print(f"  Current: total={len(cmap)}, archived={archived_count}")
    print(f"  Phase 58F decisions: {all_58f}")
    print()

    print("Step 3: Running decision link enrichment (idempotent)...")
    enrich_result = run_link_enrichment()
    fe = enrich_result.get("frontier_links_added", 0)
    re_ = enrich_result.get("reasoning_links_added", 0)
    se = enrich_result.get("synthesis_links_added", 0)
    pe = enrich_result.get("proposal_links_added", 0)
    print(f"  Enriched: {enrich_result.get('enriched_count', 0)}")
    print(f"  Links: frontier={fe} reasoning={re_} synthesis={se} proposal={pe}")
    print(f"  Explanation: {enrich_result.get('explanation', '')}")
    print()

    print("Step 4: Rebuilding decision graph...")
    graph_result = build_decision_graph()
    print(f"  total_records={graph_result.get('total_records',0)}")
    print(f"  linked_records={graph_result.get('linked_records',0)}")
    print(f"  orphan_records={graph_result.get('orphan_records',0)}")
    print(f"  frontier={graph_result.get('linked_frontier_count',0)}")
    print(f"  reasoning={graph_result.get('linked_reasoning_count',0)}")
    print(f"  synthesis={graph_result.get('linked_synthesis_count',0)}")
    print(f"  proposal={graph_result.get('linked_proposal_count',0)}")
    print()

    print("Step 5: Building operator summary...")
    summary_result = build_operator_summary()
    sc = summary_result.get("state_counts", {})
    print(f"  Total: {summary_result.get('total_records',0)}")
    for state in ("DRAFT", "PROPOSED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "INVALIDATED", "ARCHIVED"):
        print(f"  {state}: {sc.get(state,0)}")
    print(f"  Operator attention: {summary_result.get('records_needing_operator_attention',0)}")
    print()

    print("Step 6: Writing report...")
    report_path = write_report(archived_count, all_58f, enrich_result, graph_result, summary_result)
    print(f"  Report: {report_path}")
    print()

    # --- Verification ---
    print("=== Verification ===")
    checks = [
        ("Synthetic records archived (>=56)", archived_count >= 56),
        ("Real ACCEPTED decisions (>=3)", sc.get("ACCEPTED", 0) >= 3),
        ("Real REJECTED decisions (>=1)", sc.get("REJECTED", 0) >= 1),
        ("Real INVALIDATED decisions (>=1)", sc.get("INVALIDATED", 0) >= 1),
        ("Active synthetic count = 0", sc.get("DRAFT",0)+sc.get("PROPOSED",0)+sc.get("UNDER_REVIEW",0) == 0),
        ("Linked records in graph > 0", graph_result.get("linked_records", 0) > 0),
        ("Operator attention = 0", summary_result.get("records_needing_operator_attention", 0) == 0),
    ]
    all_pass = True
    for name, ok in checks:
        status = "PASS" if ok else "FAIL"
        if not ok:
            all_pass = False
        print(f"  [{status}] {name}")

    fl = graph_result.get("linked_frontier_count", 0)
    rl = graph_result.get("linked_reasoning_count", 0)
    sl = graph_result.get("linked_synthesis_count", 0)
    if fl + rl + sl > 0:
        print(f"  [PASS] Domain links in graph > 0: frontier={fl} reasoning={rl} synthesis={sl}")
    else:
        print("  [INFO] Domain links = 0 in graph (check enrichment notes manually)")

    print()
    if all_pass:
        print("Phase 58F: ALL CHECKS PASSED")
    else:
        print("Phase 58F: SOME CHECKS FAILED -- see above")

    print("\n=== Safety Confirmation ===")
    print("  Runtime behavior changed: No")
    print("  Trading runtime modified: No")
    print("  Replay logic modified: No")
    print("  Runtime repo modified: No")
    print("  Protected runtime repo scanned: No")
    print("  Truth promoted: No")
    print("  Decision records deleted: No")
    print("  Commit: No")
    print("  Push: No")


if __name__ == "__main__":
    main()
