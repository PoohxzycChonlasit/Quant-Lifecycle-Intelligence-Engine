"""
Manual External Research Intake UX for Hermes — Phase 38.

Operator provides URL or text → Hermes creates a queued intake note under
INGESTION_QUEUE/manual_intake/ with source classification, hype check, and
optional bridge-after trigger.

This module does NOT:
- browse any URL
- expand sources autonomously
- promote FACT status
- execute replay
- touch trading runtime
- expose secrets
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from hermes_external_ingestion import classify_hype_risk
from hermes_paths import HERMES, OBSIDIAN_VAULT


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

EXTERNAL_ROOT = OBSIDIAN_VAULT / "50_EXTERNAL_RESEARCH"
MANUAL_INTAKE_DIR = EXTERNAL_ROOT / "INGESTION_QUEUE" / "manual_intake"
OUTPUT_DIR = HERMES / "outputs" / "external_ingestion"
MANUAL_INTAKE_STATUS_FILE = OUTPUT_DIR / "manual_intake_status.json"
LATEST_MANUAL_INTAKE_DIGEST = OUTPUT_DIR / "latest_manual_intake_digest.json"

# ---------------------------------------------------------------------------
# Source status model (Phase 38)
# ---------------------------------------------------------------------------

SOURCE_STATUSES = [
    "CANDIDATE_SOURCE",
    "WATCHLIST",
    "TRUSTED_CANDIDATE",
    "HIGH_NOISE",
    "BLOCKED_SOURCE",
]

SOURCE_STATUS_DESCRIPTIONS = {
    "CANDIDATE_SOURCE": (
        "Manually supplied. Not yet reviewed. Default for all new sources. "
        "Operator review required before any promotion."
    ),
    "WATCHLIST": (
        "Operator has noted as potentially useful. Still untrusted. "
        "Signals from this source may be queued for repeated review."
    ),
    "TRUSTED_CANDIDATE": (
        "Operator has reviewed and considers reliable for weak-signal research. "
        "NOT automatically trusted — operator approval required per-signal."
    ),
    "HIGH_NOISE": (
        "Source consistently produces high-hype or low-signal content. "
        "Signals may still be ingested but are flagged for extra caution."
    ),
    "BLOCKED_SOURCE": (
        "Operator has blocked. Signals from this source should not be ingested. "
        "Hermes does not enforce blocking automatically — operator discipline required."
    ),
}

# ---------------------------------------------------------------------------
# Curated source categories (Phase 38)
# ---------------------------------------------------------------------------

SOURCE_TYPE_REGISTRY: dict[str, dict[str, Any]] = {
    "YOUTUBE": {
        "description": "YouTube channels producing quantitative or market-structure content.",
        "examples": [
            "Channels covering prediction market mechanics",
            "Channels covering crypto market microstructure",
            "Academic lectures on probability calibration",
        ],
        "hype_caution": "HIGH — many YouTube channels contain promotional or misleading claims.",
    },
    "X_THREADS": {
        "description": "X (Twitter) threads from researchers, traders, or domain experts.",
        "examples": [
            "Market microstructure researchers",
            "Prediction market participants discussing edge",
            "Quant researchers discussing regime signals",
        ],
        "hype_caution": "HIGH — social media contains significant noise and speculation.",
    },
    "GITHUB": {
        "description": "GitHub repositories with quantitative research, tools, or notebooks.",
        "examples": [
            "Polymarket research tools",
            "Market microstructure backtesting frameworks",
            "Markov chain / regime detection research code",
        ],
        "hype_caution": "LOW — code repositories are inspectable. Claims still require validation.",
    },
    "BLOGS": {
        "description": "Research blogs, Substack posts, or written analyses.",
        "examples": [
            "Academic blogs on prediction market calibration",
            "Quant practitioner write-ups on orderbook dynamics",
            "Crypto market-structure focused blog posts",
        ],
        "hype_caution": "MEDIUM — quality varies; promotional blogs exist alongside research.",
    },
    "PAPERS": {
        "description": "Academic papers, preprints, or formal research documents.",
        "examples": [
            "arXiv papers on prediction market efficiency",
            "Market microstructure academic research",
            "Markov chain models for financial time series",
        ],
        "hype_caution": "LOW — peer review increases credibility but does not replace validation.",
    },
    "POLYMARKET": {
        "description": "Polymarket-specific sources: documentation, community, or analysis.",
        "examples": [
            "Polymarket API documentation",
            "Polymarket community analysis of market resolution",
            "Liquidity and CLOB mechanics discussions",
        ],
        "hype_caution": "MEDIUM — community sources may contain speculative claims.",
    },
    "CRYPTO_MARKET_STRUCTURE": {
        "description": "Sources focused on crypto market microstructure and exchange mechanics.",
        "examples": [
            "CLOB exchange design documentation",
            "Crypto orderbook research and analysis",
            "Funding rate / basis dynamics research",
        ],
        "hype_caution": "MEDIUM — mix of rigorous and promotional content.",
    },
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_SLUG_RE = re.compile(r"[^A-Za-z0-9]+")


def _slug(text: str, max_len: int = 40) -> str:
    return _SLUG_RE.sub("_", text).strip("_")[:max_len].upper()


def _short_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def _utcnow() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _safety_block() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "live_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "autonomous_browsing_enabled": False,
        "autonomous_source_expansion_enabled": False,
        "arbitrary_url_fetching_enabled": False,
        "autonomous_trading_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "secrets_exposed": False,
        "replay_trading_runtime_executed": False,
    }


def _ensure_dirs() -> None:
    MANUAL_INTAKE_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")


def _list_intake_notes() -> list[Path]:
    if not MANUAL_INTAKE_DIR.exists():
        return []
    return sorted(MANUAL_INTAKE_DIR.glob("INTAKE-*.md"), key=lambda p: p.stat().st_mtime, reverse=True)


# ---------------------------------------------------------------------------
# Note building
# ---------------------------------------------------------------------------

def _build_intake_note(
    *,
    title: str,
    source_type: str,
    source_url: str,
    text_source: str,
    ingestion_mode: str,
    hype_result: dict,
    created_at: str,
) -> str:
    hype_risk = hype_result.get("risk", "LOW")
    hype_flags = hype_result.get("flags", [])
    flags_str = "\n".join(f"  - {f}" for f in hype_flags) if hype_flags else "  - none"

    governance_note = (
        "This note was created by operator-supplied input only. "
        "Hermes did not browse the URL, expand any feed, or fetch any remote content. "
        "Truth status is UNVERIFIED. Operator review is required before any research use."
    )

    return f"""# {title}

---
title: {title}
created_at: {created_at}
source_type: {source_type}
source_registry_status: CANDIDATE_SOURCE
truth_status: unverified
operator_review: required
ingestion_mode: {ingestion_mode}
source_url: {source_url}
text_source: {text_source}
extraction_status: queued
bridge_status: pending
hype_risk: {hype_risk}
---

## Research Signal

{text_source if ingestion_mode == "manual_text" else "(URL queued — no content fetched. Operator must review URL and add notes manually.)"}

## Hype Filter Result

- risk: {hype_risk}
- flags:
{flags_str}

## Source Category Notes

{SOURCE_TYPE_REGISTRY.get(source_type, {}).get("description", "(No category description available.)")}

Hype caution for {source_type}: {SOURCE_TYPE_REGISTRY.get(source_type, {}).get("hype_caution", "UNKNOWN")}

## Source Registry Status

- status: CANDIDATE_SOURCE
- {SOURCE_STATUS_DESCRIPTIONS["CANDIDATE_SOURCE"]}
- No source becomes TRUSTED automatically.
- TRUSTED_CANDIDATE still requires operator review per signal.

## Governance Safety Note

{governance_note}

## No Autonomous Browsing

Hermes did not fetch, crawl, or read the URL. The URL is stored as a queued
reference only. The operator must manually review any URL content and supply
the relevant text via --external-intake-text if they wish to ingest the content.

## Prohibited Actions

- No autonomous browsing
- No FACT promotion
- No replay execution
- No trading runtime modification
- No secret handling
- No autonomous source expansion
"""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def manual_intake_url(
    *,
    source_type: str,
    title: str,
    url: str,
) -> dict[str, Any]:
    """Queue an operator-provided URL as a DRAFT intake note. No browsing."""
    _ensure_dirs()
    created_at = _utcnow()
    slug = _slug(title)
    uid = _short_hash(f"{title}{url}{created_at}")
    filename = f"INTAKE-{slug}-{uid}.md"
    note_path = MANUAL_INTAKE_DIR / filename

    hype_result = classify_hype_risk(url)
    note_content = _build_intake_note(
        title=title,
        source_type=source_type,
        source_url=url,
        text_source=url,
        ingestion_mode="url_draft_no_browsing",
        hype_result=hype_result,
        created_at=created_at,
    )
    note_path.write_text(note_content, encoding="utf-8")

    status = {
        "authority": "advisory_only",
        "note_path": str(note_path),
        "title": title,
        "source_type": source_type,
        "source_registry_status": "CANDIDATE_SOURCE",
        "truth_status": "unverified",
        "operator_review": "required",
        "ingestion_mode": "url_draft_no_browsing",
        "source_url": url,
        "hype_risk": hype_result.get("risk"),
        "extraction_status": "queued",
        "bridge_status": "pending",
        "no_autonomous_browsing": True,
        "safety": _safety_block(),
    }
    _write_json(MANUAL_INTAKE_STATUS_FILE, status)
    return status


def manual_intake_text(
    *,
    source_type: str,
    title: str,
    text: str,
    bridge_after: bool = False,
) -> dict[str, Any]:
    """Ingest operator-supplied text as a DRAFT intake note. Optionally bridge after."""
    _ensure_dirs()
    created_at = _utcnow()
    slug = _slug(title)
    uid = _short_hash(f"{title}{text[:64]}{created_at}")
    filename = f"INTAKE-{slug}-{uid}.md"
    note_path = MANUAL_INTAKE_DIR / filename

    hype_result = classify_hype_risk(text)
    note_content = _build_intake_note(
        title=title,
        source_type=source_type,
        source_url="none",
        text_source=text,
        ingestion_mode="manual_text",
        hype_result=hype_result,
        created_at=created_at,
    )
    note_path.write_text(note_content, encoding="utf-8")

    bridge_result: dict[str, Any] | None = None
    if bridge_after:
        bridge_result = _run_bridge_after(note_path, title, text)

    status = {
        "authority": "advisory_only",
        "note_path": str(note_path),
        "title": title,
        "source_type": source_type,
        "source_registry_status": "CANDIDATE_SOURCE",
        "truth_status": "unverified",
        "operator_review": "required",
        "ingestion_mode": "manual_text",
        "hype_risk": hype_result.get("risk"),
        "extraction_status": "queued",
        "bridge_status": "bridged" if bridge_result else "pending",
        "bridge_after_result": bridge_result,
        "safety": _safety_block(),
    }
    _write_json(MANUAL_INTAKE_STATUS_FILE, status)
    return status


def _run_bridge_after(note_path: Path, title: str, text: str) -> dict[str, Any]:
    """Run bridge synthesis for the newly created intake note. Text-backed only."""
    try:
        from hermes_external_signal_bridge import build_external_signal_bridge

        result = build_external_signal_bridge(
            create_proposals=False,
            allow_hype_proposals=False,
        )
        return {
            "bridge_triggered": True,
            "bridge_count": result.get("bridge_count", 0),
            "proposals_created": result.get("proposals_created", []),
            "note": "Bridge ran on full INGESTION_QUEUE scan. Text-backed signals only.",
        }
    except Exception as exc:
        return {
            "bridge_triggered": False,
            "error": str(exc),
            "note": "Bridge-after failed gracefully. Intake note was still created.",
        }


def manual_intake_status() -> dict[str, Any]:
    """Report status of the manual intake queue."""
    _ensure_dirs()
    notes = _list_intake_notes()
    queued_url = sum(
        1 for n in notes
        if "url_draft_no_browsing" in n.read_text(encoding="utf-8", errors="replace")
    )
    queued_text = len(notes) - queued_url

    status = {
        "authority": "advisory_only",
        "manual_intake_dir": str(MANUAL_INTAKE_DIR),
        "total_queued_notes": len(notes),
        "queued_url_drafts": queued_url,
        "queued_text_notes": queued_text,
        "source_statuses": SOURCE_STATUSES,
        "source_status_descriptions": SOURCE_STATUS_DESCRIPTIONS,
        "curated_source_categories": list(SOURCE_TYPE_REGISTRY.keys()),
        "no_auto_trust": True,
        "trusted_candidate_requires_operator_review": True,
        "recent_notes": [str(n.name) for n in notes[:5]],
        "safety": _safety_block(),
    }
    _write_json(MANUAL_INTAKE_STATUS_FILE, status)
    return status


def manual_intake_digest(notify_telegram: bool = False) -> dict[str, Any]:
    """Build digest of queued manual intake notes."""
    _ensure_dirs()
    notes = _list_intake_notes()

    items = []
    for note_path in notes[:10]:
        try:
            raw = note_path.read_text(encoding="utf-8", errors="replace")
            title_match = re.search(r"^# (.+)$", raw, re.MULTILINE)
            hype_match = re.search(r"^hype_risk: (.+)$", raw, re.MULTILINE)
            source_match = re.search(r"^source_type: (.+)$", raw, re.MULTILINE)
            mode_match = re.search(r"^ingestion_mode: (.+)$", raw, re.MULTILINE)
            items.append({
                "filename": note_path.name,
                "title": title_match.group(1) if title_match else note_path.stem,
                "source_type": source_match.group(1).strip() if source_match else "UNKNOWN",
                "ingestion_mode": mode_match.group(1).strip() if mode_match else "UNKNOWN",
                "hype_risk": hype_match.group(1).strip() if hype_match else "UNKNOWN",
                "source_registry_status": "CANDIDATE_SOURCE",
                "operator_review": "required",
            })
        except Exception:
            continue

    digest = {
        "authority": "advisory_only",
        "digest_message": (
            f"{len(notes)} queued manual intake note(s). "
            "All are CANDIDATE_SOURCE. Operator review required before any research use."
        ),
        "total_queued": len(notes),
        "recent_items": items,
        "no_autonomous_browsing": True,
        "no_auto_trust": True,
        "safety": _safety_block(),
    }
    _write_json(LATEST_MANUAL_INTAKE_DIGEST, digest)

    if notify_telegram:
        _send_telegram_digest(digest)

    return digest


def _send_telegram_digest(digest: dict) -> None:
    try:
        from hermes_telegram import send_message

        msg_lines = [
            "📥 *Hermes Manual Intake Digest*",
            f"Queued notes: {digest['total_queued']}",
            "All: CANDIDATE\\_SOURCE — operator review required.",
        ]
        for item in digest["recent_items"][:5]:
            risk_emoji = {"HIGH": "⚠️", "MEDIUM": "🟡", "LOW": "✅"}.get(item.get("hype_risk", ""), "")
            msg_lines.append(f"{risk_emoji} {item['title']} [{item['source_type']}]")

        send_message("\n".join(msg_lines))
    except Exception:
        pass  # Telegram is optional; fail silently
