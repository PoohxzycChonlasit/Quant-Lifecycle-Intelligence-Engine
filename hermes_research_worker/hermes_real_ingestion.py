"""Phase 54: Real External Ingestion Layer.

Controlled, operator-approved ingestion for:
  - YOUTUBE   — approved channels only (metadata only, no transcripts)
  - X_THREADS — approved handles only (no autonomous expansion)
  - GITHUB    — approved repos only
  - POLYMARKET — public market data
  - RSS       — approved feed registry only

All outputs:
  truth_status: unverified
  confidence: weak_signal
  operator_review: required

Safety:
  - No autonomous browsing.
  - Reads only operator-approved source lists.
  - No truth promotion.
  - No trading. No replay.
  - Secrets not stored (API keys from env only, never logged).
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


# ---------------------------------------------------------------------------
# Output paths
# ---------------------------------------------------------------------------

INGESTION_OUTPUT_DIR = HERMES / "outputs" / "real_ingestion"
EXTERNAL_RESEARCH_DIR = OBSIDIAN_VAULT / "50_EXTERNAL_RESEARCH"
YOUTUBE_NOTES_DIR = EXTERNAL_RESEARCH_DIR / "YOUTUBE"
X_NOTES_DIR = EXTERNAL_RESEARCH_DIR / "X_THREADS"
GITHUB_NOTES_DIR = EXTERNAL_RESEARCH_DIR / "GITHUB"
POLYMARKET_NOTES_DIR = EXTERNAL_RESEARCH_DIR / "POLYMARKET"

# Registry files
APPROVED_YOUTUBE_CHANNELS_FILE = INGESTION_OUTPUT_DIR / "approved_youtube_channels.json"
APPROVED_X_HANDLES_FILE = INGESTION_OUTPUT_DIR / "approved_x_handles.json"
APPROVED_GITHUB_REPOS_FILE = INGESTION_OUTPUT_DIR / "approved_github_repos.json"


# ---------------------------------------------------------------------------
# Initial approved source lists
# ---------------------------------------------------------------------------

_INITIAL_YOUTUBE_CHANNELS: list[dict[str, str]] = [
    {
        "channel": "Moon Dev",
        "handle": "@moondev",
        "category": "crypto_trading",
        "reason": "Practical algo/quant trading walkthroughs; lifecycle/strategy relevance",
        "approved_by": "operator",
    },
    {
        "channel": "ColdMath",
        "handle": "@coldmath",
        "category": "quantitative_finance",
        "reason": "Quantitative finance and market microstructure content",
        "approved_by": "operator",
    },
    {
        "channel": "Yannic Kilcher",
        "handle": "@yannickilcher",
        "category": "ml_research",
        "reason": "ML/AI research paper reviews relevant to agent and forecasting models",
        "approved_by": "operator",
    },
    {
        "channel": "1littlecoder",
        "handle": "@1littlecoder",
        "category": "ai_agents",
        "reason": "AI agent workflows and Python automation relevant to Hermes architecture",
        "approved_by": "operator",
    },
]

_INITIAL_X_HANDLES: list[dict[str, str]] = [
    {
        "handle": "@polymarket",
        "category": "prediction_markets",
        "reason": "Official Polymarket account for market updates and new market announcements",
        "approved_by": "operator",
    },
    {
        "handle": "@quantresearch",
        "category": "quant_research",
        "reason": "Quant research signals and academic threads",
        "approved_by": "operator",
    },
]

_INITIAL_GITHUB_REPOS: list[dict[str, str]] = [
    {
        "query": "moon dev algorithmic trading",
        "category": "trading_strategy",
        "reason": "MoonDev algo trading repos — strategy and lifecycle research",
        "approved_by": "operator",
    },
    {
        "query": "polymarket api trading bot",
        "category": "polymarket",
        "reason": "Polymarket API and trading bot implementations",
        "approved_by": "operator",
    },
    {
        "query": "avellaneda stoikov market making",
        "category": "market_making",
        "reason": "Avellaneda-Stoikov model implementations — inventory and quote pricing",
        "approved_by": "operator",
    },
    {
        "query": "AI agent workflow autonomous research",
        "category": "ai_agents",
        "reason": "Agent workflow repos relevant to Hermes architecture patterns",
        "approved_by": "operator",
    },
    {
        "query": "prediction market forecasting python",
        "category": "prediction_markets",
        "reason": "Prediction market forecasting and calibration code",
        "approved_by": "operator",
    },
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _safety(*, real_web: bool = False) -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "secrets_exposed": False,
        "secrets_printed": False,
        "autonomous_browsing_enabled": False,
        "autonomous_truth_promotion_enabled": False,
        "real_web_requests_performed": real_web,
        "transcript_scraping": False,
        "html_scraping": False,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, default=str),
        encoding="utf-8",
    )


def _read_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _short_id(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]


def _slug(text: str, limit: int = 56) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", text.strip()).strip("_").upper()
    return slug[:limit] or "UNKNOWN"


def _governance_lines() -> list[str]:
    return [
        "## Governance",
        "",
        "- truth_status: unverified",
        "- confidence: weak_signal",
        "- operator_review: required",
        "- advisory_only: true",
        "- no_trading: true",
        "- no_replay_execution: true",
        "- no_autonomous_truth_promotion: true",
        "",
    ]


def _safe_fetch_json(url: str, *, timeout: int = 8, headers: dict[str, str] | None = None) -> Any:
    h = {"User-Agent": "Hermes-Research-Discovery/1.0"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


# ---------------------------------------------------------------------------
# Registry loaders / initializers
# ---------------------------------------------------------------------------

def _ensure_registry(path: Path, initial: list[dict[str, str]], label: str) -> list[dict[str, str]]:
    """Load or initialize a source registry."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return data.get("approved_sources", initial)
        except Exception:
            pass
    _write_json(path, {
        "generated_at": _now_iso(),
        "label": label,
        "approved_sources": initial,
        "governance": "operator_approved_only",
        "no_autonomous_expansion": True,
    })
    return initial


def load_approved_youtube_channels() -> list[dict[str, str]]:
    return _ensure_registry(APPROVED_YOUTUBE_CHANNELS_FILE, _INITIAL_YOUTUBE_CHANNELS, "YouTube Channels")


def load_approved_x_handles() -> list[dict[str, str]]:
    return _ensure_registry(APPROVED_X_HANDLES_FILE, _INITIAL_X_HANDLES, "X Handles")


def load_approved_github_repos() -> list[dict[str, str]]:
    return _ensure_registry(APPROVED_GITHUB_REPOS_FILE, _INITIAL_GITHUB_REPOS, "GitHub Repos")


# ---------------------------------------------------------------------------
# Note writers
# ---------------------------------------------------------------------------

def _write_youtube_note(channel: dict[str, str], created_at: str) -> str:
    """Write a YouTube channel discovery note. Returns the note path."""
    folder = YOUTUBE_NOTES_DIR
    folder.mkdir(parents=True, exist_ok=True)
    handle_slug = _slug(channel.get("handle", channel.get("channel", "UNKNOWN")), 40)
    note_path = folder / f"YT-{handle_slug}-{_short_id(channel.get('handle', ''))}.md"
    title = f"YouTube Channel: {channel.get('channel', 'Unknown')}"
    lines = [
        f"# {title}",
        "",
        "## Summary",
        "",
        f"Approved YouTube channel discovery candidate: {channel.get('channel', 'Unknown')}.",
        f"Handle: {channel.get('handle', 'unknown')}.",
        f"Category: {channel.get('category', 'unknown')}.",
        f"Reason: {channel.get('reason', 'operator-approved source')}.",
        "No transcript scraping. Metadata only. Operator review required.",
        "",
        "## Linked Entities",
        "",
        "* None identified",
        "",
        "## Linked Frontiers",
        "",
        "* None identified",
        "",
        "## Why It Matters",
        "",
        f"This YouTube channel ({channel.get('channel', 'Unknown')}) was operator-approved as an "
        "external research signal source. Content may provide weak-signal inputs for "
        "lifecycle, strategy, or AI agent research frontiers.",
        "",
        "## Evidence",
        "",
        f"- Channel: {channel.get('channel', 'unknown')}",
        f"- Handle: {channel.get('handle', 'unknown')}",
        f"- Category: {channel.get('category', 'unknown')}",
        f"- Approved by: {channel.get('approved_by', 'operator')}",
        f"- Discovery date: {created_at}",
        f"- Transcript scraping: No",
        "",
        "## Open Questions",
        "",
        "- Which specific videos are most relevant to active research frontiers?",
        "- What watchlist queries does this channel address?",
        "",
        *_governance_lines(),
    ]
    note_path.write_text("\n".join(lines), encoding="utf-8")
    return str(note_path)


def _write_x_note(handle_info: dict[str, str], created_at: str) -> str:
    """Write an X/Twitter handle discovery note. Returns the note path."""
    folder = X_NOTES_DIR
    folder.mkdir(parents=True, exist_ok=True)
    handle = handle_info.get("handle", "UNKNOWN")
    handle_slug = _slug(handle.lstrip("@"), 40)
    note_path = folder / f"X-{handle_slug}-{_short_id(handle)}.md"
    title = f"X Handle: {handle}"
    lines = [
        f"# {title}",
        "",
        "## Summary",
        "",
        f"Approved X/Twitter handle discovery candidate: {handle}.",
        f"Category: {handle_info.get('category', 'unknown')}.",
        f"Reason: {handle_info.get('reason', 'operator-approved source')}.",
        "No autonomous expansion. Approved handles only. Operator review required.",
        "",
        "## Linked Entities",
        "",
        "* None identified",
        "",
        "## Linked Frontiers",
        "",
        "* None identified",
        "",
        "## Why It Matters",
        "",
        f"This X account ({handle}) was operator-approved as an external signal source. "
        "Threads and posts may provide weak-signal inputs for research frontiers, "
        "especially prediction market dynamics and quantitative research signals.",
        "",
        "## Evidence",
        "",
        f"- Handle: {handle}",
        f"- Category: {handle_info.get('category', 'unknown')}",
        f"- Approved by: {handle_info.get('approved_by', 'operator')}",
        f"- Discovery date: {created_at}",
        f"- Autonomous expansion: No",
        "",
        "## Fields",
        "",
        "- author: (requires real X API to populate)",
        "- theme: (inferred from category)",
        "- watchlist match: (pending operator review)",
        "- weak signal: (pending source validation)",
        "",
        "## Open Questions",
        "",
        "- Which threads are most relevant to active research frontiers?",
        "- Does this handle post about Polymarket, lifecycle, or execution research?",
        "",
        *_governance_lines(),
    ]
    note_path.write_text("\n".join(lines), encoding="utf-8")
    return str(note_path)


def _write_github_note(repo: dict[str, Any], created_at: str) -> str:
    """Write a GitHub repo discovery note. Returns the note path."""
    folder = GITHUB_NOTES_DIR
    folder.mkdir(parents=True, exist_ok=True)
    repo_name = str(repo.get("full_name") or repo.get("name") or "UNKNOWN")
    note_path = folder / f"GH-{_slug(repo_name, 50)}-{_short_id(repo_name)}.md"
    title = f"GitHub Repo: {repo_name}"
    description = str(repo.get("description") or "No description available.")
    url = str(repo.get("html_url") or repo.get("url") or "")
    stars = repo.get("stargazers_count", repo.get("stars", "N/A"))
    language = str(repo.get("language") or "unknown")
    query = str(repo.get("query", ""))
    lines = [
        f"# {title}",
        "",
        "## Summary",
        "",
        f"GitHub repository discovery candidate: {repo_name}.",
        (f"Description: {description[:120]}." if description else ""),
        f"Language: {language}. Stars: {stars}.",
        "Operator review required before sourcing.",
        "",
        "## Linked Entities",
        "",
    ]
    # Infer entities from description/name
    full_text = f"{repo_name} {description} {query}".lower()
    linked_entities = []
    linked_frontiers = []
    if any(k in full_text for k in ["replay", "continuity", "starvat"]):
        linked_entities.append("* [[ENTITY_REPLAY_STARVATION]]")
        linked_frontiers.append("* [[FRONTIER_CONTINUITY_GAPS]]")
    if any(k in full_text for k in ["lifecycle", "timing", "phase"]):
        linked_entities.append("* [[ENTITY_LIFECYCLE_FRACTURE]]")
        linked_frontiers.append("* [[FRONTIER_LIFECYCLE_TIMING]]")
    if any(k in full_text for k in ["observ", "fill", "queue", "execut"]):
        linked_entities.append("* [[ENTITY_OBSERVABILITY_GAP]]")
        linked_frontiers.append("* [[FRONTIER_OBSERVABILITY]]")
    if any(k in full_text for k in ["inventory", "skew", "avellaneda", "stoikov", "market.mak", "glft"]):
        linked_frontiers.append("* [[FRONTIER_LIFECYCLE_TIMING]]")
        if "* [[ENTITY_LIFECYCLE_FRACTURE]]" not in linked_entities:
            linked_entities.append("* [[ENTITY_LIFECYCLE_FRACTURE]]")
    lines.extend(linked_entities if linked_entities else ["* None identified"])
    lines += ["", "## Linked Frontiers", ""]
    lines.extend(linked_frontiers if linked_frontiers else ["* None identified"])
    lines += [
        "",
        "## Why It Matters",
        "",
        f"This GitHub repository may contain code or research relevant to active frontiers. "
        f"Query: '{query}'. Category: {repo.get('category', 'unknown')}.",
        "",
        "## Evidence",
        "",
        f"- Repository: {repo_name}",
        f"- Description: {description[:200]}",
        f"- URL: {url}",
        f"- Language: {language}",
        f"- Stars: {stars}",
        f"- Search query: {query}",
        f"- Discovery date: {created_at}",
        "",
        "## Open Questions",
        "",
        "- Is this repository actively maintained?",
        "- Does it contain testable implementations for active research frontiers?",
        "",
        *_governance_lines(),
    ]
    note_path.write_text("\n".join(lines), encoding="utf-8")
    return str(note_path)


def _write_polymarket_note(market: dict[str, Any], created_at: str) -> str:
    """Write a Polymarket market discovery note. Returns the note path."""
    folder = POLYMARKET_NOTES_DIR
    folder.mkdir(parents=True, exist_ok=True)
    question = str(market.get("question") or market.get("title") or "Unknown Market")
    market_id = str(market.get("conditionId") or market.get("id") or _short_id(question))
    note_path = folder / f"PM-{_slug(question, 50)}-{_short_id(market_id)}.md"
    title = f"Polymarket: {question[:80]}"
    volume = market.get("volume", market.get("volumeNum", "N/A"))
    liquidity = market.get("liquidity", market.get("liquidityNum", "N/A"))
    end_date = str(market.get("endDate") or market.get("end_date") or "unknown")
    lines = [
        f"# {title}",
        "",
        "## Summary",
        "",
        f"Polymarket prediction market discovery: {question[:120]}.",
        f"Volume: {volume}. Liquidity: {liquidity}. End date: {end_date}.",
        "No truth promotion. Operator review required before any action.",
        "",
        "## Linked Entities",
        "",
        "* None identified",
        "",
        "## Linked Frontiers",
        "",
        "* [[FRONTIER_LIFECYCLE_TIMING]]",
        "",
        "## Why It Matters",
        "",
        "This Polymarket market may provide signal for prediction and probability research. "
        "Market volume and liquidity indicate operator interest. "
        "Weak signal only — no trading authority granted by this note.",
        "",
        "## Evidence",
        "",
        f"- Question: {question}",
        f"- Market ID: {market_id}",
        f"- Volume: {volume}",
        f"- Liquidity: {liquidity}",
        f"- End date: {end_date}",
        f"- Discovery date: {created_at}",
        "",
        "## Open Questions",
        "",
        "- Is this market relevant to current research frontiers?",
        "- What is the current implied probability and does it align with research hypotheses?",
        "",
        *_governance_lines(),
    ]
    note_path.write_text("\n".join(lines), encoding="utf-8")
    return str(note_path)


# ---------------------------------------------------------------------------
# YouTube discovery (metadata only, no transcripts)
# ---------------------------------------------------------------------------

def run_youtube_discovery(*, dry_run: bool = False) -> dict[str, Any]:
    """Discover from approved YouTube channels (metadata only, no transcript scraping).

    Without a YouTube Data API key, generates structured candidate notes from
    the approved channel list. With HERMES_YOUTUBE_API_KEY set, could fetch
    real video metadata.
    """
    channels = load_approved_youtube_channels()
    created_at = _now_iso()
    notes_created: list[str] = []
    candidates: list[dict[str, Any]] = []

    api_key = os.environ.get("HERMES_YOUTUBE_API_KEY")
    real_web = False

    for channel in channels:
        if api_key and not dry_run:
            # Real YouTube Data API v3 search (metadata only)
            try:
                handle = channel.get("handle", "").lstrip("@")
                params = urllib.parse.urlencode({
                    "part": "snippet",
                    "channelId": handle,
                    "type": "video",
                    "maxResults": 3,
                    "key": api_key,
                    "order": "date",
                })
                url = f"https://www.googleapis.com/youtube/v3/search?{params}"
                data = _safe_fetch_json(url)
                real_web = True
                for item in data.get("items", [])[:3]:
                    snippet = item.get("snippet", {})
                    candidate = {
                        "title": f"YT: {snippet.get('title', channel['channel'])}",
                        "channel": channel["channel"],
                        "handle": channel["handle"],
                        "category": channel["category"],
                        "source_type": "YOUTUBE",
                        "truth_status": "unverified",
                        "confidence": "weak_signal",
                        "operator_review": "required",
                        "published_at": snippet.get("publishedAt", ""),
                        "description_snippet": snippet.get("description", "")[:100],
                    }
                    candidates.append(candidate)
            except Exception as exc:
                candidates.append({
                    "title": f"YT Channel: {channel['channel']}",
                    "channel": channel["channel"],
                    "handle": channel["handle"],
                    "category": channel["category"],
                    "source_type": "YOUTUBE",
                    "error": type(exc).__name__,
                    "truth_status": "unverified",
                    "confidence": "weak_signal",
                    "operator_review": "required",
                })
        else:
            # Structured candidate from approved list (no network)
            candidates.append({
                "title": f"YT Channel: {channel['channel']}",
                "channel": channel["channel"],
                "handle": channel["handle"],
                "category": channel["category"],
                "source_type": "YOUTUBE",
                "truth_status": "unverified",
                "confidence": "weak_signal",
                "operator_review": "required",
                "discovery_mode": "approved_list" if not dry_run else "dry_run",
            })

        if not dry_run:
            note_path = _write_youtube_note(channel, created_at)
            notes_created.append(note_path)

    payload = {
        "generated_at": created_at,
        "provider": "YOUTUBE",
        "approved_channel_count": len(channels),
        "candidate_count": len(candidates),
        "notes_created": notes_created,
        "dry_run": dry_run,
        "transcript_scraping": False,
        "api_key_configured": bool(api_key),
        "candidates": candidates,
        "safety": _safety(real_web=real_web),
    }
    if not dry_run:
        _write_json(INGESTION_OUTPUT_DIR / "latest_youtube_discovery.json", payload)
    return payload


# ---------------------------------------------------------------------------
# X/Twitter discovery (approved handles only)
# ---------------------------------------------------------------------------

def run_x_discovery(*, dry_run: bool = False) -> dict[str, Any]:
    """Discover from approved X/Twitter handles (approved handles only).

    Without HERMES_X_BEARER_TOKEN, generates structured candidate notes from
    the approved handle list only. No autonomous expansion.
    """
    handles = load_approved_x_handles()
    created_at = _now_iso()
    notes_created: list[str] = []
    candidates: list[dict[str, Any]] = []

    bearer_token = os.environ.get("HERMES_X_BEARER_TOKEN")
    real_web = False

    for handle_info in handles:
        handle = handle_info.get("handle", "")
        if bearer_token and not dry_run:
            # Real X API v2 (search tweets, approved handles only)
            try:
                username = handle.lstrip("@")
                # Get user's recent tweets via users/by/username/:username/tweets
                url = f"https://api.twitter.com/2/users/by/username/{username}/tweets?max_results=5&tweet.fields=created_at,text"
                data = _safe_fetch_json(url, headers={"Authorization": f"Bearer {bearer_token}"})
                real_web = True
                for tweet in data.get("data", [])[:5]:
                    candidates.append({
                        "title": f"X: {handle} — {tweet.get('text', '')[:60]}",
                        "author": handle,
                        "handle": handle,
                        "theme": handle_info.get("category", "unknown"),
                        "watchlist_match": "pending_review",
                        "weak_signal": True,
                        "source_type": "X_THREADS",
                        "truth_status": "unverified",
                        "confidence": "weak_signal",
                        "operator_review": "required",
                        "tweet_id": tweet.get("id", ""),
                        "created_at": tweet.get("created_at", ""),
                    })
            except Exception as exc:
                candidates.append({
                    "title": f"X Handle: {handle}",
                    "author": handle,
                    "handle": handle,
                    "theme": handle_info.get("category", "unknown"),
                    "watchlist_match": "pending_review",
                    "weak_signal": True,
                    "source_type": "X_THREADS",
                    "truth_status": "unverified",
                    "confidence": "weak_signal",
                    "operator_review": "required",
                    "error": type(exc).__name__,
                })
        else:
            candidates.append({
                "title": f"X Handle: {handle}",
                "author": handle,
                "handle": handle,
                "theme": handle_info.get("category", "unknown"),
                "watchlist_match": "pending_review",
                "weak_signal": True,
                "source_type": "X_THREADS",
                "truth_status": "unverified",
                "confidence": "weak_signal",
                "operator_review": "required",
                "discovery_mode": "approved_list" if not dry_run else "dry_run",
            })

        if not dry_run:
            note_path = _write_x_note(handle_info, created_at)
            notes_created.append(note_path)

    payload = {
        "generated_at": created_at,
        "provider": "X_THREADS",
        "approved_handle_count": len(handles),
        "candidate_count": len(candidates),
        "notes_created": notes_created,
        "dry_run": dry_run,
        "autonomous_expansion": False,
        "bearer_token_configured": bool(bearer_token),
        "candidates": candidates,
        "safety": _safety(real_web=real_web),
    }
    if not dry_run:
        _write_json(INGESTION_OUTPUT_DIR / "latest_x_discovery.json", payload)
    return payload


# ---------------------------------------------------------------------------
# GitHub discovery (approved repos)
# ---------------------------------------------------------------------------

def run_github_ingestion_discovery(*, dry_run: bool = False) -> dict[str, Any]:
    """Discover GitHub repos from approved query list. Writes notes to GITHUB/ folder."""
    repos = load_approved_github_repos()
    created_at = _now_iso()
    notes_created: list[str] = []
    candidates: list[dict[str, Any]] = []
    real_web = False

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "Hermes-Research-Discovery/1.0",
    }
    gh_token = os.environ.get("HERMES_GITHUB_TOKEN")
    if gh_token:
        headers["Authorization"] = f"Bearer {gh_token}"

    for repo_query in repos:
        query_text = repo_query.get("query", "")
        try:
            params = urllib.parse.urlencode({"q": query_text, "per_page": 3, "sort": "stars"})
            url = f"https://api.github.com/search/repositories?{params}"
            data = _safe_fetch_json(url, headers=headers, timeout=8)
            real_web = True
            for item in data.get("items", [])[:3]:
                repo_info = {
                    **item,
                    "query": query_text,
                    "category": repo_query.get("category", "unknown"),
                }
                candidates.append({
                    "title": f"GH: {item.get('full_name', 'unknown')}",
                    "full_name": item.get("full_name", ""),
                    "description": (item.get("description") or "")[:120],
                    "url": item.get("html_url", ""),
                    "stars": item.get("stargazers_count", 0),
                    "language": item.get("language", "unknown"),
                    "query": query_text,
                    "category": repo_query.get("category", "unknown"),
                    "source_type": "GITHUB",
                    "truth_status": "unverified",
                    "confidence": "weak_signal",
                    "operator_review": "required",
                })
                if not dry_run:
                    note_path = _write_github_note(repo_info, created_at)
                    notes_created.append(note_path)
        except urllib.error.URLError:
            # Network unavailable — write candidate from approved list
            candidate = {
                "title": f"GH Query: {query_text}",
                "query": query_text,
                "category": repo_query.get("category", "unknown"),
                "source_type": "GITHUB",
                "truth_status": "unverified",
                "confidence": "weak_signal",
                "operator_review": "required",
                "network_status": "SAFE_NETWORK_UNAVAILABLE",
            }
            candidates.append(candidate)
            if not dry_run:
                # Write placeholder note for the query
                note_path = _write_github_note({
                    "full_name": f"query/{_slug(query_text, 30)}",
                    "description": f"GitHub search query: {query_text}",
                    "html_url": "",
                    "query": query_text,
                    "category": repo_query.get("category", "unknown"),
                }, created_at)
                notes_created.append(note_path)
        except Exception:
            candidates.append({
                "title": f"GH Query: {query_text}",
                "query": query_text,
                "category": repo_query.get("category", "unknown"),
                "source_type": "GITHUB",
                "truth_status": "unverified",
                "network_status": "ERROR",
            })

    payload = {
        "generated_at": created_at,
        "provider": "GITHUB",
        "approved_query_count": len(repos),
        "candidate_count": len(candidates),
        "notes_created": notes_created,
        "dry_run": dry_run,
        "real_web_requests": real_web,
        "token_configured": bool(gh_token),
        "candidates": candidates,
        "safety": _safety(real_web=real_web),
    }
    if not dry_run:
        _write_json(INGESTION_OUTPUT_DIR / "latest_github_discovery.json", payload)
    return payload


# ---------------------------------------------------------------------------
# Polymarket discovery (public API)
# ---------------------------------------------------------------------------

def run_polymarket_discovery(*, dry_run: bool = False, max_markets: int = 10) -> dict[str, Any]:
    """Discover active Polymarket prediction markets from public API.

    Uses Polymarket public REST API (no auth required). Writes notes to POLYMARKET/ folder.
    """
    created_at = _now_iso()
    notes_created: list[str] = []
    candidates: list[dict[str, Any]] = []
    real_web = False

    try:
        # Polymarket public markets API (no auth needed)
        url = f"https://clob.polymarket.com/markets?active=true&limit={max_markets}"
        data = _safe_fetch_json(url, timeout=10)
        real_web = True
        markets = data if isinstance(data, list) else data.get("data", data.get("markets", []))
        for market in markets[:max_markets]:
            if not isinstance(market, dict):
                continue
            candidates.append({
                "title": f"PM: {str(market.get('question', 'Unknown'))[:80]}",
                "question": market.get("question", ""),
                "market_id": market.get("conditionId", market.get("id", "")),
                "volume": market.get("volume", market.get("volumeNum", "N/A")),
                "liquidity": market.get("liquidity", market.get("liquidityNum", "N/A")),
                "end_date": market.get("endDate", market.get("end_date", "")),
                "source_type": "POLYMARKET",
                "truth_status": "unverified",
                "confidence": "weak_signal",
                "operator_review": "required",
            })
            if not dry_run:
                note_path = _write_polymarket_note(market, created_at)
                notes_created.append(note_path)
    except urllib.error.URLError:
        candidates.append({
            "title": "Polymarket API unavailable",
            "source_type": "POLYMARKET",
            "network_status": "SAFE_NETWORK_UNAVAILABLE",
            "truth_status": "unverified",
        })
    except Exception as exc:
        candidates.append({
            "title": "Polymarket API error",
            "source_type": "POLYMARKET",
            "network_status": "ERROR",
            "error": type(exc).__name__,
            "truth_status": "unverified",
        })

    payload = {
        "generated_at": created_at,
        "provider": "POLYMARKET",
        "candidate_count": len(candidates),
        "notes_created": notes_created,
        "dry_run": dry_run,
        "real_web_requests": real_web,
        "candidates": candidates,
        "safety": _safety(real_web=real_web),
    }
    if not dry_run:
        _write_json(INGESTION_OUTPUT_DIR / "latest_polymarket_discovery.json", payload)
    return payload


# ---------------------------------------------------------------------------
# Combined real discovery
# ---------------------------------------------------------------------------

def run_all_real_ingestion(*, dry_run: bool = False, providers: list[str] | None = None) -> dict[str, Any]:
    """Run all approved real ingestion providers.

    Args:
        dry_run: If True, compute results but do not write notes or JSON outputs.
        providers: List of providers to run. None = all (YOUTUBE, X, GITHUB, POLYMARKET).
    """
    active = set(p.upper() for p in (providers or ["YOUTUBE", "X", "GITHUB", "POLYMARKET"]))
    results: dict[str, Any] = {"generated_at": _now_iso(), "dry_run": dry_run, "providers": {}}

    if "YOUTUBE" in active:
        results["providers"]["YOUTUBE"] = run_youtube_discovery(dry_run=dry_run)
    if "X" in active or "X_THREADS" in active:
        results["providers"]["X_THREADS"] = run_x_discovery(dry_run=dry_run)
    if "GITHUB" in active:
        results["providers"]["GITHUB"] = run_github_ingestion_discovery(dry_run=dry_run)
    if "POLYMARKET" in active:
        results["providers"]["POLYMARKET"] = run_polymarket_discovery(dry_run=dry_run)

    total_candidates = sum(
        p.get("candidate_count", 0) for p in results["providers"].values()
    )
    total_notes = sum(
        len(p.get("notes_created", [])) for p in results["providers"].values()
    )
    results["total_candidates"] = total_candidates
    results["total_notes_created"] = total_notes
    results["safety"] = _safety(real_web=any(
        p.get("real_web_requests", False) or p.get("api_key_configured", False)
        for p in results["providers"].values()
    ))
    return results


def real_ingestion_status() -> dict[str, Any]:
    """Check status of real ingestion registries and outputs."""
    outputs = {
        "latest_youtube_discovery.json": INGESTION_OUTPUT_DIR / "latest_youtube_discovery.json",
        "latest_x_discovery.json": INGESTION_OUTPUT_DIR / "latest_x_discovery.json",
        "latest_github_discovery.json": INGESTION_OUTPUT_DIR / "latest_github_discovery.json",
        "latest_polymarket_discovery.json": INGESTION_OUTPUT_DIR / "latest_polymarket_discovery.json",
        "approved_youtube_channels.json": APPROVED_YOUTUBE_CHANNELS_FILE,
        "approved_x_handles.json": APPROVED_X_HANDLES_FILE,
        "approved_github_repos.json": APPROVED_GITHUB_REPOS_FILE,
    }
    note_dirs = {
        "YOUTUBE": YOUTUBE_NOTES_DIR,
        "X_THREADS": X_NOTES_DIR,
        "GITHUB": GITHUB_NOTES_DIR,
        "POLYMARKET": POLYMARKET_NOTES_DIR,
    }
    env_keys = {
        "HERMES_YOUTUBE_API_KEY": "SET" if os.environ.get("HERMES_YOUTUBE_API_KEY") else "UNSET",
        "HERMES_X_BEARER_TOKEN": "SET" if os.environ.get("HERMES_X_BEARER_TOKEN") else "UNSET",
        "HERMES_GITHUB_TOKEN": "SET" if os.environ.get("HERMES_GITHUB_TOKEN") else "UNSET",
    }
    return {
        "status": "READY",
        "generated_at": _now_iso(),
        "env_keys": env_keys,
        "outputs": {
            name: {"exists": path.exists(), "path": str(path)}
            for name, path in outputs.items()
        },
        "note_directories": {
            name: {
                "path": str(d),
                "note_count": len(list(d.glob("*.md"))) if d.exists() else 0,
            }
            for name, d in note_dirs.items()
        },
        "safety": _safety(),
    }
