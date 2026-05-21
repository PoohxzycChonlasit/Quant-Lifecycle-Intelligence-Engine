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
