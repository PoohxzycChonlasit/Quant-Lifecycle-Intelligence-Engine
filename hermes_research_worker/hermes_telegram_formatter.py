"""Beautiful Telegram formatter and anti-spam helpers for Hermes.

Formatting only. This module does not send Telegram messages, browse, execute
replay, mutate trading runtime code, or expose secrets.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

from hermes_paths import HERMES


TELEGRAM_OUTPUT_DIR = HERMES / "outputs" / "telegram"
SUMMARY_MARKER = TELEGRAM_OUTPUT_DIR / "sent_summary_markers.json"
DEFAULT_RATE_LIMIT_SECONDS = 900
SEPARATOR = "━━━━━━━━━━━━━━━━"
AUTHORITY_FOOTER = "🛡️ Authority\nAdvisory only · No trading · No replay execution"


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def _hash_message(message: str) -> str:
    return hashlib.sha256(message.encode("utf-8")).hexdigest()[:16]


def _text(value: object, default: str = "None") -> str:
    if value is None:
        return default
    text = str(value).strip()
    return text if text else default


def _short(value: object, limit: int = 96) -> str:
    text = " ".join(_text(value).split())
    if len(text) <= limit:
        return text
    return text[: max(0, limit - 1)].rstrip() + "…"


def _count(value: object) -> int:
    return len(value) if isinstance(value, list) else 0


def _highest_task_id(task: object) -> str:
    if task is None:
        return "NONE"
    if isinstance(task, dict):
        return _text(task.get("task_id"), "NONE")
    return _text(getattr(task, "task_id", None), "NONE")


def _highest_task_title(task: object) -> str:
    if task is None:
        return ""
    if isinstance(task, dict):
        return _text(task.get("title"), "")
    return _text(getattr(task, "title", None), "")


def _lines(*parts: str) -> str:
    return "\n".join(part.rstrip() for part in parts if part is not None).strip()


_join = _lines  # alias used by Phase 59C+ format functions


def ensure_utf8_stdout() -> None:
    try:
        if getattr(sys.stdout, "encoding", "").lower() != "utf-8":
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def format_research_brief(research: dict[str, Any], task: dict[str, Any]) -> str:
    blockers = _count(research.get("active_blockers"))
    next_actions = research.get("next_best_actions") or []
    focus = next_actions[0] if next_actions else task.get("next_operator_action", "Review governed research state.")
    highest = task.get("highest_utility_task")
    highest_id = _highest_task_id(highest)
    highest_title = _highest_task_title(highest)
    highest_line = highest_id if not highest_title else f"{highest_id} · {_short(highest_title, 54)}"
    return _lines(
        "🧠 Hermes Research Brief",
        SEPARATOR,
        "📍 Phase",
        _short(research.get("phase", "Unknown research phase"), 96),
        "📊 State",
        f"• Maturity: {_text(research.get('maturity_score'), 'UNKNOWN')}",
        f"• Weak signals: {_text(research.get('weak_signal_count'), 'UNKNOWN')}",
        f"• Facts: {_text(research.get('fact_count'), 'UNKNOWN')}",
        f"• Blockers: {blockers}",
        "🔥 Focus",
        _short(focus, 120),
        "",
        "📌 Task Frontier",
        f"• Ready: {_count(task.get('ready_tasks'))}",
        f"• Blocked: {_count(task.get('blocked_tasks'))}",
        f"• Highest utility: {_short(highest_line, 86)}",
        AUTHORITY_FOOTER,
    )


def format_research_state_card(research: dict[str, Any]) -> str:
    return format_research_brief(research, {})


def format_task_frontier_card(task: dict[str, Any]) -> str:
    return format_research_brief({}, task)


def format_daily_digest_card(data: dict[str, Any]) -> str:
    watchlist = data.get("watchlist_discovery") or {}
    watchlist_section = ""
    if watchlist:
        watchlist_section = _lines(
            "",
            "🌐 Watchlist Discovery",
            f"• Provider: {_text(watchlist.get('provider'), 'MOCK')}",
            f"• Candidates: {_text(watchlist.get('candidates'), '0')}",
            f"• Bridged: {_text(watchlist.get('bridged'), '0')}",
            f"• Proposals: {_text(watchlist.get('proposals'), '0')}",
        )
    return _lines(
        "🧠 Hermes Daily Cognition Digest",
        SEPARATOR,
        "📊 State",
        f"• Proposals: {_text(data.get('proposals_count'), '0')}",
        f"• External signals: {_text(data.get('external_queued'), '0')}",
        f"• Contradictions: {_text(data.get('contradiction_count'), '0')}",
        f"• Frontiers: {_text(data.get('frontier_count'), '0')}",
        "",
        "🔥 Focus",
        _short(data.get("top_frontier") or "No top frontier loaded", 96),
        "",
        "📌 Operator Action",
        _short(data.get("operator_next_action") or "Review cognition state.", 120),
        watchlist_section,
        "",
        AUTHORITY_FOOTER,
    )


def format_proposal_cards(proposals: list[dict[str, Any]]) -> str:
    if not proposals:
        return _lines(
            "🧠 Hermes Proposal Brief",
            SEPARATOR,
            "📍 Emergent Proposal",
            "No new weak-signal proposals pending review.",
            "",
            AUTHORITY_FOOTER,
        )
    visible = proposals[:5]
    more = max(0, len(proposals) - len(visible))
    lines = [
        "🧠 Hermes Proposal Brief",
        SEPARATOR,
        "📍 Emergent Proposal",
        f"{len(proposals)} weak-signal proposal{'s' if len(proposals) != 1 else ''}",
        "",
    ]
    for index, proposal in enumerate(visible, start=1):
        title = _short(proposal.get("title") or proposal.get("proposal_id") or f"Proposal {index}", 78)
        confidence = _text(proposal.get("confidence"), "weak_signal")
        why = proposal.get("why_it_matters") or proposal.get("suggested_next_review") or "Operator review required."
        lines.extend([
            f"• {title}",
            f"  Confidence: {confidence}",
            f"  Action: {_short(why, 88)}",
        ])
    if more:
        lines.append(f"• {more} more pending review")
    lines.extend(["", AUTHORITY_FOOTER])
    return "\n".join(lines).strip()


def format_external_bridge_card(payload: dict[str, Any]) -> str:
    bridges = payload.get("bridge_syntheses", [])
    visible = bridges[:5] if isinstance(bridges, list) else []
    lines = [
        "🌉 Hermes External Bridge Brief",
        SEPARATOR,
        "📍 External Bridge",
        f"{payload.get('bridge_count', len(visible))} weak-signal bridge{'s' if payload.get('bridge_count', len(visible)) != 1 else ''}",
        "",
    ]
    if not visible:
        lines.append("• No external bridge syntheses pending review.")
    for item in visible:
        frontiers = item.get("matched_frontiers", []) if isinstance(item, dict) else []
        entities = item.get("matched_internal_entities", []) if isinstance(item, dict) else []
        lines.extend([
            f"• {_short(item.get('title', 'External bridge'), 78)}",
            f"  Frontiers: {_short(', '.join(frontiers[:2]) or 'none', 88)}",
            f"  Entities: {_short(', '.join(entities[:2]) or 'none', 88)}",
        ])
    lines.extend(["", "📌 Operator review required\nNo truth promotion without review.", "", AUTHORITY_FOOTER])
    return "\n".join(lines).strip()


def format_novel_synthesis_card(result: dict[str, Any]) -> str:
    """Intelligent novel synthesis Telegram card — replaces raw counts with readable summary."""
    total_sources = result.get("total_sources_merged", 0)
    frontier_count = result.get("frontier_count", 0)
    proposal_count = result.get("proposal_count", 0)
    top_syntheses = result.get("top_syntheses", []) or []

    # Collect top themes across all syntheses
    all_themes: list[str] = []
    for synth in top_syntheses[:5]:
        for t in synth.get("shared_themes", [])[:3]:
            label = t.replace("_", " ").title()
            if label not in all_themes:
                all_themes.append(label)

    # Build top frontier label from first synthesis hypothesis
    top_frontier_line = ""
    if top_syntheses:
        hyp = top_syntheses[0].get("hypothesis", "")
        if "->" in hyp:
            top_frontier_line = hyp.split("->")[-1].strip()[:72]
        elif top_syntheses[0].get("shared_themes"):
            top_frontier_line = " + ".join(top_syntheses[0]["shared_themes"][:3]).replace("_", " ").title()

    source_types = result.get("source_types_merged", []) or []
    if not source_types and top_syntheses:
        for synth in top_syntheses[:3]:
            source_types.extend(synth.get("source_types", []))
    source_types = list(dict.fromkeys(source_types))

    lines = [
        "🧠 Novel Synthesis",
        SEPARATOR,
    ]

    if total_sources > 0:
        type_str = ", ".join(source_types[:4]) if source_types else "multiple source types"
        lines += [
            f"Merged {total_sources} cognition source{'s' if total_sources != 1 else ''}",
            f"across {type_str}.",
        ]
    else:
        lines.append("No new synthesis candidates this cycle.")

    if all_themes:
        lines += ["", "Top themes:"]
        for theme in all_themes[:4]:
            lines.append(f"• {theme}")

    if top_frontier_line:
        lines += ["", f"New frontier: {_short(top_frontier_line, 72)}"]

    # Why it matters: relate to lifecycle/replay domain
    if total_sources > 0:
        lines += [
            "",
            "Why it matters:",
            _short(
                "These convergent themes may explain recurring lifecycle timing gaps, "
                "replay starvation pressure, or observability blind spots. "
                "Operator review required before any action.",
                200,
            ),
        ]

    if frontier_count > 0:
        lines += ["", f"Emergent frontiers created: {frontier_count}"]
    if proposal_count > 0:
        lines += [f"Proposals created: {proposal_count}"]

    lines += [
        "",
        "📌 Operator action:",
        "Review the top synthesis frontier before promoting anything.",
        "",
        "Advisory only · Unverified · No trading · No replay execution",
    ]
    return "\n".join(lines).strip()


def format_discovery_bridge_intelligence_card(result: dict[str, Any]) -> str:
    """Intelligent discovery bridge Telegram card with frontier coverage summary."""
    candidates_bridged = result.get("candidates_bridged", 0)
    proposals_created = result.get("proposals_created_count", 0)
    syntheses = result.get("bridge_syntheses", []) or []

    # Extract real FRONTIER_* references from bridges
    frontier_hits: dict[str, int] = {}
    top_bridges: list[dict[str, Any]] = []
    for bridge in syntheses[:10]:
        if not isinstance(bridge, dict):
            continue
        title = _text(bridge.get("title", "External bridge"))
        priority = _text(bridge.get("priority", "P2"))
        provider = _text(bridge.get("discovery_provider", "MOCK"))
        frontiers = bridge.get("matched_frontiers", []) or []
        real_frontiers = [
            f for f in (frontiers if isinstance(frontiers, list) else [])
            if isinstance(f, str) and f.startswith("FRONTIER_") and "_BRIDGE_" not in f
        ]
        for f in real_frontiers:
            frontier_hits[f] = frontier_hits.get(f, 0) + 1
        if len(top_bridges) < 4:
            top_bridges.append({
                "title": title,
                "priority": priority,
                "provider": provider,
                "frontier": real_frontiers[0] if real_frontiers else "none",
            })

    lines = [
        "🌉 Discovery Bridge",
        SEPARATOR,
    ]

    if candidates_bridged:
        lines += [
            f"Bridged {candidates_bridged} discovery candidate{'s' if candidates_bridged != 1 else ''} "
            "to internal cognition frontiers.",
        ]
    else:
        lines.append("No new discovery bridges this cycle.")

    if top_bridges:
        lines += ["", "Top bridges:"]
        for b in top_bridges:
            frontier_label = b["frontier"].replace("FRONTIER_", "").replace("_", " ").title()
            lines.append(f"• {_short(b['title'], 56)} → {frontier_label}")
            lines.append(f"  Priority: {b['priority']} | Provider: {b['provider']}")

    if frontier_hits:
        lines += ["", "Frontier coverage:"]
        for frontier, count in sorted(frontier_hits.items(), key=lambda x: -x[1])[:4]:
            label = frontier.replace("FRONTIER_", "").replace("_", " ").title()
            lines.append(f"• {label} ({count} bridge{'s' if count != 1 else ''})")

    if proposals_created:
        lines += ["", f"Proposals created: {proposals_created}"]

    lines += [
        "",
        "📌 Operator action:",
        "Review top-priority bridges. Source validation required before promoting.",
        "",
        "Advisory only · No trading · No replay execution",
    ]
    return "\n".join(lines).strip()


def format_attention_queue_card(queue_data: dict[str, Any]) -> str:
    """Intelligent attention queue Telegram card."""
    items = queue_data.get("attention_queue", []) or []
    top_n = items[:5]
    total = len(items)
    lines = [
        "🎯 Attention Queue",
        SEPARATOR,
        f"{total} item{'s' if total != 1 else ''} awaiting review.",
        "",
    ]
    if top_n:
        lines.append("Top items:")
        for item in top_n:
            if not isinstance(item, dict):
                continue
            title = _short(item.get("title", "Unknown item"), 68)
            score = item.get("score", item.get("priority_score", "?"))
            lines.append(f"• {title}")
            lines.append(f"  Score: {score}")
    else:
        lines.append("• No items in attention queue.")
    lines += [
        "",
        "📌 Review highest-score items first.",
        "",
        AUTHORITY_FOOTER,
    ]
    return "\n".join(lines).strip()


def anti_spam_decision(
    kind: str,
    message: str,
    *,
    marker_path: Path = SUMMARY_MARKER,
    now: float | None = None,
    rate_limit_seconds: int = DEFAULT_RATE_LIMIT_SECONDS,
) -> dict[str, Any]:
    now_value = float(time.time() if now is None else now)
    marker = _read_json(marker_path)
    sent = marker.get("sent", {}) if isinstance(marker.get("sent"), dict) else {}
    previous = sent.get(kind, {}) if isinstance(sent.get(kind), dict) else {}
    message_hash = _hash_message(message)
    previous_hash = previous.get("message_hash")
    previous_at = float(previous.get("sent_at_epoch", 0) or 0)

    if previous_hash == message_hash:
        status = "SUPPRESSED_DUPLICATE"
        should_send = False
    elif previous_at and now_value - previous_at < rate_limit_seconds:
        status = "SUPPRESSED_RATE_LIMIT"
        should_send = False
    else:
        status = "SEND_ALLOWED"
        should_send = True

    if should_send:
        sent[kind] = {
            "message_hash": message_hash,
            "sent_at_epoch": now_value,
            "sent_at": _now_iso(),
        }
        _write_json(marker_path, {
            "updated_at": _now_iso(),
            "sent": sent,
            "message_bodies_stored": False,
            "secrets_printed": False,
        })

    return {
        "kind": kind,
        "status": status,
        "should_send": should_send,
        "message_hash": message_hash,
        "marker_path": str(marker_path),
        "secrets_printed": False,
    }


def format_decision_graph_card(result: dict[str, Any]) -> str:
    """Human-readable Telegram card for Phase 58C decision memory graph."""
    state_counts = result.get("state_counts", {}) if isinstance(result.get("state_counts"), dict) else {}
    needs_attention = int(result.get("needs_operator_attention", 0) or 0)
    top_frontier = _text(result.get("top_linked_frontier") or "", "")
    top_frontier_line = f"[[{top_frontier}]]" if top_frontier else "None found"

    operator_action = (
        "Review UNDER_REVIEW decisions before promoting new synthesis."
        if needs_attention > 0
        else "No decisions currently need review."
    )

    return _lines(
        "🧠 Decision Memory Graph",
        SEPARATOR,
        f"Records: {result.get('total_records', 0)}",
        f"Linked frontiers: {result.get('linked_frontier_count', 0)}",
        f"Linked reasoning chains: {result.get('linked_reasoning_count', 0)}",
        f"Accepted: {state_counts.get('ACCEPTED', 0)}",
        f"Rejected: {state_counts.get('REJECTED', 0)}",
        f"Invalidated: {state_counts.get('INVALIDATED', 0)}",
        f"Needs review: {needs_attention}",
        "",
        "Top linked frontier:",
        top_frontier_line,
        "",
        "Operator action:",
        _short(operator_action, 120),
        "",
        AUTHORITY_FOOTER,
    )


def format_contradiction_review_card(result: dict[str, Any]) -> str:
    """Concise Telegram card for the top-priority OPEN contradiction."""
    top = result.get("top_priority_contradiction", {})
    if not isinstance(top, dict) or not top:
        return _lines(
            "Contradiction Review Alert",
            SEPARATOR,
            "Queue: 0",
            "Top contradiction: None",
            "",
            "Operator action:",
            "No OPEN contradictions currently require review.",
            "",
            "Safety: Advisory only. No truth promotion. No auto-resolution.",
            AUTHORITY_FOOTER,
        )

    reasons = top.get("priority_reasons", [])
    if isinstance(reasons, list):
        reason_text = ", ".join(str(r) for r in reasons[:5])
    else:
        reason_text = _text(reasons, "")
    evidence_count = int(top.get("evidence_doc_count", 0) or 0)
    linked_count = int(top.get("graph_link_count", 0) or 0)

    return _lines(
        "Contradiction Review Alert",
        SEPARATOR,
        f"Top: {top.get('contradiction_id', 'NONE')}",
        f"Severity: {top.get('severity', 'UNKNOWN')}",
        f"Conflict: {top.get('conflict_type', 'UNKNOWN')}",
        f"Linked evidence count: {linked_count}",
        f"Evidence docs: {evidence_count}",
        "",
        "Priority reasons:",
        _short(reason_text, 180),
        "",
        "Claims:",
        _short(top.get("claim_a", ""), 110),
        _short(top.get("claim_b", ""), 110),
        "",
        "Operator action:",
        _short(top.get("operator_action") or "Review evidence manually; do not resolve automatically.", 140),
        "",
        "Safety: Advisory only. No truth promotion. No auto-resolution. No runtime/replay/trading.",
        AUTHORITY_FOOTER,
    )


def format_contradiction_dashboard_card(result: dict[str, Any]) -> str:
    """Compact Telegram card for contradiction dashboard status."""
    states = result.get("state_counts", {}) if isinstance(result.get("state_counts"), dict) else {}
    severities = result.get("severity_counts", {}) if isinstance(result.get("severity_counts"), dict) else {}
    top = result.get("top_priority_open_contradiction", {})
    top_id = top.get("contradiction_id", "NONE") if isinstance(top, dict) and top else "NONE"
    severity_text = ", ".join(
        f"{key}:{value}" for key, value in sorted(severities.items()) if int(value or 0) > 0
    ) or "None"

    return _lines(
        "Contradiction Dashboard",
        SEPARATOR,
        f"Total: {result.get('total_contradictions', 0)}",
        f"Open: {states.get('OPEN', result.get('open', 0))}",
        f"Reviewing: {states.get('REVIEWING', result.get('reviewing', 0))}",
        f"Resolved: {states.get('RESOLVED', result.get('resolved', 0))}",
        f"Invalidated: {states.get('INVALIDATED', result.get('invalidated', 0))}",
        f"Archived: {states.get('ARCHIVED', result.get('archived', 0))}",
        f"Severity: {severity_text}",
        "",
        f"Queue: {result.get('queue_count', 0)}",
        f"Top: {top_id}",
        f"Resolution notes: {result.get('resolution_note_count', 0)}",
        "",
        f"Frontier links: {result.get('frontier_links', 0)}",
        f"Decision links: {result.get('decision_links', 0)}",
        f"Evidence links: {result.get('evidence_links', 0)}",
        "",
        "Operator action:",
        _short(result.get("operator_action") or "Review contradictions manually.", 140),
        "",
        "Safety: Advisory only. No truth promotion. No auto-resolution. No runtime/replay/trading.",
        AUTHORITY_FOOTER,
    )


def format_contradiction_governance_card(result: dict[str, Any]) -> str:
    """Telegram/operator card for contradiction-informed governance routing."""
    runtime_blockers = result.get("runtime_promotion_blockers", []) or []
    truth_blockers = result.get("truth_promotion_blockers", []) or []
    if truth_blockers:
        blocker = str(truth_blockers[0])
        blocker_type = "GOVERNANCE"
    elif runtime_blockers:
        blocker = str(runtime_blockers[0])
        blocker_type = "EXECUTABILITY"
    else:
        blocker = "NONE"
        blocker_type = "NONE"

    runtime_blocked = "YES" if result.get("runtime_promotion_blocked") else "NO"
    truth_blocked = "YES" if result.get("truth_promotion_blocked") else "NO"

    return _lines(
        f"Governance Pressure: {result.get('governance_pressure', 'UNKNOWN')}",
        SEPARATOR,
        f"Unresolved: {result.get('unresolved_count', 0)}",
        f"Resolved: {result.get('resolved_count', 0)}",
        f"Runtime Promotion Blocked: {runtime_blocked}",
        f"Truth Promotion Blocked: {truth_blocked}",
        f"Blocker: {blocker}",
        f"Type: {blocker_type}",
        "",
        "Action:",
        _short(result.get("operator_action") or "operator review required", 160),
        "",
        "Safety: Advisory only. No truth promotion. No auto-resolution. No runtime/replay/trading.",
        AUTHORITY_FOOTER,
    )


def format_session_edge_dashboard_card(result: dict[str, Any]) -> str:
    """Compact Telegram card for SESSION_EDGE review dashboard."""
    resolution = "YES" if result.get("resolution_allowed") else "NO"
    return _lines(
        "Session Edge Dashboard",
        SEPARATOR,
        f"State: {result.get('contradiction_state', 'UNKNOWN')}",
        f"Review status: {result.get('review_status', 'UNKNOWN')}",
        f"Evidence requirements: {result.get('evidence_requirement_count', 0)}",
        f"Collector metrics: {result.get('collector_metric_count', 0)}",
        f"Intake fields: {result.get('intake_field_count', 0)}",
        f"Resolution allowed: {resolution}",
        f"Governance pressure: {result.get('governance_pressure', 'UNKNOWN')}",
        "",
        "Next action:",
        _short(result.get("recommended_next_action") or "collect_session_edge_evidence", 140),
        "",
        "Safety: Dashboard only. No truth promotion. No replay execution. No runtime/trading.",
        AUTHORITY_FOOTER,
    )


def format_decision_memory_card(status: dict[str, Any]) -> str:
    """Human-readable Telegram card for Phase 58A/B decision memory operator summary."""
    state_counts = status.get("state_counts", {}) if isinstance(status.get("state_counts"), dict) else {}
    pending = int(status.get("records_needing_operator_attention", 0) or 0)
    total = int(status.get("total_records", 0) or 0)
    next_action = _short(status.get("next_operator_action") or "No records require attention.", 120)

    state_lines: list[str] = []
    for state in ("DRAFT", "PROPOSED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "INVALIDATED", "ARCHIVED"):
        count = int(state_counts.get(state, 0) or 0)
        if count > 0:
            state_lines.append(f"• {state}: {count}")

    state_block = "\n".join(state_lines) if state_lines else "• No records captured yet"
    attention_marker = "⚠️" if pending > 0 else "✅"

    return _lines(
        "🗂 Decision Memory Status",
        SEPARATOR,
        f"📊 Total Records: {total}",
        "",
        "📋 State Breakdown",
        state_block,
        "",
        f"{attention_marker} Needs Operator Attention: {pending}",
        "",
        "📌 Next Action",
        next_action,
        "",
        AUTHORITY_FOOTER,
    )


def format_link_enrichment_card(result: dict[str, Any]) -> str:
    """Human-readable Telegram card for Phase 58D decision link enrichment."""
    enriched = int(result.get("enriched_count", 0) or 0)
    total = int(result.get("total_decisions", 0) or 0)
    links_total = int(result.get("links_added_total", 0) or 0)
    orphans_before = int(result.get("orphans_before", 0) or 0)
    orphans_after = int(result.get("orphans_after", 0) or 0)
    orphans_reduced = int(result.get("orphans_reduced", 0) or 0)
    frontier_added = int(result.get("frontier_links_added", 0) or 0)
    reasoning_added = int(result.get("reasoning_links_added", 0) or 0)
    synthesis_added = int(result.get("synthesis_links_added", 0) or 0)
    proposal_added = int(result.get("proposal_links_added", 0) or 0)
    explanation = _short(result.get("explanation") or "", 160)

    status_marker = "✅" if links_total > 0 else "ℹ️"

    return _lines(
        "🔗 Decision Link Enrichment",
        SEPARATOR,
        f"📊 Decisions processed: {total}",
        f"✏️ Enriched: {enriched}",
        f"🔗 Total links added: {links_total}",
        "",
        "📌 Link breakdown:",
        f"• Frontiers: {frontier_added}",
        f"• Reasoning: {reasoning_added}",
        f"• Synthesis: {synthesis_added}",
        f"• Proposals: {proposal_added}",
        "",
        f"🧭 Orphans: {orphans_before} -> {orphans_after} (reduced: {orphans_reduced})",
        "",
        f"{status_marker} {explanation}",
        "",
        AUTHORITY_FOOTER,
    )


def format_attention_status_card(result: dict[str, Any]) -> str:
    """Human-readable Telegram card for Phase 59A Research Attention Engine."""
    health = result.get("overall_health", "UNKNOWN")
    pressure = result.get("pressure", {})
    operator = result.get("operator", {})
    budget = result.get("budget", {})
    generated_at = result.get("generated_at", "")[:10]

    health_marker = {"OK": "✅", "WARNING": "⚠️", "CRITICAL": "🔴"}.get(health, "ℹ️")
    tier_counts = budget.get("tier_folder_counts", {})

    return _lines(
        "🧠 Research Attention Engine",
        SEPARATOR,
        f"{health_marker} Overall health: {health}",
        f"📅 Generated: {generated_at}",
        "",
        "📊 Pressure Metrics:",
        f"• Memory: {pressure.get('total_notes', 0)} notes "
        f"[{pressure.get('memory_pressure_label', 'OK')}]",
        f"• Frontiers: {pressure.get('frontier_count', 0)} active "
        f"[{pressure.get('frontier_pressure_label', 'OK')}]",
        f"• Contradictions: {pressure.get('contradiction_count', 0)} open "
        f"[{pressure.get('contradiction_load_label', 'OK')}]",
        f"• Stale memory: {pressure.get('stale_memory_pct', 0)}% "
        f"[{pressure.get('stale_memory_label', 'OK')}]",
        "",
        "👤 Operator Load:",
        f"• Decisions awaiting review: {operator.get('operator_load', 0)} "
        f"[{operator.get('operator_load_label', 'OK')}]",
        f"  (proposed={operator.get('proposed_count', 0)} "
        f"under_review={operator.get('under_review_count', 0)})",
        "",
        "🎯 Attention Budget:",
        f"• Active+Hot folders: {budget.get('active_folders', 0)} / "
        f"{result.get('thresholds', {}).get('max_hot_folders', 15)}",
        f"• Budget remaining: {budget.get('active_budget_remaining', 0)} slots "
        f"[{budget.get('budget_label', 'OK')}]",
        "",
        "📂 Tier Distribution:",
        f"• ACTIVE={tier_counts.get('ACTIVE', 0)} "
        f"HOT={tier_counts.get('HOT', 0)} "
        f"WARM={tier_counts.get('WARM', 0)} "
        f"COLD={tier_counts.get('COLD', 0)} "
        f"ARCHIVED={tier_counts.get('ARCHIVED', 0)}",
        "",
        AUTHORITY_FOOTER,
    )


def format_memory_decay_card(result: dict[str, Any]) -> str:
    """Format memory decay status as a Telegram card."""
    if result.get("status") == "NOT_RUN":
        return _join(
            f"{SEPARATOR}",
            "MEMORY DECAY STATUS",
            SEPARATOR,
            "Status: NOT_RUN",
            "Run --memory-decay-status to generate.",
            "",
            AUTHORITY_FOOTER,
        )
    if result.get("status") == "ERROR":
        return _join(
            f"{SEPARATOR}",
            "MEMORY DECAY STATUS",
            SEPARATOR,
            "Status: ERROR",
            result.get("message", ""),
            "",
            AUTHORITY_FOOTER,
        )

    health = result.get("overall_health", "UNKNOWN")
    ts = result.get("generated_at", "")[:19].replace("T", " ")
    state_counts = result.get("state_counts", {})
    total = result.get("total_scored_notes", 0)
    stale_pct = result.get("stale_pct", 0.0)
    archive_count = result.get("archive_candidate_count", 0)
    avg_score = result.get("avg_decay_score", 0.0)

    return _join(
        f"{SEPARATOR}",
        f"MEMORY DECAY STATUS — {health}",
        SEPARATOR,
        f"Generated: {ts}",
        f"Scored notes: {total}  Avg score: {avg_score:.1f}",
        "",
        "State distribution:",
        f"  ACTIVE={state_counts.get('ACTIVE', 0)}  "
        f"COOLING={state_counts.get('COOLING', 0)}  "
        f"STALE={state_counts.get('STALE', 0)}  "
        f"ARCHIVED={state_counts.get('ARCHIVED', 0)}",
        "",
        f"Stale: {stale_pct:.1f}%  Archive candidates: {archive_count}",
        "",
        AUTHORITY_FOOTER,
    )


def format_ontology_pressure_card(result: dict[str, Any]) -> str:
    """Format ontology pressure status as a Telegram card."""
    if result.get("status") == "NOT_RUN":
        return _join(
            f"{SEPARATOR}",
            "ONTOLOGY PRESSURE STATUS",
            SEPARATOR,
            "Status: NOT_RUN",
            "Run --ontology-pressure to generate.",
            "",
            AUTHORITY_FOOTER,
        )
    if result.get("status") == "ERROR":
        return _join(
            f"{SEPARATOR}",
            "ONTOLOGY PRESSURE STATUS",
            SEPARATOR,
            "Status: ERROR",
            result.get("message", ""),
            "",
            AUTHORITY_FOOTER,
        )

    health = result.get("overall_health", "UNKNOWN")
    ts = result.get("generated_at", "")[:19].replace("T", " ")
    states = result.get("pressure_states", {})
    metrics = result.get("tracked_metrics", {})

    def _state_line(label: str, key: str, metric_key: str, unit: str = "") -> str:
        state = states.get(key, "?")
        val = metrics.get(metric_key, "?")
        return f"  {label}: {state} ({val}{unit})"

    return _join(
        f"{SEPARATOR}",
        f"ONTOLOGY PRESSURE — {health}",
        SEPARATOR,
        f"Generated: {ts}",
        "",
        "Pressure states:",
        _state_line("Entity capacity", "ENTITY_CAPACITY", "entity_count", " entities"),
        _state_line("Memory debt", "ENTITY_MEMORY_DEBT", "note_count", " notes"),
        _state_line("Entity pressure", "ENTITY_PRESSURE", "decision_volume", " decisions"),
        _state_line("Frontier pressure", "FRONTIER_PRESSURE", "frontier_count", " frontiers"),
        _state_line("Queue pressure", "QUEUE_PRESSURE", "external_queue_size", " notes"),
        f"  Graph pressure: {states.get('GRAPH_PRESSURE', '?')}",
        _state_line("Ext research", "EXTERNAL_RESEARCH_PRESSURE", "external_queue_size", " notes"),
        "",
        AUTHORITY_FOOTER,
    )


def format_external_dedup_card(result: dict[str, Any]) -> str:
    """Format external research dedup status as a Telegram card."""
    if result.get("status") == "NOT_RUN":
        return _join(
            f"{SEPARATOR}",
            "EXTERNAL RESEARCH DEDUP STATUS",
            SEPARATOR,
            "Status: NOT_RUN",
            "Run --external-dedup-status to generate.",
            "",
            AUTHORITY_FOOTER,
        )
    if result.get("status") == "ERROR":
        return _join(
            f"{SEPARATOR}",
            "EXTERNAL RESEARCH DEDUP STATUS",
            SEPARATOR,
            "Status: ERROR",
            result.get("message", ""),
            "",
            AUTHORITY_FOOTER,
        )

    risk = result.get("risk_state", "UNKNOWN")
    ts = result.get("generated_at", "")[:19].replace("T", " ")
    total = result.get("total_notes_scanned", 0)
    clusters = result.get("cluster_count", 0)
    dup_notes = result.get("dup_note_count", 0)
    dup_ratio = result.get("dup_note_ratio", 0.0)
    max_cluster = result.get("max_cluster_size", 0)
    batches = result.get("repeated_ingestion_batch_count", 0)
    url_dups = result.get("url_duplicate_count", 0)
    near_dups = result.get("near_duplicate_pair_count", 0)

    return _join(
        f"{SEPARATOR}",
        f"EXTERNAL RESEARCH DEDUP — {risk}",
        SEPARATOR,
        f"Generated: {ts}",
        f"Notes scanned: {total}",
        "",
        "Duplicate clusters:",
        f"  Clusters found: {clusters}",
        f"  Dup notes: {dup_notes} ({dup_ratio:.1%})",
        f"  Largest cluster: {max_cluster} notes",
        f"  Repeated batches: {batches}",
        "",
        "Cross-source signals:",
        f"  URL duplicates: {url_dups}",
        f"  Near-dup pairs: {near_dups}",
        "",
        AUTHORITY_FOOTER,
    )


def format_compression_card(result: dict[str, Any]) -> str:
    """Governance-focused compression alert card (from compression_status.json)."""
    state = result.get("compression_state", result.get("status", "UNKNOWN"))
    if state in ("NOT_RUN", "ERROR", "UNKNOWN") and "compression_state" not in result:
        return _join(
            SEPARATOR,
            "COMPRESSION ALERT",
            SEPARATOR,
            f"Status: {state}",
            "Run --compression-status to generate.",
            "",
            AUTHORITY_FOOTER,
        )
    ts = result.get("generated_at", "")[:19].replace("T", " ")
    scanned = result.get("total_notes_scanned", 0)
    pairs = result.get("duplicate_pair_count", 0)
    candidates = result.get("compression_candidate_count", 0)
    ext_repeats = result.get("external_repeat_count", 0)
    density = result.get("cluster_density_avg", 0.0)
    safety = result.get("safety", {})
    pairs_note = " (capped)" if pairs >= 200 else ""
    ext_note = " (capped)" if ext_repeats >= 200 else ""
    action = (
        "Operator compression review required."
        if state in ("CRITICAL", "HIGH")
        else "Monitor — no action required."
    )
    return _join(
        SEPARATOR,
        f"COMPRESSION ALERT — {state}",
        SEPARATOR,
        f"Generated: {ts}",
        f"Notes scanned: {scanned}",
        "",
        f"Duplicate pairs: {pairs}{pairs_note}",
        f"Candidates: {candidates}",
        f"External repeats: {ext_repeats}{ext_note}",
        f"Cluster density avg: {density:.4f}",
        "",
        f"Action: {action}",
        f"Vault mutated: {'Yes' if safety.get('vault_mutated') else 'No'}",
        "",
        AUTHORITY_FOOTER,
    )


def format_external_queue_card(result: dict[str, Any]) -> str:
    """Governance-focused external queue card (from external_dedup_status.json)."""
    risk = result.get("risk_state", result.get("status", "UNKNOWN"))
    if risk in ("NOT_RUN", "ERROR") and "risk_state" not in result:
        return _join(
            SEPARATOR,
            "EXTERNAL QUEUE ALERT",
            SEPARATOR,
            f"Status: {risk}",
            "Run --external-dedup-status to generate.",
            "",
            AUTHORITY_FOOTER,
        )
    ts = result.get("generated_at", "")[:19].replace("T", " ")
    scanned = result.get("total_notes_scanned", 0)
    clusters = result.get("cluster_count", 0)
    dup_notes = result.get("dup_note_count", 0)
    dup_ratio = result.get("dup_note_ratio", 0.0)
    max_cluster = result.get("max_cluster_size", 0)
    batches = result.get("repeated_ingestion_batch_count", 0)
    url_dups = result.get("url_duplicate_count", 0)
    near_dups = result.get("near_duplicate_pair_count", 0)
    action = (
        "Operator queue compression required."
        if risk in ("CRITICAL", "HIGH")
        else "Monitor — no action required."
    )
    return _join(
        SEPARATOR,
        f"EXTERNAL QUEUE — {risk}",
        SEPARATOR,
        f"Generated: {ts}",
        f"Scanned: {scanned} notes · {clusters} clusters",
        f"Dup notes: {dup_notes} ({dup_ratio:.1%})",
        f"Largest cluster: {max_cluster} notes",
        f"Repeated batches: {batches}",
        f"URL dups: {url_dups} · Near-dups: {near_dups}",
        "",
        f"Action: {action}",
        "",
        AUTHORITY_FOOTER,
    )


def format_graph_health_card(result: dict[str, Any]) -> str:
    """Governance-focused graph health card (from graph_repair_status.json)."""
    health = result.get("graph_health", result.get("status", "UNKNOWN"))
    if health in ("NOT_RUN", "ERROR") and "graph_health" not in result:
        return _join(
            SEPARATOR,
            "GRAPH HEALTH ALERT",
            SEPARATOR,
            f"Status: {health}",
            "Run --graph-repair-status to generate.",
            "",
            AUTHORITY_FOOTER,
        )
    ts = result.get("generated_at", "")[:19].replace("T", " ")
    orphans = result.get("orphan_count", 0)
    orphan_ratio = result.get("orphan_ratio", 0.0)
    clusters = result.get("orphan_cluster_count", 0)
    chains = result.get("broken_entity_chain_count", result.get("broken_entity_chains", 0))
    frontiers = result.get("isolated_frontier_count", result.get("isolated_frontiers", 0))
    gaps = result.get("governance_gap_count", result.get("governance_gaps", 0))
    bidir = result.get("bidirectional_density", 0.0)
    action = (
        "Operator graph repair required."
        if health in ("CRITICAL", "HIGH_FRAGMENTATION")
        else "Monitor — no action required."
    )
    return _join(
        SEPARATOR,
        f"GRAPH HEALTH — {health}",
        SEPARATOR,
        f"Generated: {ts}",
        f"Orphan ratio: {orphan_ratio:.3f} ({orphans} orphans)",
        f"Orphan clusters: {clusters}",
        f"Broken entity chains: {chains}",
        f"Isolated frontiers: {frontiers}",
        f"Governance gaps: {gaps}",
        f"Bidir density: {bidir:.4f}",
        "",
        f"Action: {action}",
        "",
        AUTHORITY_FOOTER,
    )


def format_executable_reality_card(result: dict[str, Any]) -> str:
    """Composite governance reality card (from compute_executable_reality() output)."""
    overall = result.get("overall_state", "UNKNOWN")
    ts = result.get("generated_at", "")[:19].replace("T", " ")
    channel_count = result.get("channel_count", 0)
    critical = result.get("critical_channels", [])
    high = result.get("high_channels", [])
    warning = result.get("warning_channels", [])
    normal = result.get("normal_channels", [])
    action_required = result.get("action_required", False)

    def _ch_list(channels: list) -> str:
        return ", ".join(channels) if channels else "-"

    return _join(
        SEPARATOR,
        f"EXECUTABLE REALITY — {overall}",
        SEPARATOR,
        f"Generated: {ts}",
        f"{channel_count} channels monitored",
        "",
        f"CRITICAL ({len(critical)}): {_ch_list(critical)}",
        f"HIGH     ({len(high)}): {_ch_list(high)}",
        f"WARNING  ({len(warning)}): {_ch_list(warning)}",
        f"NORMAL   ({len(normal)}): {_ch_list(normal)}",
        "",
        f"Operator action required: {'YES' if action_required else 'NO'}",
        "",
        AUTHORITY_FOOTER,
    )


def _identifier_from_payload(payload: object, *keys: str, default: str = "NONE") -> str:
    if isinstance(payload, dict):
        for key in keys:
            value = payload.get(key)
            if value:
                return _text(value, default)
    if payload:
        return _text(payload, default)
    return default


def format_executable_farming_card(result: dict[str, Any]) -> str:
    """Format PH66 executable evidence farming notification cards."""
    farming_state = _text(result.get("farming_state"), "SEEDING")
    pressure_state = _text(result.get("pressure_state"), "LOW")
    unlock_readiness = _text(
        result.get("unlock_readiness", result.get("executable_truth_state")),
        "LOCKED",
    )
    top_target = _identifier_from_payload(
        result.get("top_target"),
        "target_id",
        "progress_id",
        "pressure_id",
    )
    top_pressure = _identifier_from_payload(
        result.get("top_pressure_target"),
        "pressure_id",
        "target_id",
        "progress_id",
    )
    frontier_count = int(result.get("frontier_count", 0) or 0)
    operator_action = _short(
        result.get("operator_action") or "Operator review required; keep executable truth locked.",
        140,
    )

    if pressure_state == "FRONTIER" or unlock_readiness in {"READY_FOR_REVIEW", "UNLOCKED"}:
        priority = "HIGH"
    elif pressure_state in {"HIGH", "MEDIUM"}:
        priority = pressure_state
    else:
        priority = "LOW"

    return _join(
        SEPARATOR,
        "EXECUTABLE EVIDENCE FARMING",
        SEPARATOR,
        f"Farming State: {farming_state}",
        f"Pressure: {pressure_state}",
        f"Unlock Readiness: {unlock_readiness}",
        f"Priority: {priority}",
        f"Top Target: {top_target}",
        f"Top Pressure: {top_pressure}",
        f"Frontier Count: {frontier_count}",
        "Classes: FARMING_PROGRESS | PRESSURE_CHANGE | FRONTIER_SIGNAL | UNLOCK_READINESS",
        "Anti-spam: cooldown + aggregation; suppress repeated LOCKED/SEEDING duplicates",
        "",
        f"Action: {operator_action}",
        "",
        AUTHORITY_FOOTER,
    )


def format_cognition_compression_card(result: dict[str, Any]) -> str:
    """Format cognition compression + graph repair status as a Telegram card."""
    if result.get("status") == "NOT_RUN":
        return _join(
            f"{SEPARATOR}",
            "COGNITION COMPRESSION STATUS",
            SEPARATOR,
            "Status: NOT_RUN",
            "Run --compression-status to generate.",
            "",
            AUTHORITY_FOOTER,
        )
    if result.get("status") == "ERROR":
        return _join(
            f"{SEPARATOR}",
            "COGNITION COMPRESSION STATUS",
            SEPARATOR,
            "Status: ERROR",
            result.get("message", ""),
            "",
            AUTHORITY_FOOTER,
        )

    c_state = result.get("compression_state", "UNKNOWN")
    g_health = result.get("graph_health", "UNKNOWN")
    ts = result.get("generated_at", "")[:19].replace("T", " ")
    total_scanned = result.get("total_notes_scanned", 0)
    dup_pairs = result.get("duplicate_pair_count", 0)
    candidates = result.get("compression_candidate_count", 0)
    ext_repeats = result.get("external_repeat_count", 0)
    density = result.get("cluster_density_avg", 0.0)
    orphan_ratio = result.get("orphan_ratio", 0.0)
    broken_chains = result.get("broken_entity_chains", 0)
    isolated_frontiers = result.get("isolated_frontiers", 0)
    gov_gaps = result.get("governance_gaps", 0)
    bidir = result.get("bidirectional_density", 0.0)

    return _join(
        f"{SEPARATOR}",
        f"COGNITION COMPRESSION — {c_state}",
        f"GRAPH REPAIR — {g_health}",
        SEPARATOR,
        f"Generated: {ts}",
        f"Notes scanned: {total_scanned}",
        "",
        "Compression:",
        f"  Duplicate pairs: {dup_pairs}",
        f"  Candidates: {candidates}",
        f"  External repeats: {ext_repeats}",
        f"  Avg cluster density: {density:.4f}",
        "",
        "Graph repair:",
        f"  Orphan ratio: {orphan_ratio:.3f}",
        f"  Broken entity chains: {broken_chains}",
        f"  Isolated frontiers: {isolated_frontiers}",
        f"  Governance gaps: {gov_gaps}",
        f"  Bidirectional density: {bidir:.4f}",
        "",
        AUTHORITY_FOOTER,
    )


def format_ingestion_gate_card(result: dict[str, Any]) -> str:
    """Format an ingestion gate decision or gate status as a Telegram card.

    Accepts either a check_gate() result (has 'decision') or
    a build_gate_status() result (has 'gate_health').
    """
    _sym = {
        "BLOCK": "[BLOCK]", "COOLDOWN": "[COOLDOWN]",
        "WARNING": "[WARNING]", "ALLOW": "[ALLOW]",
    }
    _state_sym = {
        "CRITICAL": "[!!]", "HIGH": "[!]", "WARNING": "[~]",
        "NORMAL": "[ok]", "UNKNOWN": "[?]",
    }

    if "decision" in result:
        # Single gate check result
        decision = result.get("decision", "UNKNOWN")
        cluster_key = result.get("cluster_key", "?")
        reason = result.get("reason", "")
        cooldown_until = result.get("cooldown_until")
        failed = result.get("failed_checks", [])
        sym = _sym.get(decision, "[?]")
        repeated = "Yes" if "repeated_frontier" in failed else "No"
        eta = cooldown_until or "N/A"

        parts: list[str] = [
            SEPARATOR,
            f"{sym} Ingestion {decision} — {cluster_key}",
            SEPARATOR,
            f"Reason: {reason}",
            f"Failed checks: {', '.join(failed) or 'None'}",
            f"Repeated frontier: {repeated}",
        ]
        if decision in ("BLOCK", "COOLDOWN"):
            parts += [
                f"Cooldown: {'Active' if decision == 'COOLDOWN' else 'Applied on BLOCK'}",
                f"ETA: {eta}",
            ]
        parts += ["", AUTHORITY_FOOTER]
        return _join(*parts)

    else:
        # Gate status summary
        health = result.get("gate_health", "UNKNOWN")
        total = result.get("total_cluster_keys", 0)
        blocked = result.get("blocked_cluster_count", 0)
        warning = result.get("warning_cluster_count", 0)
        cooldowns = result.get("active_cooldown_count", 0)
        sym = _state_sym.get(health, "[?]")
        action = "Review blocked clusters before running ingestion." if blocked > 0 else "Gate clear."

        return _join(
            SEPARATOR,
            f"{sym} INGESTION DEDUP GATE — {health}",
            SEPARATOR,
            f"Cluster keys tracked: {total}",
            f"Block-threshold clusters: {blocked}",
            f"Warning-threshold clusters: {warning}",
            f"Active cooldowns: {cooldowns}",
            "",
            f"Action: {action}",
            "",
            AUTHORITY_FOOTER,
        )


def format_operator_action_card(result: dict[str, Any]) -> str:
    """Format operator action center result as a Telegram card.

    Shows prioritized action queue with risk, action, priority, runbook, ETA.
    """
    overall = result.get("overall_state", "UNKNOWN")
    total = result.get("total_actions", 0)
    critical = result.get("critical_actions", 0)
    high = result.get("high_actions", 0)
    warning = result.get("warning_actions", 0)
    action_queue = result.get("action_queue", [])
    safety = result.get("safety", {})

    _state_sym = {"CRITICAL": "[!!]", "HIGH": "[!]", "WARNING": "[~]", "NORMAL": "[ok]", "UNKNOWN": "[?]"}
    _prio_sym = {"CRITICAL": "[!!]", "HIGH": "[!]", "WARNING": "[~]", "INFO": "[i]"}

    header_sym = _state_sym.get(overall, "[?]")

    parts: list[str] = [
        SEPARATOR,
        f"{header_sym} OPERATOR ACTION CENTER — {overall}",
        SEPARATOR,
        f"Actions pending: {total}  ({critical} critical  {high} high  {warning} warning)",
        "",
    ]

    if not action_queue:
        parts += ["No operator actions required.", ""]
    else:
        for item in action_queue[:8]:
            prio = item.get("priority", "INFO")
            sym = _prio_sym.get(prio, "[i]")
            channel_name = item.get("channel_name", item.get("channel_id", "Unknown"))
            state = item.get("state", "UNKNOWN")
            action = item.get("action", "")
            runbook = item.get("runbook", "")
            eta = item.get("eta", "")

            parts += [
                f"{sym} {channel_name} — {state}",
                f"  🧠 Risk: {channel_name} in {state} state",
                f"  Action: {action}",
                f"  Priority: {prio}",
                f"  Runbook: {runbook}",
                f"  ETA: {eta}",
                "",
            ]

    parts += [
        SEPARATOR,
        f"Runtime: {'clean' if not safety.get('runtime_modified') else 'MODIFIED'}  |  "
        f"Trading: {'clean' if not safety.get('trading_modified') else 'MODIFIED'}",
        AUTHORITY_FOOTER,
    ]

    return _join(*parts)


def format_discovery_cooldown_card(result: dict[str, Any]) -> str:
    """Format discovery query cooldown result as a Telegram card.

    Accepts either a check_discovery_query() result (has 'decision') or
    a build_cooldown_status() result (has 'gate_health').
    """
    _sym = {
        "BLOCKED": "[BLOCK]", "COOLDOWN": "[COOLDOWN]",
        "WARNING": "[WARNING]", "OPEN": "[OPEN]",
    }
    _health_sym = {
        "CRITICAL": "[!!]", "HIGH": "[!]", "WARNING": "[~]",
        "NORMAL": "[ok]", "UNKNOWN": "[?]",
    }

    if "decision" in result:
        decision = result.get("decision", "UNKNOWN")
        frontier_key = result.get("frontier_key", "?")
        failed = result.get("failed_checks", [])
        reason = failed[0].get("reason", "") if failed else "No issues"
        eta = result.get("eta") or "N/A"
        sym = _sym.get(decision, "[?]")

        parts: list[str] = [
            SEPARATOR,
            f"🛑 Frontier Cooldown — {frontier_key}",
            SEPARATOR,
            f"{sym} Decision: {decision}",
            f"Frontier: {frontier_key}",
            f"Reason: {reason}",
        ]
        if decision in ("BLOCKED", "COOLDOWN"):
            parts += [
                f"Cooldown: {'Active' if decision == 'COOLDOWN' else 'Applied on BLOCK'}",
                f"ETA: {eta}",
            ]
        parts += [
            f"Action: {result.get('recommended_action', '')}",
            "",
            AUTHORITY_FOOTER,
        ]
        return _join(*parts)

    else:
        health = result.get("gate_health", "UNKNOWN")
        total = result.get("total_frontiers", 0)
        blocked = result.get("blocked_count", 0)
        cooldown = result.get("cooldown_count", 0)
        warning = result.get("warning_count", 0)
        sym = _health_sym.get(health, "[?]")
        action = (
            "Stop querying saturated frontiers before next discovery run."
            if blocked > 0
            else "Monitor — no action required."
        )
        return _join(
            SEPARATOR,
            f"{sym} DISCOVERY COOLDOWN — {health}",
            SEPARATOR,
            f"Frontiers tracked: {total}",
            f"Blocked (saturated): {blocked}",
            f"Cooldown active: {cooldown}",
            f"Warning: {warning}",
            "",
            f"Action: {action}",
            "",
            AUTHORITY_FOOTER,
        )


def format_post_compression_graph_card(result: dict[str, Any]) -> str:
    """Format post-compression graph repair status as a Telegram card."""
    health = result.get("repair_health", result.get("status", "UNKNOWN"))
    sym = {"NORMAL": "✅", "WARNING": "⚠️", "HIGH": "🔶", "CRITICAL": "🛑"}.get(health, "❓")
    status = result.get("status", "READY")

    if status == "NOT_RUN":
        return _join(
            f"🔧 POST-COMPRESSION GRAPH REPAIR",
            SEPARATOR,
            "Status: NOT_RUN",
            "Run: --post-compression-graph-status",
            "",
            AUTHORITY_FOOTER,
        )

    counts = result.get("classification_counts", {})
    total = result.get("total_decision_notes", 0)
    orphans = result.get("orphan_count", 0)
    ratio = result.get("orphan_ratio", 0.0)
    high = result.get("high_priority_repairs", 0)

    return _join(
        f"🔧 POST-COMPRESSION GRAPH — {sym} {health}",
        SEPARATOR,
        f"Decision notes: {total} | Orphans: {orphans} ({ratio:.1%})",
        f"High-priority repairs: {high}",
        "",
        f"TRUE_ORPHAN: {counts.get('TRUE_ORPHAN', 0)}",
        f"NEAR_MISS: {counts.get('NEAR_MISS', 0)}",
        f"DRAFT_STUB: {counts.get('DRAFT_STUB', 0)}",
        f"ARCHIVED: {counts.get('ARCHIVED_STATE', 0)}",
        f"ACTIVE_ISOLATED: {counts.get('ACTIVE_ISOLATED', 0)}",
        "",
        "Advisory only · No vault mutations",
        "",
        AUTHORITY_FOOTER,
    )


def write_telegram_preview(kind: str, message: str, *, preview_path: Path | None = None) -> dict[str, Any]:
    path = preview_path or TELEGRAM_OUTPUT_DIR / f"latest_{kind.replace('-', '_')}_preview.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(message.rstrip() + "\n", encoding="utf-8")
    return {
        "preview_written": True,
        "preview_path": str(path),
        "message": message,
        "secrets_printed": False,
    }
