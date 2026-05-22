"""Phase 53A Part D: Telegram Delivery Audit.

Tracks every Telegram message attempt:
  - generated (message was built)
  - sent (message was sent via Telegram API)
  - suppressed_duplicate (same content hash as previous)
  - suppressed_rate_limit (sent too recently)
  - skipped_no_signal (nothing new to report)
  - skipped_disabled (Telegram disabled or not configured)
  - failed (send attempted but errored)

Writes to:
  hermes_research_worker/outputs/telegram/telegram_delivery_audit.json

Safety:
  - Does not send Telegram messages.
  - Does not read or print secrets.
  - Reads only anti-spam marker and existing audit log.
  - No runtime modification.
"""

from __future__ import annotations

import datetime
import json
import time
from pathlib import Path
from typing import Any

from hermes_paths import HERMES
from hermes_telegram_formatter import TELEGRAM_OUTPUT_DIR, SUMMARY_MARKER, _read_json, _write_json


DELIVERY_AUDIT_PATH = TELEGRAM_OUTPUT_DIR / "telegram_delivery_audit.json"
MAX_AUDIT_ENTRIES = 500


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "secrets_exposed": False,
        "secrets_printed": False,
        "telegram_sent_by_audit": False,
    }


def _load_audit() -> dict[str, Any]:
    if not DELIVERY_AUDIT_PATH.exists():
        return {"events": [], "summary": {}}
    try:
        return json.loads(DELIVERY_AUDIT_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {"events": [], "summary": {}}


def _save_audit(audit: dict[str, Any]) -> None:
    DELIVERY_AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    DELIVERY_AUDIT_PATH.write_text(
        json.dumps(audit, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Event logger
# ---------------------------------------------------------------------------

def record_delivery_event(
    kind: str,
    status: str,
    *,
    reason: str = "",
    message_hash: str = "",
    anti_spam_status: str = "",
) -> None:
    """Append a delivery event to the audit log.

    Args:
        kind: Message kind (research-state, novel-synthesis, etc.)
        status: One of: generated, sent, suppressed_duplicate, suppressed_rate_limit,
                skipped_no_signal, skipped_disabled, failed
        reason: Optional human-readable reason string.
        message_hash: Content hash (never the message body).
        anti_spam_status: Status from anti_spam_decision.
    """
    audit = _load_audit()
    events: list[dict[str, Any]] = audit.get("events", [])
    if not isinstance(events, list):
        events = []

    event = {
        "timestamp": _now_iso(),
        "epoch": time.time(),
        "kind": kind,
        "status": status,
        "reason": reason,
        "message_hash": message_hash,
        "anti_spam_status": anti_spam_status,
        "secrets_stored": False,
    }
    events.append(event)

    # Trim to MAX_AUDIT_ENTRIES (keep most recent)
    if len(events) > MAX_AUDIT_ENTRIES:
        events = events[-MAX_AUDIT_ENTRIES:]

    audit["events"] = events
    audit["last_updated"] = _now_iso()
    _save_audit(audit)


# ---------------------------------------------------------------------------
# Audit builder
# ---------------------------------------------------------------------------

def build_delivery_audit() -> dict[str, Any]:
    """Read the anti-spam marker and build a full delivery audit report.

    Returns:
        Audit summary dict with counts, suppression rates, and recent events.
    """
    audit_data = _load_audit()
    events: list[dict[str, Any]] = audit_data.get("events", []) or []

    # Read the anti-spam marker to extract suppression state
    marker = _read_json(SUMMARY_MARKER)
    sent_state: dict[str, Any] = marker.get("sent", {}) or {}

    # Count events by status
    status_counts: dict[str, int] = {}
    kind_counts: dict[str, dict[str, int]] = {}
    for event in events:
        s = event.get("status", "unknown")
        k = event.get("kind", "unknown")
        status_counts[s] = status_counts.get(s, 0) + 1
        if k not in kind_counts:
            kind_counts[k] = {}
        kind_counts[k][s] = kind_counts[k].get(s, 0) + 1

    total = len(events)
    sent_count = status_counts.get("sent", 0)
    suppressed_total = (
        status_counts.get("suppressed_duplicate", 0)
        + status_counts.get("suppressed_rate_limit", 0)
    )
    skipped_total = (
        status_counts.get("skipped_no_signal", 0)
        + status_counts.get("skipped_disabled", 0)
    )
    failed_count = status_counts.get("failed", 0)

    # Recent events (last 20)
    recent = events[-20:] if events else []

    # Per-kind anti-spam state from marker
    per_kind_state: list[dict[str, Any]] = []
    for kind, state in sorted(sent_state.items()):
        if not isinstance(state, dict):
            continue
        sent_at = state.get("sent_at", "unknown")
        per_kind_state.append({
            "kind": kind,
            "last_sent_at": sent_at,
            "last_hash": state.get("message_hash", "unknown"),
        })

    payload: dict[str, Any] = {
        "generated_at": _now_iso(),
        "audit_path": str(DELIVERY_AUDIT_PATH),
        "total_events": total,
        "sent_count": sent_count,
        "suppressed_total": suppressed_total,
        "suppressed_duplicate": status_counts.get("suppressed_duplicate", 0),
        "suppressed_rate_limit": status_counts.get("suppressed_rate_limit", 0),
        "skipped_total": skipped_total,
        "skipped_no_signal": status_counts.get("skipped_no_signal", 0),
        "skipped_disabled": status_counts.get("skipped_disabled", 0),
        "failed_count": failed_count,
        "delivery_rate": round(sent_count / total, 4) if total else 0.0,
        "suppression_rate": round(suppressed_total / total, 4) if total else 0.0,
        "status_counts": status_counts,
        "kind_counts": kind_counts,
        "per_kind_anti_spam_state": per_kind_state,
        "recent_events": recent,
        "marker_path": str(SUMMARY_MARKER),
        "marker_updated_at": marker.get("updated_at", "unknown"),
        "safety": _safety(),
    }

    # Write audit JSON
    _write_json(DELIVERY_AUDIT_PATH, payload)
    return payload


def format_delivery_audit_telegram(result: dict[str, Any]) -> str:
    """Format delivery audit as a Telegram summary card."""
    sep = "━━━━━━━━━━━━━━━━"
    total = result.get("total_events", 0)
    sent = result.get("sent_count", 0)
    suppressed = result.get("suppressed_total", 0)
    skipped = result.get("skipped_total", 0)
    failed = result.get("failed_count", 0)
    delivery_rate = f"{result.get('delivery_rate', 0):.1%}"

    lines = [
        "📬 Telegram Delivery Audit",
        sep,
        f"Total events logged: {total}",
        f"Messages sent: {sent}",
        f"Suppressed: {suppressed} (duplicate or rate-limited)",
        f"Skipped: {skipped} (no signal or disabled)",
        f"Failed: {failed}",
        f"Delivery rate: {delivery_rate}",
    ]

    per_kind = result.get("per_kind_anti_spam_state", []) or []
    if per_kind:
        lines += ["", "Last sent by kind:"]
        for k in per_kind[:5]:
            lines.append(f"  • {k['kind']}: {k['last_sent_at']}")

    recent = result.get("recent_events", []) or []
    last = recent[-1] if recent else None
    if last:
        lines += ["", f"Latest event: [{last.get('kind', '?')}] {last.get('status', '?')} at {last.get('timestamp', '?')}"]

    lines += ["", "Advisory only · No trading · No replay execution"]
    return "\n".join(lines)
