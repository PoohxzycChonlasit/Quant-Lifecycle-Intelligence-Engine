"""Mock-only external discovery provider interface for Hermes.

Phase 51B creates the provider contract and deterministic local discovery. It
does not perform network access, scraping, uncontrolled browsing, trust
promotion, replay execution, or trading runtime changes.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ET

from bridge_pipeline_gate import check_bridge_gate, compute_bridge_cluster_key, record_bridge_gate_decision
from discovery_query_cooldown import DISCOVERY_COOLDOWN_DIR
from hermes_external_watchlist import is_noise_query, watchlist_summary
from hermes_paths import HERMES, OBSIDIAN_VAULT
from ingestion_dedup_gate import INGESTION_GATE_DIR


SUPPORTED_SOURCE_TYPES = ["YOUTUBE", "GITHUB", "RSS", "BLOGS", "POLYMARKET"]
OUTPUT_DIR = HERMES / "outputs" / "external_watchlist"
CANDIDATES_FILE = OUTPUT_DIR / "latest_discovery_candidates.json"
DIGEST_FILE = OUTPUT_DIR / "latest_discovery_digest.json"
PROVIDER_STATUS_FILE = OUTPUT_DIR / "provider_status.json"
REAL_PROVIDER_STATUS_FILE = OUTPUT_DIR / "real_provider_status.json"
GITHUB_DISCOVERY_FILE = OUTPUT_DIR / "latest_github_discovery.json"
RSS_DISCOVERY_FILE = OUTPUT_DIR / "latest_rss_discovery.json"
RSS_FEED_STATUS_FILE = OUTPUT_DIR / "rss_feed_status.json"
RSS_DISCOVERY_DIGEST_FILE = OUTPUT_DIR / "latest_rss_discovery_digest.json"
APPROVED_RSS_FEEDS_FILE = OUTPUT_DIR / "approved_rss_feeds.json"
RSS_FEED_CANDIDATES_FILE = OUTPUT_DIR / "rss_feed_candidates.json"
RSS_FEED_APPROVAL_STATUS_FILE = OUTPUT_DIR / "rss_feed_approval_status.json"
APPROVED_RSS_FEEDS: list[str] = []

RSS_FEED_CANDIDATE_SEEDS = [
    {"name": "arXiv quant/stat/ml candidate", "url": "", "category": "PAPERS", "notes": "Placeholder for operator-reviewed arXiv RSS feed URL."},
    {"name": "official AI agent framework blog candidate", "url": "", "category": "AI_AGENT_FRAMEWORKS", "notes": "Placeholder for an official framework blog feed."},
    {"name": "official GitHub release feed candidate", "url": "", "category": "GITHUB", "notes": "Placeholder for operator-reviewed release feed URL."},
    {"name": "quant market structure blog candidate", "url": "", "category": "MARKET_STRUCTURE", "notes": "Placeholder for explicitly listed quant/market-structure blog feed."},
    {"name": "prediction market official source candidate", "url": "", "category": "PREDICTION_MARKETS", "notes": "Placeholder for official prediction-market source if available."},
]


@dataclass(frozen=True)
class DiscoveryCandidate:
    title: str
    source_type: str
    priority: str
    category: str
    query: str
    provider_url: str
    trust_status: str = "CANDIDATE_SOURCE"
    truth_status: str = "unverified"
    confidence: str = "weak_signal"
    operator_review: str = "required"
    discovery_provider: str = "MOCK"
    no_autonomous_browsing: bool = True
    no_autonomous_truth_promotion: bool = True
    note_path: str = ""


@dataclass(frozen=True)
class ProviderResult:
    provider: str
    query: str
    priority: str
    category: str
    candidates: list[DiscoveryCandidate]
    blocked_by_noise_filter: int = 0
    network_status: str = "OK"
    error: str = ""


@dataclass(frozen=True)
class DiscoveryRunSummary:
    generated_at: str
    provider: str
    priority_filter: str | None
    candidate_count: int
    blocked_by_noise_filter: int
    priority_distribution: dict[str, int]
    candidates: list[dict[str, Any]]
    safety: dict[str, bool]


class BaseDiscoveryProvider:
    name = "BASE"
    supported_source_types = SUPPORTED_SOURCE_TYPES

    def discover(self, queries: list[dict[str, Any]]) -> list[ProviderResult]:
        raise NotImplementedError("Discovery providers must implement discover().")


class MockDiscoveryProvider(BaseDiscoveryProvider):
    name = "MOCK"

    def discover(self, queries: list[dict[str, Any]]) -> list[ProviderResult]:
        results: list[ProviderResult] = []
        for query in sorted(queries, key=lambda item: (item.get("priority", ""), item.get("category", ""), item.get("query", ""))):
            if is_noise_query(query.get("query", "")):
                results.append(
                    ProviderResult(
                        provider=self.name,
                        query=query.get("query", ""),
                        priority=query.get("priority", ""),
                        category=query.get("category", ""),
                        candidates=[],
                        blocked_by_noise_filter=1,
                    )
                )
                continue
            source_type = _source_type_for(query)
            title = _candidate_title(query.get("query", ""), source_type)
            candidate = DiscoveryCandidate(
                title=title,
                source_type=source_type,
                priority=query.get("priority", ""),
                category=query.get("category", ""),
                query=query.get("query", ""),
                provider_url=f"mock://{_slug(query.get('priority', 'P?'))}/{_slug(query.get('query', 'untitled'))}",
            )
            results.append(
                ProviderResult(
                    provider=self.name,
                    query=query.get("query", ""),
                    priority=query.get("priority", ""),
                    category=query.get("category", ""),
                    candidates=[candidate],
                )
            )
        return results


def _default_fetch_json(url: str, headers: dict[str, str], timeout: int) -> dict[str, Any]:
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8", errors="replace"))


def _default_fetch_text(url: str, headers: dict[str, str], timeout: int) -> str:
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")


class GitHubDiscoveryProvider(BaseDiscoveryProvider):
    name = "GITHUB"

    def __init__(
        self,
        *,
        max_results: int = 3,
        timeout_seconds: int = 8,
        fetch_json: Any | None = None,
    ) -> None:
        self.max_results = max(1, min(max_results, 10))
        self.timeout_seconds = timeout_seconds
        self.fetch_json = fetch_json or _default_fetch_json
        self.headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "Hermes-Research-Discovery/1.0",
        }

    def build_search_url(self, query: str) -> str:
        params = urllib.parse.urlencode({
            "q": query,
            "per_page": self.max_results,
        })
        return f"https://api.github.com/search/repositories?{params}"

    def discover(self, queries: list[dict[str, Any]]) -> list[ProviderResult]:
        results: list[ProviderResult] = []
        for query in queries:
            query_text = query.get("query", "")
            if is_noise_query(query_text):
                results.append(self._blocked_result(query, 1))
                continue
            try:
                payload = self.fetch_json(self.build_search_url(query_text), self.headers, self.timeout_seconds)
            except Exception as exc:
                results.append(self._network_unavailable(query, exc))
                continue
            candidates: list[DiscoveryCandidate] = []
            blocked = 0
            for item in payload.get("items", [])[: self.max_results]:
                title = str(item.get("full_name") or item.get("name") or query_text)
                description = str(item.get("description") or "")
                url = str(item.get("html_url") or "")
                if is_noise_query(f"{title} {description}"):
                    blocked += 1
                    continue
                candidates.append(
                    DiscoveryCandidate(
                        title=title,
                        source_type="GITHUB",
                        priority=query.get("priority", ""),
                        category=query.get("category", ""),
                        query=query_text,
                        provider_url=url,
                        discovery_provider=self.name,
                    )
                )
            results.append(
                ProviderResult(
                    provider=self.name,
                    query=query_text,
                    priority=query.get("priority", ""),
                    category=query.get("category", ""),
                    candidates=candidates,
                    blocked_by_noise_filter=blocked,
                )
            )
        return results

    def _blocked_result(self, query: dict[str, Any], blocked: int) -> ProviderResult:
        return ProviderResult(
            provider=self.name,
            query=query.get("query", ""),
            priority=query.get("priority", ""),
            category=query.get("category", ""),
            candidates=[],
            blocked_by_noise_filter=blocked,
        )

    def _network_unavailable(self, query: dict[str, Any], exc: Exception) -> ProviderResult:
        return ProviderResult(
            provider=self.name,
            query=query.get("query", ""),
            priority=query.get("priority", ""),
            category=query.get("category", ""),
            candidates=[],
            network_status="SAFE_NETWORK_UNAVAILABLE",
            error=type(exc).__name__,
        )


class RSSDiscoveryProvider(BaseDiscoveryProvider):
    name = "RSS"

    def __init__(
        self,
        *,
        approved_feed_urls: list[str] | None = None,
        max_entries_per_feed: int = 5,
        timeout_seconds: int = 8,
        fetch_text: Any | None = None,
    ) -> None:
        self.approved_feed_urls = list(approved_feed_urls or [])
        self.max_entries_per_feed = max(1, min(max_entries_per_feed, 10))
        self.timeout_seconds = timeout_seconds
        self.fetch_text = fetch_text or _default_fetch_text
        self.headers = {"User-Agent": "Hermes-Research-Discovery/1.0"}

    def discover(self, queries: list[dict[str, Any]]) -> list[ProviderResult]:
        if not self.approved_feed_urls:
            return [
                ProviderResult(
                    provider=self.name,
                    query="approved_rss_feeds",
                    priority="",
                    category="rss",
                    candidates=[],
                    network_status="NO_APPROVED_FEEDS",
                )
            ]
        query = queries[0] if queries else {"query": "rss discovery", "priority": "P1", "category": "rss"}
        candidates: list[DiscoveryCandidate] = []
        blocked = 0
        for feed_url in self.approved_feed_urls:
            try:
                xml_text = self.fetch_text(feed_url, self.headers, self.timeout_seconds)
            except Exception as exc:
                return [
                    ProviderResult(
                        provider=self.name,
                        query=query.get("query", "rss discovery"),
                        priority=query.get("priority", ""),
                        category=query.get("category", "rss"),
                        candidates=[],
                        network_status="SAFE_NETWORK_UNAVAILABLE",
                        error=type(exc).__name__,
                    )
                ]
            entries = self._entries(xml_text)[: self.max_entries_per_feed]
            for entry in entries:
                title = entry.get("title", "Untitled RSS Entry")
                link = entry.get("link", feed_url)
                description = entry.get("description", "")
                if is_noise_query(f"{title} {description}"):
                    blocked += 1
                    continue
                candidates.append(
                    DiscoveryCandidate(
                        title=title,
                        source_type="RSS",
                        priority=query.get("priority", "P1"),
                        category=query.get("category", "rss"),
                        query=query.get("query", "rss discovery"),
                        provider_url=link,
                        discovery_provider=self.name,
                    )
                )
        return [
            ProviderResult(
                provider=self.name,
                query=query.get("query", "rss discovery"),
                priority=query.get("priority", "P1"),
                category=query.get("category", "rss"),
                candidates=candidates,
                blocked_by_noise_filter=blocked,
            )
        ]

    def _entries(self, xml_text: str) -> list[dict[str, str]]:
        root = ET.fromstring(xml_text)
        entries: list[dict[str, str]] = []
        for item in root.findall(".//item"):
            entries.append({
                "title": item.findtext("title") or "Untitled RSS Entry",
                "link": item.findtext("link") or "",
                "description": item.findtext("description") or "",
            })
        if entries:
            return entries
        for item in root.findall(".//{http://www.w3.org/2005/Atom}entry"):
            link_el = item.find("{http://www.w3.org/2005/Atom}link")
            entries.append({
                "title": item.findtext("{http://www.w3.org/2005/Atom}title") or "Untitled RSS Entry",
                "link": link_el.attrib.get("href", "") if link_el is not None else "",
                "description": item.findtext("{http://www.w3.org/2005/Atom}summary") or "",
            })
        return entries


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _safety(*, real_web_requests_performed: bool = False) -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "real_web_requests_performed": real_web_requests_performed,
        "autonomous_browsing_enabled": False,
        "autonomous_trading_enabled": False,
        "autonomous_replay_execution_enabled": False,
        "autonomous_truth_mutation_enabled": False,
        "secrets_exposed": False,
        "replay_trading_runtime_executed": False,
    }


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, default=str), encoding="utf-8")


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _slug(text: str, limit: int = 80) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", text.strip()).strip("_").upper()
    return slug[:limit] or "UNTITLED"


def _short_id(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]


def _normalize_url(url: str) -> str:
    return url.strip()


def _rss_watchlist_docs() -> dict[str, str]:
    return {
        "APPROVED_RSS_FEEDS.md": "\n".join([
            "# Approved RSS Feeds",
            "",
            "status: registry_placeholder",
            "trust_status: CANDIDATE_SOURCE",
            "truth_status: unverified",
            "operator_review: required",
            "",
            "No default feeds are trusted automatically. Add feeds with `--rss-add-feed` after operator review.",
            "",
        ]),
        "RSS_DISCOVERY_POLICY.md": "\n".join([
            "# RSS Discovery Policy",
            "",
            "RSS discovery may read only URLs present in the approved RSS feed registry.",
            "",
            "- No arbitrary URL crawling.",
            "- No HTML scraping.",
            "- No X/Twitter scraping.",
            "- No YouTube scraping.",
            "- Operator review required for every feed and candidate.",
            "",
        ]),
        "RSS_SOURCE_REVIEW_MODEL.md": "\n".join([
            "# RSS Source Review Model",
            "",
            "Every feed remains CANDIDATE_SOURCE until reviewed by the operator.",
            "",
            "Required metadata:",
            "- name",
            "- url",
            "- category",
            "- trust_status: CANDIDATE_SOURCE",
            "- truth_status: unverified",
            "- operator_review: required",
            "",
        ]),
        "RSS_FEED_CANDIDATES.md": "\n".join([
            "# RSS Feed Candidates",
            "",
            "status: candidate_registry",
            "operator_review: required",
            "",
            "Candidate categories:",
            "- arXiv quant/stat/ml",
            "- official AI/agent framework blogs",
            "- official GitHub release feeds",
            "- quant/market-structure blogs",
            "- prediction market / Polymarket official sources if available",
            "",
            "No candidate is approved, fetched, or trusted by default.",
            "",
        ]),
        "RSS_FEED_APPROVAL_WORKFLOW.md": "\n".join([
            "# RSS Feed Approval Workflow",
            "",
            "1. List candidate feeds.",
            "2. Operator verifies source ownership and feed URL outside autonomous execution.",
            "3. Operator approves by explicit command.",
            "4. Approved feeds enter the approved RSS feed registry.",
            "",
            "Approval does not imply truth, trust, or FACT promotion.",
            "",
        ]),
        "RSS_FEED_REJECTION_RULES.md": "\n".join([
            "# RSS Feed Rejection Rules",
            "",
            "Reject feeds when source ownership is unclear, URL quality is weak, content is promotional, or the source is not aligned with research-only governance.",
            "",
            "Rejected feeds are retained with reason for auditability.",
            "",
        ]),
    }


def ensure_rss_feed_registry(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    watchlists = Path(vault_root) / "50_EXTERNAL_RESEARCH" / "WATCHLISTS"
    watchlists.mkdir(parents=True, exist_ok=True)
    for filename, text in _rss_watchlist_docs().items():
        path = watchlists / filename
        if not path.exists():
            path.write_text(text, encoding="utf-8")
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    return {"watchlists": str(watchlists), "output_dir": str(output_dir), "safety": _safety()}


def _load_rss_feeds(output_dir: Path) -> list[dict[str, Any]]:
    return list(_read_json(Path(output_dir) / "approved_rss_feeds.json").get("feeds", []))


def _write_rss_feeds(output_dir: Path, feeds: list[dict[str, Any]]) -> dict[str, Any]:
    payload = {
        "generated_at": _now_iso(),
        "feed_count": len(feeds),
        "feeds": sorted(feeds, key=lambda item: (item.get("category", ""), item.get("name", ""), item.get("url", ""))),
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "approved_rss_feeds.json", payload)
    return payload


def _rss_feed_record(*, name: str, url: str, category: str, created_at: str | None = None) -> dict[str, Any]:
    return {
        "name": name.strip(),
        "url": _normalize_url(url),
        "category": category.strip().upper(),
        "status": "APPROVED_RSS_FEED",
        "trust_status": "CANDIDATE_SOURCE",
        "truth_status": "unverified",
        "confidence": "weak_signal",
        "operator_review": "required",
        "auto_trust": False,
        "auto_fact": False,
        "auto_proposal": False,
        "created_at": created_at or _now_iso(),
    }


def _rss_candidate_record(
    *,
    name: str,
    url: str = "",
    category: str,
    notes: str = "",
    created_at: str | None = None,
) -> dict[str, Any]:
    return {
        "name": name.strip(),
        "url": _normalize_url(url),
        "category": category.strip().upper(),
        "notes": notes,
        "status": "CANDIDATE_FEED",
        "review_status": "NEEDS_OPERATOR_REVIEW",
        "trust_status": "CANDIDATE_SOURCE",
        "truth_status": "unverified",
        "operator_review": "required",
        "auto_trust": False,
        "auto_approval": False,
        "auto_fetch": False,
        "created_at": created_at or _now_iso(),
    }


def _default_rss_candidates() -> list[dict[str, Any]]:
    return [
        _rss_candidate_record(
            name=item["name"],
            url=item["url"],
            category=item["category"],
            notes=item["notes"],
            created_at="seeded",
        )
        for item in RSS_FEED_CANDIDATE_SEEDS
    ]


def _load_rss_candidates(output_dir: Path) -> list[dict[str, Any]]:
    loaded = _read_json(Path(output_dir) / "rss_feed_candidates.json").get("candidates", [])
    if not loaded:
        return _default_rss_candidates()
    return list(loaded)


def _load_rejected_rss_feeds(output_dir: Path) -> list[dict[str, Any]]:
    return list(_read_json(Path(output_dir) / "rss_feed_approval_status.json").get("rejected_feeds", []))


def _write_rss_candidates(output_dir: Path, candidates: list[dict[str, Any]]) -> dict[str, Any]:
    payload = {
        "generated_at": _now_iso(),
        "candidate_count": len(candidates),
        "candidates": sorted(candidates, key=lambda item: (item.get("category", ""), item.get("name", ""))),
        "network_fetch_performed": False,
        "autonomous_approval_enabled": False,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "rss_feed_candidates.json", payload)
    return payload


def _write_rss_approval_status(
    output_dir: Path,
    *,
    approved_feeds: list[dict[str, Any]],
    rejected_feeds: list[dict[str, Any]],
) -> dict[str, Any]:
    payload = {
        "generated_at": _now_iso(),
        "approved_count": len(approved_feeds),
        "rejected_count": len(rejected_feeds),
        "approved_feeds": approved_feeds,
        "rejected_feeds": rejected_feeds,
        "network_fetch_performed": False,
        "autonomous_approval_enabled": False,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "rss_feed_approval_status.json", payload)
    return payload


def rss_feed_candidates(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    ensure_rss_feed_registry(vault_root=Path(vault_root), output_dir=Path(output_dir))
    candidates = _load_rss_candidates(Path(output_dir))
    payload = _write_rss_candidates(Path(output_dir), candidates)
    approved = _load_rss_feeds(Path(output_dir))
    rejected = _load_rejected_rss_feeds(Path(output_dir))
    _write_rss_approval_status(Path(output_dir), approved_feeds=approved, rejected_feeds=rejected)
    return payload


def add_rss_feed_candidate(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    name: str,
    url: str,
    category: str,
    notes: str = "",
) -> dict[str, Any]:
    rss_feed_candidates(vault_root=Path(vault_root), output_dir=Path(output_dir))
    candidates = _load_rss_candidates(Path(output_dir))
    duplicate = any(item.get("name", "").lower() == name.strip().lower() for item in candidates)
    record = _rss_candidate_record(name=name, url=url, category=category, notes=notes)
    if not duplicate:
        candidates.append(record)
    _write_rss_candidates(Path(output_dir), candidates)
    return {**record, "duplicate_skipped": duplicate, "safety": _safety()}


def _find_rss_candidate(candidates: list[dict[str, Any]], name: str) -> dict[str, Any] | None:
    wanted = name.strip().lower()
    for candidate in candidates:
        if candidate.get("name", "").strip().lower() == wanted:
            return candidate
    return None


def approve_rss_feed(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    name: str,
) -> dict[str, Any]:
    rss_feed_candidates(vault_root=Path(vault_root), output_dir=Path(output_dir))
    candidates = _load_rss_candidates(Path(output_dir))
    candidate = _find_rss_candidate(candidates, name)
    if candidate is None:
        result = {"status": "CANDIDATE_NOT_FOUND", "name": name, "autonomous_approval_enabled": False, "safety": _safety()}
        _write_rss_approval_status(Path(output_dir), approved_feeds=_load_rss_feeds(Path(output_dir)), rejected_feeds=_load_rejected_rss_feeds(Path(output_dir)))
        return result
    url = candidate.get("url", "")
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        result = {
            "status": "NEEDS_FEED_URL",
            "name": candidate.get("name"),
            "reason": "Candidate has no operator-verified http(s) RSS URL.",
            "autonomous_approval_enabled": False,
            "safety": _safety(),
        }
        _write_rss_approval_status(Path(output_dir), approved_feeds=_load_rss_feeds(Path(output_dir)), rejected_feeds=_load_rejected_rss_feeds(Path(output_dir)))
        return result
    approved = add_rss_feed(
        vault_root=Path(vault_root),
        output_dir=Path(output_dir),
        name=candidate.get("name", name),
        url=url,
        category=candidate.get("category", "RSS"),
    )
    feeds = _load_rss_feeds(Path(output_dir))
    rejected = _load_rejected_rss_feeds(Path(output_dir))
    _write_rss_approval_status(Path(output_dir), approved_feeds=feeds, rejected_feeds=rejected)
    return {**approved, "autonomous_approval_enabled": False}


def reject_rss_feed(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    name: str,
    reason: str,
) -> dict[str, Any]:
    rss_feed_candidates(vault_root=Path(vault_root), output_dir=Path(output_dir))
    candidates = _load_rss_candidates(Path(output_dir))
    candidate = _find_rss_candidate(candidates, name) or {"name": name, "url": "", "category": "UNKNOWN"}
    rejected = _load_rejected_rss_feeds(Path(output_dir))
    duplicate = any(item.get("name", "").lower() == name.strip().lower() for item in rejected)
    record = {
        "name": candidate.get("name", name),
        "url": candidate.get("url", ""),
        "category": candidate.get("category", "UNKNOWN"),
        "status": "REJECTED_RSS_FEED",
        "reason": reason,
        "rejected_at": _now_iso(),
        "network_fetch_performed": False,
        "autonomous_approval_enabled": False,
    }
    if not duplicate:
        rejected.append(record)
    _write_rss_approval_status(Path(output_dir), approved_feeds=_load_rss_feeds(Path(output_dir)), rejected_feeds=rejected)
    return {**record, "duplicate_skipped": duplicate, "safety": _safety()}


def rss_feed_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    ensure_rss_feed_registry(vault_root=Path(vault_root), output_dir=Path(output_dir))
    feeds = _load_rss_feeds(Path(output_dir))
    _write_rss_feeds(Path(output_dir), feeds)
    categories: dict[str, int] = {}
    for feed in feeds:
        categories[feed.get("category", "UNKNOWN")] = categories.get(feed.get("category", "UNKNOWN"), 0) + 1
    payload = {
        "status": "READY",
        "generated_at": _now_iso(),
        "feed_count": len(feeds),
        "category_distribution": categories,
        "trust_status_default": "CANDIDATE_SOURCE",
        "truth_status_default": "unverified",
        "operator_review": "required",
        "arbitrary_url_crawling_enabled": False,
        "html_scraping_enabled": False,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "rss_feed_status.json", payload)
    return payload


def add_rss_feed(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    name: str,
    url: str,
    category: str,
) -> dict[str, Any]:
    ensure_rss_feed_registry(vault_root=Path(vault_root), output_dir=Path(output_dir))
    normalized_url = _normalize_url(url)
    parsed = urllib.parse.urlparse(normalized_url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("RSS feed URL must use http or https.")
    feeds = _load_rss_feeds(Path(output_dir))
    duplicate = any(feed.get("url") == normalized_url for feed in feeds)
    record = _rss_feed_record(name=name, url=normalized_url, category=category)
    if not duplicate:
        feeds.append(record)
    _write_rss_feeds(Path(output_dir), feeds)
    rss_feed_status(vault_root=Path(vault_root), output_dir=Path(output_dir))
    return {**record, "duplicate_skipped": duplicate, "safety": _safety()}


def is_approved_rss_feed_url(url: str, *, output_dir: Path = OUTPUT_DIR) -> bool:
    normalized_url = _normalize_url(url)
    return any(feed.get("url") == normalized_url for feed in _load_rss_feeds(Path(output_dir)))


def _source_type_for(query: dict[str, Any]) -> str:
    category = query.get("category", "")
    text = query.get("query", "").lower()
    if "github" in text or "agent" in text or "workflow" in category:
        return "GITHUB"
    if "youtube" in text or "moon dev" in text:
        return "YOUTUBE"
    if "polymarket" in text or "prediction market" in text:
        return "POLYMARKET"
    if "weather" in category or "rss" in text:
        return "RSS"
    return "BLOGS"


def _candidate_title(query: str, source_type: str) -> str:
    readable = query.title()
    return f"Mock {source_type.title()} Discovery: {readable}"


def _candidate_note_text(candidate: DiscoveryCandidate, created_at: str) -> str:
    return "\n".join([
        f"# {candidate.title}",
        "",
        f"created_at: {created_at}",
        "status: DRAFT",
        "trust_status: CANDIDATE_SOURCE",
        "truth_status: unverified",
        "confidence: weak_signal",
        "operator_review: required",
        f"discovery_provider: {candidate.discovery_provider}",
        "no_autonomous_browsing: true",
        "no_autonomous_truth_promotion: true",
        f"source_type: {candidate.source_type}",
        f"priority: {candidate.priority}",
        f"category: {candidate.category}",
        f"query: {candidate.query}",
        f"provider_url: {candidate.provider_url}",
        "",
        "## Discovery Candidate",
        "",
        "Mock/local discovery candidate generated from an approved watchlist query.",
        "",
        "## Governance",
        "",
        "- Operator review required.",
        "- No auto trust.",
        "- No FACT promotion.",
        "- No trading authority.",
        "- No replay execution.",
        "- Real providers are explicit operator-run only.",
        "",
    ])


def _candidate_note_path(vault_root: Path, candidate: DiscoveryCandidate) -> Path:
    root = Path(vault_root) / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates"
    root.mkdir(parents=True, exist_ok=True)
    filename = f"DISCOVERY-{candidate.discovery_provider}-{candidate.priority}-{_slug(candidate.query, 56)}-{_short_id(candidate.provider_url or candidate.query)}.md"
    return root / filename


def discovery_provider_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    (Path(vault_root) / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates").mkdir(parents=True, exist_ok=True)
    payload = {
        "status": "READY",
        "generated_at": _now_iso(),
        "active_provider": "MOCK",
        "supported_source_types": SUPPORTED_SOURCE_TYPES,
        "real_providers": ["GITHUB", "RSS"],
        "real_web_requests_enabled": False,
        "autonomous_browsing_enabled": False,
        "provider_contract": ["BaseDiscoveryProvider", "MockDiscoveryProvider", "GitHubDiscoveryProvider", "RSSDiscoveryProvider", "ProviderResult", "DiscoveryCandidate", "DiscoveryRunSummary"],
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "provider_status.json", payload)
    return payload


def real_provider_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    (Path(vault_root) / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates").mkdir(parents=True, exist_ok=True)
    payload = {
        "status": "READY",
        "generated_at": _now_iso(),
        "github_provider": "AVAILABLE_EXPLICIT_ONLY",
        "rss_provider": "AVAILABLE_EXPLICIT_ONLY",
        "github_public_search_only": True,
        "github_authentication_required": False,
        "approved_rss_feed_count": len(APPROVED_RSS_FEEDS),
        "x_twitter_scraping_enabled": False,
        "youtube_scraping_enabled": False,
        "browser_automation_enabled": False,
        "autonomous_real_provider_execution_enabled": False,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "real_provider_status.json", payload)
    return payload


def _approved_queries(output_dir: Path, priority: str | None = None, vault_root: Path = OBSIDIAN_VAULT) -> list[dict[str, Any]]:
    summary = watchlist_summary(vault_root=Path(vault_root), output_dir=Path(output_dir))
    queries = list(summary.get("queries", []))
    if priority:
        wanted = priority.upper()
        queries = [item for item in queries if item.get("priority") == wanted]
    return queries


def run_mock_discovery(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    priority: str | None = None,
    max_candidates: int = 40,
    gate_state_dir: Path = INGESTION_GATE_DIR,
    cooldown_registry_dir: Path = DISCOVERY_COOLDOWN_DIR,
    decisions_dir: Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    provider = MockDiscoveryProvider()
    queries = _approved_queries(Path(output_dir), priority=priority, vault_root=Path(vault_root))
    results = provider.discover(queries)
    created_at = _now_iso()
    candidates: list[dict[str, Any]] = []
    gate_decisions: list[dict[str, Any]] = []
    gate_blocked = 0
    blocked = 0
    priority_distribution = {"P0": 0, "P1": 0, "P2": 0}
    for result in results:
        blocked += result.blocked_by_noise_filter
        for candidate in result.candidates:
            if len(candidates) >= max_candidates:
                break
            gate = check_bridge_gate(
                item_type="discovery_candidate",
                cluster_key=compute_bridge_cluster_key(candidate.title, candidate.query, candidate.provider_url),
                source_type=candidate.source_type,
                title=candidate.title,
                url=candidate.provider_url,
                query=candidate.query,
                batch_id=candidate.category,
                representative_key=candidate.title,
                vault_dir=Path(vault_root),
                gate_state_dir=Path(gate_state_dir),
                cooldown_registry_dir=Path(cooldown_registry_dir),
            )
            gate_decisions.append(gate)
            if gate["action"] == "SKIP":
                gate_blocked += 1
                record_bridge_gate_decision(gate, decisions_dir=decisions_dir, dry_run=dry_run)
                continue
            note_path = (
                Path(vault_root)
                / "50_EXTERNAL_RESEARCH"
                / "INGESTION_QUEUE"
                / "discovery_candidates"
                / f"DISCOVERY-{candidate.discovery_provider}-{candidate.priority}-{_slug(candidate.query, 56)}-{_short_id(candidate.provider_url or candidate.query)}.md"
                if dry_run
                else _candidate_note_path(Path(vault_root), candidate)
            )
            materialized = DiscoveryCandidate(**{**asdict(candidate), "note_path": str(note_path)})
            if dry_run:
                record_bridge_gate_decision(gate, decisions_dir=decisions_dir, dry_run=True, record_allowed=True)
            else:
                note_path.write_text(_candidate_note_text(materialized, created_at), encoding="utf-8")
            item = asdict(materialized)
            candidates.append(item)
            priority_distribution[item["priority"]] = priority_distribution.get(item["priority"], 0) + 1
    payload = asdict(
        DiscoveryRunSummary(
            generated_at=created_at,
            provider=provider.name,
            priority_filter=priority.upper() if priority else None,
            candidate_count=len(candidates),
            blocked_by_noise_filter=blocked,
            priority_distribution=priority_distribution,
            candidates=candidates,
            safety=_safety(),
        )
    )
    payload["bridge_gate_dry_run"] = dry_run
    payload["bridge_gate_checked_count"] = len(gate_decisions)
    payload["bridge_gate_blocked_count"] = gate_blocked
    payload["bridge_gate_allowed_count"] = len(gate_decisions) - gate_blocked
    payload["bridge_gate_decisions"] = [
        {
            "item_type": item.get("item_type"),
            "cluster_key": item.get("cluster_key"),
            "decision": item.get("decision"),
            "action": item.get("action"),
            "blocked_by": item.get("blocked_by"),
            "reason": item.get("reason"),
        }
        for item in gate_decisions
    ]
    if not dry_run:
        _write_json(Path(output_dir) / "latest_discovery_candidates.json", payload)
        build_discovery_digest(summary=payload, output_dir=Path(output_dir))
        discovery_provider_status(vault_root=Path(vault_root), output_dir=Path(output_dir))
    return payload


def _run_provider_results(
    *,
    provider: BaseDiscoveryProvider,
    results: list[ProviderResult],
    vault_root: Path,
    output_dir: Path,
    priority: str | None,
    output_filename: str,
    gate_state_dir: Path = INGESTION_GATE_DIR,
    cooldown_registry_dir: Path = DISCOVERY_COOLDOWN_DIR,
    decisions_dir: Path | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    created_at = _now_iso()
    candidates: list[dict[str, Any]] = []
    gate_decisions: list[dict[str, Any]] = []
    gate_blocked = 0
    blocked = 0
    network_statuses: list[str] = []
    priority_distribution = {"P0": 0, "P1": 0, "P2": 0}
    for result in results:
        blocked += result.blocked_by_noise_filter
        network_statuses.append(result.network_status)
        for candidate in result.candidates:
            gate = check_bridge_gate(
                item_type="discovery_candidate",
                cluster_key=compute_bridge_cluster_key(candidate.title, candidate.query, candidate.provider_url),
                source_type=candidate.source_type,
                title=candidate.title,
                url=candidate.provider_url,
                query=candidate.query,
                batch_id=candidate.category,
                representative_key=candidate.title,
                vault_dir=Path(vault_root),
                gate_state_dir=Path(gate_state_dir),
                cooldown_registry_dir=Path(cooldown_registry_dir),
            )
            gate_decisions.append(gate)
            if gate["action"] == "SKIP":
                gate_blocked += 1
                record_bridge_gate_decision(gate, decisions_dir=decisions_dir, dry_run=dry_run)
                continue
            note_path = (
                Path(vault_root)
                / "50_EXTERNAL_RESEARCH"
                / "INGESTION_QUEUE"
                / "discovery_candidates"
                / f"DISCOVERY-{candidate.discovery_provider}-{candidate.priority}-{_slug(candidate.query, 56)}-{_short_id(candidate.provider_url or candidate.query)}.md"
                if dry_run
                else _candidate_note_path(vault_root, candidate)
            )
            materialized = DiscoveryCandidate(**{**asdict(candidate), "note_path": str(note_path)})
            if dry_run:
                record_bridge_gate_decision(gate, decisions_dir=decisions_dir, dry_run=True, record_allowed=True)
            else:
                note_path.write_text(_candidate_note_text(materialized, created_at), encoding="utf-8")
            item = asdict(materialized)
            candidates.append(item)
            priority_distribution[item["priority"]] = priority_distribution.get(item["priority"], 0) + 1
    status = "OK"
    if candidates:
        status = "OK"
    elif "SAFE_NETWORK_UNAVAILABLE" in network_statuses:
        status = "SAFE_NETWORK_UNAVAILABLE"
    elif "NO_APPROVED_FEEDS" in network_statuses:
        status = "NO_APPROVED_FEEDS"
    real_web_performed = provider.name in {"GITHUB", "RSS"} and "OK" in network_statuses
    payload = {
        "status": status,
        "generated_at": created_at,
        "provider": provider.name,
        "priority_filter": priority.upper() if priority else None,
        "candidate_count": len(candidates),
        "blocked_by_noise_filter": blocked,
        "network_statuses": network_statuses,
        "priority_distribution": priority_distribution,
        "candidates": candidates,
        "bridge_gate_dry_run": dry_run,
        "bridge_gate_checked_count": len(gate_decisions),
        "bridge_gate_blocked_count": gate_blocked,
        "bridge_gate_allowed_count": len(gate_decisions) - gate_blocked,
        "bridge_gate_decisions": [
            {
                "item_type": item.get("item_type"),
                "cluster_key": item.get("cluster_key"),
                "decision": item.get("decision"),
                "action": item.get("action"),
                "blocked_by": item.get("blocked_by"),
                "reason": item.get("reason"),
            }
            for item in gate_decisions
        ],
        "safety": _safety(real_web_requests_performed=real_web_performed),
    }
    if not dry_run:
        _write_json(output_dir / output_filename, payload)
        _write_json(output_dir / "latest_discovery_candidates.json", payload)
        build_discovery_digest(summary=payload, output_dir=output_dir)
        real_provider_status(vault_root=vault_root, output_dir=output_dir)
    return payload


def run_real_discovery(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    provider_name: str,
    priority: str | None = None,
    max_queries: int = 5,
    github_fetch_json: Any | None = None,
    rss_fetch_text: Any | None = None,
    approved_rss_feeds: list[str] | None = None,
) -> dict[str, Any]:
    provider_key = provider_name.strip().upper()
    queries = _approved_queries(Path(output_dir), priority=priority, vault_root=Path(vault_root))[:max_queries]
    if provider_key == "GITHUB":
        provider: BaseDiscoveryProvider = GitHubDiscoveryProvider(fetch_json=github_fetch_json)
        results = provider.discover(queries)
        return _run_provider_results(
            provider=provider,
            results=results,
            vault_root=Path(vault_root),
            output_dir=Path(output_dir),
            priority=priority,
            output_filename="latest_github_discovery.json",
        )
    if provider_key == "RSS":
        registry_feeds = [feed["url"] for feed in _load_rss_feeds(Path(output_dir))]
        provider = RSSDiscoveryProvider(
            approved_feed_urls=approved_rss_feeds if approved_rss_feeds is not None else registry_feeds,
            fetch_text=rss_fetch_text,
        )
        results = provider.discover(queries[:1])
        return _run_provider_results(
            provider=provider,
            results=results,
            vault_root=Path(vault_root),
            output_dir=Path(output_dir),
            priority=priority,
            output_filename="latest_rss_discovery.json",
        )
    raise ValueError(f"Unsupported real discovery provider: {provider_name}")


def run_rss_discovery(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    rss_fetch_text: Any | None = None,
    max_feeds: int = 5,
    max_entries_per_feed: int = 5,
) -> dict[str, Any]:
    rss_feed_status(vault_root=Path(vault_root), output_dir=Path(output_dir))
    feeds = _load_rss_feeds(Path(output_dir))[:max_feeds]
    provider = RSSDiscoveryProvider(
        approved_feed_urls=[feed["url"] for feed in feeds],
        max_entries_per_feed=max_entries_per_feed,
        fetch_text=rss_fetch_text,
    )
    queries = [
        {
            "query": feed.get("name", "rss discovery"),
            "priority": "P1",
            "category": feed.get("category", "RSS"),
        }
        for feed in feeds[:1]
    ]
    results = provider.discover(queries)
    return _run_provider_results(
        provider=provider,
        results=results,
        vault_root=Path(vault_root),
        output_dir=Path(output_dir),
        priority=None,
        output_filename="latest_rss_discovery.json",
    )


def format_discovery_digest(summary: dict[str, Any]) -> str:
    distribution = summary.get("priority_distribution", {})
    lines = [
        "🌐 Watchlist Discovery",
        "━━━━━━━━━━━━━━━━",
        f"P0 candidates: {distribution.get('P0', 0)}",
        f"P1 candidates: {distribution.get('P1', 0)}",
        f"P2 candidates: {distribution.get('P2', 0)}",
        f"Blocked by noise filter: {summary.get('blocked_by_noise_filter', 0)}",
        "",
        "Top candidates:",
    ]
    candidates = summary.get("candidates", [])
    if not candidates:
        lines.append("• None ready for review")
    for item in candidates[:5]:
        lines.append(f"• {item.get('title')} — {item.get('source_type')} — {item.get('priority')}")
    lines.extend([
        "",
        "Operator review required",
        "Advisory only · No trading · No replay execution",
    ])
    return "\n".join(lines)


def build_discovery_digest(
    *,
    output_dir: Path = OUTPUT_DIR,
    summary: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if summary is None:
        candidates_path = Path(output_dir) / "latest_discovery_candidates.json"
        if candidates_path.exists():
            summary = json.loads(candidates_path.read_text(encoding="utf-8"))
        else:
            summary = {
                "generated_at": _now_iso(),
                "provider": "MOCK",
                "priority_filter": None,
                "candidate_count": 0,
                "blocked_by_noise_filter": 0,
                "priority_distribution": {"P0": 0, "P1": 0, "P2": 0},
                "candidates": [],
                "safety": _safety(),
            }
    payload = {
        "generated_at": _now_iso(),
        "provider": summary.get("provider", "MOCK"),
        "candidate_count": summary.get("candidate_count", 0),
        "blocked_by_noise_filter": summary.get("blocked_by_noise_filter", 0),
        "priority_distribution": summary.get("priority_distribution", {}),
        "digest_message": format_discovery_digest(summary),
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "latest_discovery_digest.json", payload)
    return payload


def build_rss_discovery_digest(
    *,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    rss_path = Path(output_dir) / "latest_rss_discovery.json"
    if rss_path.exists():
        summary = json.loads(rss_path.read_text(encoding="utf-8"))
    else:
        summary = {
            "generated_at": _now_iso(),
            "provider": "RSS",
            "priority_filter": None,
            "candidate_count": 0,
            "blocked_by_noise_filter": 0,
            "priority_distribution": {"P0": 0, "P1": 0, "P2": 0},
            "candidates": [],
            "safety": _safety(),
        }
    payload = {
        "generated_at": _now_iso(),
        "provider": "RSS",
        "candidate_count": summary.get("candidate_count", 0),
        "blocked_by_noise_filter": summary.get("blocked_by_noise_filter", 0),
        "network_statuses": summary.get("network_statuses", []),
        "digest_message": format_discovery_digest(summary),
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "latest_rss_discovery_digest.json", payload)
    return payload
