"""
Beautiful Telegram alerts for generated Hermes research proposals.

This module is notification-only. It reads generated DRAFT proposals, formats
operator-facing summaries, and optionally sends them through the existing
Telegram notification helper. It has no runtime, replay, trading, approval, or
truth-promotion authority.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any, Callable

from hermes_paths import HERMES
from hermes_telegram_formatter import format_proposal_cards


PROPOSAL_OUTPUT_DIR = HERMES / "outputs" / "proposals"
LATEST_GENERATED_PROPOSALS_JSON = PROPOSAL_OUTPUT_DIR / "latest_generated_proposals.json"
LATEST_PROPOSAL_ALERT_PREVIEW = PROPOSAL_OUTPUT_DIR / "latest_proposal_alert_preview.md"
SENT_PROPOSAL_ALERTS = PROPOSAL_OUTPUT_DIR / "sent_proposal_alerts.json"

SAFETY_FOOTER = "Advisory only. Operator review required."
ALERT_SIGNAL_TYPE = "New Weak Signal / Emergent Proposal"


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _string(value: Any, fallback: str = "not provided") -> str:
    if value is None:
        return fallback
    text = str(value).strip()
    return text or fallback


def _short(value: Any, limit: int = 180) -> str:
    text = _string(value)
    return text if len(text) <= limit else text[: limit - 3].rstrip() + "..."


def _list_items(value: Any, *, limit: int = 3) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        values = [value]
    elif isinstance(value, (list, tuple, set)):
        values = list(value)
    else:
        values = [value]
    return [_short(item, 60) for item in values if _string(item, "")][:limit]


def _join_items(value: Any, *, limit: int = 3) -> str:
    items = _list_items(value, limit=limit)
    return ", ".join(items) if items else "none"


def _pressure(proposal: dict[str, Any]) -> str:
    for key in ("priority", "pressure", "priority_pressure", "frontier_pressure"):
        if proposal.get(key):
            return _short(proposal[key], 60)
    return "not specified"


def proposal_key(proposal: dict[str, Any]) -> str:
    """Return stable de-duplication key for a generated proposal."""

    return _string(proposal.get("proposal_id") or proposal.get("title")).lower()


def load_latest_generated_proposals(path: Path = LATEST_GENERATED_PROPOSALS_JSON) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    payload = json.loads(path.read_text(encoding="utf-8"))
    proposals = payload.get("proposals", [])
    return proposals if isinstance(proposals, list) else []


def format_single_proposal_alert(proposal: dict[str, Any]) -> str:
    """Format one proposal using only approved, non-secret fields."""

    title = _short(proposal.get("title"), 120)
    why = _short(proposal.get("why_it_matters"), 150)
    confidence = _short(proposal.get("confidence", "weak_signal"), 40)
    truth_status = _short(proposal.get("truth_status", "unverified"), 40)
    action = _short(proposal.get("suggested_next_review"), 150)
    entities = _join_items(proposal.get("linked_entities"), limit=3)
    frontiers = _join_items(proposal.get("linked_frontiers"), limit=3)
    signals = _join_items(proposal.get("source_signals"), limit=3)

    return "\n".join([
        "🧠 Hermes Research Alert",
        f"Signal: {ALERT_SIGNAL_TYPE}",
        f"Proposal: {title}",
        f"Why it matters: {why}",
        f"Signals: {signals}",
        f"confidence: {confidence}",
        f"truth_status: {truth_status}",
        f"priority/pressure: {_pressure(proposal)}",
        f"Entities: {entities}",
        f"Frontiers: {frontiers}",
        f"Action: {action}",
        "",
        SAFETY_FOOTER,
    ])


def _format_digest_item(index: int, proposal: dict[str, Any]) -> list[str]:
    title = _short(proposal.get("title"), 95)
    why = _short(proposal.get("why_it_matters"), 115)
    signals = _join_items(proposal.get("source_signals"), limit=2)
    entities = _join_items(proposal.get("linked_entities"), limit=2)
    frontiers = _join_items(proposal.get("linked_frontiers"), limit=2)
    return [
        f"{index}. {title}",
        f"   why: {why}",
        f"   signals: {signals}",
        f"   confidence: {_short(proposal.get('confidence', 'weak_signal'), 40)} | truth_status: {_short(proposal.get('truth_status', 'unverified'), 40)}",
        f"   pressure: {_pressure(proposal)}",
        f"   links: {entities} / {frontiers}",
        f"   action: {_short(proposal.get('suggested_next_review'), 115)}",
    ]


def format_proposal_digest(proposals: list[dict[str, Any]]) -> str:
    return format_proposal_cards(proposals)
    if not proposals:
        return "\n".join([
            "🧠 Hermes Research Digest",
            "No new generated proposals pending Telegram alert.",
            "",
            SAFETY_FOOTER,
        ])
    if len(proposals) == 1:
        return format_single_proposal_alert(proposals[0])

    visible = proposals[:5]
    more_count = max(0, len(proposals) - len(visible))
    lines = [
        "🧠 Hermes Research Digest",
        f"Signal: {ALERT_SIGNAL_TYPE}",
        f"{len(proposals)} new weak-signal proposals",
        "",
    ]
    for index, proposal in enumerate(visible, start=1):
        lines.extend(_format_digest_item(index, proposal))
        lines.append("")
    if more_count:
        lines.append(f"{more_count} more pending review")
        lines.append("")
    lines.append(SAFETY_FOOTER)
    return "\n".join(lines).rstrip()


def load_sent_marker(marker_path: Path = SENT_PROPOSAL_ALERTS) -> set[str]:
    if not marker_path.exists():
        return set()
    payload = json.loads(marker_path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return {str(item).lower() for item in payload}
    sent = payload.get("sent_proposals", {}) if isinstance(payload, dict) else {}
    if isinstance(sent, dict):
        return {str(key).lower() for key in sent.keys()}
    return set()


def unsent_proposals(proposals: list[dict[str, Any]], sent_keys: set[str]) -> list[dict[str, Any]]:
    return [proposal for proposal in proposals if proposal_key(proposal) not in sent_keys]


def mark_proposals_sent(
    proposals: list[dict[str, Any]],
    *,
    marker_path: Path = SENT_PROPOSAL_ALERTS,
) -> dict[str, Any]:
    marker_path.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, Any] = {}
    if marker_path.exists():
        payload = json.loads(marker_path.read_text(encoding="utf-8"))
        if isinstance(payload, dict):
            existing = payload.get("sent_proposals", {}) if isinstance(payload.get("sent_proposals"), dict) else {}
        elif isinstance(payload, list):
            existing = {str(item).lower(): {"title": str(item)} for item in payload}

    sent_at = _now_iso()
    for proposal in proposals:
        key = proposal_key(proposal)
        existing[key] = {
            "title": _string(proposal.get("title")),
            "proposal_id": _string(proposal.get("proposal_id")),
            "sent_at": sent_at,
        }

    payload = {
        "updated_at": sent_at,
        "sent_count": len(existing),
        "sent_proposals": existing,
        "secrets_printed": False,
    }
    marker_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def write_proposal_alert_preview(
    proposals: list[dict[str, Any]],
    *,
    preview_path: Path = LATEST_PROPOSAL_ALERT_PREVIEW,
) -> dict[str, Any]:
    preview_path.parent.mkdir(parents=True, exist_ok=True)
    message = format_proposal_digest(proposals)
    preview_path.write_text(message + "\n", encoding="utf-8")
    return {
        "preview_written": True,
        "preview_path": str(preview_path),
        "message": message,
        "proposal_count": len(proposals),
    }


def proposal_alert_preview(
    *,
    latest_json_path: Path = LATEST_GENERATED_PROPOSALS_JSON,
    preview_path: Path = LATEST_PROPOSAL_ALERT_PREVIEW,
) -> dict[str, Any]:
    proposals = load_latest_generated_proposals(latest_json_path)
    preview = write_proposal_alert_preview(proposals, preview_path=preview_path)
    return {
        **preview,
        "status": "PREVIEW_WRITTEN",
        "latest_json_path": str(latest_json_path),
        "notification_sent": False,
        "secrets_printed": False,
    }


def notify_generated_proposals(
    *,
    latest_json_path: Path = LATEST_GENERATED_PROPOSALS_JSON,
    preview_path: Path = LATEST_PROPOSAL_ALERT_PREVIEW,
    marker_path: Path = SENT_PROPOSAL_ALERTS,
    telegram_sender: Callable[[str], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    proposals = load_latest_generated_proposals(latest_json_path)
    sent_keys = load_sent_marker(marker_path)
    pending = unsent_proposals(proposals, sent_keys)
    preview = write_proposal_alert_preview(pending, preview_path=preview_path)

    if not pending:
        return {
            "status": "NO_NEW_PROPOSALS",
            "notification_sent": False,
            "proposal_count": 0,
            "preview_path": preview["preview_path"],
            "preview_written": True,
            "sent_marker_path": str(marker_path),
            "sent_marker_updated": False,
            "secrets_printed": False,
        }

    if telegram_sender is None:
        from hermes_telegram import send_telegram_notification

        telegram_sender = send_telegram_notification

    send_result = telegram_sender(preview["message"])
    status = _string(send_result.get("status"), "UNKNOWN") if isinstance(send_result, dict) else "UNKNOWN"
    notification_sent = bool(isinstance(send_result, dict) and send_result.get("notification_sent"))
    marker_updated = False
    if notification_sent:
        mark_proposals_sent(pending, marker_path=marker_path)
        marker_updated = True

    return {
        "status": status,
        "notification_sent": notification_sent,
        "proposal_count": len(pending),
        "proposal_titles": [proposal.get("title", "untitled") for proposal in pending[:5]],
        "preview_path": preview["preview_path"],
        "preview_written": True,
        "sent_marker_path": str(marker_path),
        "sent_marker_updated": marker_updated,
        "secrets_printed": False,
    }
