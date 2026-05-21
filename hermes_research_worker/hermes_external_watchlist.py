"""Governed external research watchlist registry for Hermes.

Phase 51A is registry and governance only. This module stores approved search
queries for future discovery, but it does not browse, fetch, scrape, trust,
promote facts, execute replay, or touch trading runtime code.
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


WATCHLIST_ROOT = OBSIDIAN_VAULT / "50_EXTERNAL_RESEARCH" / "WATCHLISTS"
OUTPUT_DIR = HERMES / "outputs" / "external_watchlist"
WATCHLIST_STATUS_FILE = OUTPUT_DIR / "watchlist_status.json"
APPROVED_QUERIES_FILE = OUTPUT_DIR / "approved_queries.json"
QUERY_PRIORITY_SUMMARY_FILE = OUTPUT_DIR / "query_priority_summary.json"

NOISE_BLOCK_TERMS = [
    "100x",
    "moon",
    "guaranteed profit",
    "AI millionaire",
    "secret strategy",
    "signal group",
    "pump",
    "free alpha",
    "win rate 99",
    "risk free",
]

WATCHLIST_TAXONOMY: dict[str, dict[str, list[str]]] = {
    "P0": {
        "lifecycle": [
            "lifecycle timing",
            "market replay",
            "replay analytics",
            "execution replay",
            "preload timing",
            "observability gap",
            "continuity drift",
            "replay starvation",
        ],
        "microstructure": [
            "order book imbalance",
            "queue priority",
            "queue position",
            "micro price",
            "fill quality",
            "market impact",
            "execution quality",
        ],
        "inventory": [
            "Avellaneda Stoikov",
            "GLFT model",
            "inventory management",
            "inventory pressure",
            "reservation price",
            "market maker inventory",
            "inventory skew",
        ],
    },
    "P1": {
        "cross_venue": [
            "cross venue arbitrage",
            "prediction market arbitrage",
            "Kalshi Polymarket",
            "probability drift",
            "market equivalence",
            "cointegration prediction market",
        ],
        "weather": [
            "weather prediction market",
            "weather resolver delay",
            "NOAA prediction market",
            "weather source reliability",
            "weather station timing",
        ],
        "market_archetypes": [
            "pure arbitrage bot",
            "repricing bot",
            "imbalance bot",
            "near resolution bot",
            "prediction market taxonomy",
        ],
    },
    "P2": {
        "agent_workflow": [
            "research memory",
            "AI research OS",
            "knowledge graph",
            "weak signal extraction",
            "multi agent workflow",
            "MCP workflow",
            "LangGraph memory",
            "cognition graph",
        ],
        "moon_dev": [
            "Moon Dev Polymarket",
            "quant agent",
            "research agent",
            "market memory",
            "persistent memory AI",
        ],
    },
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _safety() -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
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


def _normalize_query(query: str) -> str:
    return re.sub(r"\s+", " ", query.strip()).lower()


def _query_record(*, priority: str, category: str, query: str, created_at: str | None = None) -> dict[str, Any]:
    return {
        "priority": priority.upper(),
        "category": category.strip().lower().replace(" ", "_"),
        "query": _normalize_query(query),
        "status": "APPROVED_QUERY",
        "trust": "UNVERIFIED",
        "truth": "unverified",
        "confidence": "weak_signal",
        "operator_review": "required",
        "auto_trust": False,
        "auto_fact": False,
        "auto_proposal": False,
        "auto_trading": False,
        "auto_replay": False,
        "created_at": created_at or _now_iso(),
    }


def _default_queries() -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for priority, categories in WATCHLIST_TAXONOMY.items():
        for category, queries in categories.items():
            for query in queries:
                records.append(_query_record(priority=priority, category=category, query=query, created_at="seeded"))
    return records


def _docs() -> dict[str, str]:
    taxonomy_lines = ["# Approved Search Queries", "", "status: governance_registry", ""]
    for priority, categories in WATCHLIST_TAXONOMY.items():
        taxonomy_lines.extend([f"## {priority}", ""])
        for category, queries in categories.items():
            taxonomy_lines.append(f"### {category}")
            for query in queries:
                taxonomy_lines.append(f"- {query}")
            taxonomy_lines.append("")

    return {
        "WATCHLIST_POLICY.md": "\n".join([
            "# Watchlist Policy",
            "",
            "The external watchlist stores operator-approved research queries only.",
            "",
            "## Boundaries",
            "",
            "- No browsing in Phase 51A.",
            "- No scraping.",
            "- No external fetching.",
            "- No auto trust.",
            "- No FACT promotion.",
            "- No proposal generation.",
            "- No trading or replay authority.",
            "",
        ]),
        "APPROVED_SEARCH_QUERIES.md": "\n".join(taxonomy_lines),
        "QUERY_PRIORITY_MODEL.md": "\n".join([
            "# Query Priority Model",
            "",
            "P0: core lifecycle, microstructure, and inventory research.",
            "P1: cross-venue, weather, and market archetype research.",
            "P2: agent workflow and Moon Dev adjacent learning research.",
            "",
            "All priorities remain weak-signal research inputs until operator reviewed.",
            "",
        ]),
        "NOISE_FILTER_RULES.md": "\n".join([
            "# Noise Filter Rules",
            "",
            "Blocked terms:",
            *[f"- {term}" for term in NOISE_BLOCK_TERMS],
            "",
            "Blocked terms indicate promotional or hype-heavy content and should not be promoted automatically.",
            "",
        ]),
        "WATCHLIST_DISCOVERY_POLICY.md": "\n".join([
            "# Watchlist Discovery Policy",
            "",
            "Phase 51A creates registry infrastructure only.",
            "",
            "Future discovery must be explicitly governed, source-scoped, operator-reviewed, and rate-limited.",
            "No autonomous source expansion is authorized by this registry.",
            "",
        ]),
    }


def ensure_watchlist_structure(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    root = Path(vault_root) / "50_EXTERNAL_RESEARCH" / "WATCHLISTS"
    root.mkdir(parents=True, exist_ok=True)
    for filename, text in _docs().items():
        path = root / filename
        if not path.exists():
            path.write_text(text, encoding="utf-8")
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    return {"watchlist_root": str(root), "output_dir": str(output_dir), "safety": _safety()}


def _load_registry(output_dir: Path) -> list[dict[str, Any]]:
    path = Path(output_dir) / "approved_queries.json"
    loaded = _read_json(path).get("queries", [])
    if not loaded:
        return _default_queries()
    return loaded


def _write_registry(output_dir: Path, queries: list[dict[str, Any]]) -> dict[str, Any]:
    payload = {
        "generated_at": _now_iso(),
        "query_count": len(queries),
        "queries": sorted(queries, key=lambda item: (item["priority"], item["category"], item["query"])),
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "approved_queries.json", payload)
    return payload


def _priority_distribution(queries: list[dict[str, Any]]) -> dict[str, int]:
    distribution = {"P0": 0, "P1": 0, "P2": 0}
    for item in queries:
        priority = item.get("priority", "UNKNOWN")
        distribution[priority] = distribution.get(priority, 0) + 1
    return distribution


def _category_distribution(queries: list[dict[str, Any]]) -> dict[str, int]:
    distribution: dict[str, int] = {}
    for item in queries:
        category = item.get("category", "unknown")
        distribution[category] = distribution.get(category, 0) + 1
    return distribution


def is_noise_query(query: str) -> bool:
    normalized = query.lower()
    return any(term.lower() in normalized for term in NOISE_BLOCK_TERMS)


def watchlist_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    structure = ensure_watchlist_structure(vault_root=Path(vault_root), output_dir=Path(output_dir))
    queries = _load_registry(Path(output_dir))
    _write_registry(Path(output_dir), queries)
    payload = {
        "status": "READY",
        "generated_at": _now_iso(),
        "watchlist_root": structure["watchlist_root"],
        "query_count": len(queries),
        "priority_distribution": _priority_distribution(queries),
        "noise_filter_count": len(NOISE_BLOCK_TERMS),
        "default_query_status": "APPROVED_QUERY",
        "default_trust": "UNVERIFIED",
        "default_truth": "unverified",
        "default_confidence": "weak_signal",
        "operator_review": "required",
        "autonomous_browsing_enabled": False,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "watchlist_status.json", payload)
    watchlist_summary(vault_root=Path(vault_root), output_dir=Path(output_dir))
    return payload


def add_watchlist_query(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
    priority: str,
    category: str,
    query: str,
) -> dict[str, Any]:
    ensure_watchlist_structure(vault_root=Path(vault_root), output_dir=Path(output_dir))
    queries = _load_registry(Path(output_dir))
    normalized = _normalize_query(query)
    duplicate = any(item.get("query") == normalized for item in queries)
    record = _query_record(priority=priority, category=category, query=query)
    if not duplicate:
        queries.append(record)
    _write_registry(Path(output_dir), queries)
    watchlist_summary(vault_root=Path(vault_root), output_dir=Path(output_dir))
    payload = {**record, "duplicate_skipped": duplicate, "noise_blocked": is_noise_query(query), "safety": _safety()}
    return payload


def watchlist_summary(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    ensure_watchlist_structure(vault_root=Path(vault_root), output_dir=Path(output_dir))
    queries = _load_registry(Path(output_dir))
    registry = _write_registry(Path(output_dir), queries)
    priority_distribution = _priority_distribution(registry["queries"])
    payload = {
        "generated_at": _now_iso(),
        "query_count": len(registry["queries"]),
        "priority_distribution": priority_distribution,
        "category_distribution": _category_distribution(registry["queries"]),
        "queries": registry["queries"],
        "noise_filter_count": len(NOISE_BLOCK_TERMS),
        "operator_review": "required",
        "auto_trust_enabled": False,
        "auto_fact_enabled": False,
        "auto_proposal_enabled": False,
        "auto_trading_enabled": False,
        "auto_replay_enabled": False,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "query_priority_summary.json", payload)
    return payload


def watchlist_noise_status(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    output_dir: Path = OUTPUT_DIR,
) -> dict[str, Any]:
    ensure_watchlist_structure(vault_root=Path(vault_root), output_dir=Path(output_dir))
    payload = {
        "generated_at": _now_iso(),
        "blocked_terms": NOISE_BLOCK_TERMS,
        "blocked_term_count": len(NOISE_BLOCK_TERMS),
        "noise_policy": "BLOCK promotional, hype-heavy, and guaranteed-profit language.",
        "autonomous_browsing_enabled": False,
        "safety": _safety(),
    }
    _write_json(Path(output_dir) / "watchlist_noise_status.json", payload)
    return payload
