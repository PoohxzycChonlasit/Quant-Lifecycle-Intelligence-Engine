"""
external_research_dedup_planner.py — Phase 59F: External Research Queue Dedup + Compression Plan.

Read-only. No vault mutation. No note deletion. No note merging.
No link rewriting. No external fetching. Advisory only.

Detects:
- Repeated topic keys (same source ingested multiple times with different hashes)
- Near-duplicate note stems by Jaccard title similarity (>= 0.60) across different cluster keys
- Repeated source URLs within and across source subfolders
- Same source across YOUTUBE / X_THREADS / GITHUB / POLYMARKET / discovery_candidates
- Repeated ingestion batches (same topic key >= 3 occurrences)
- Low-value duplicate clusters

Risk states: NORMAL, WARNING, HIGH, CRITICAL

Outputs to outputs/external_compression/:
    external_dedup_status.json
    external_duplicate_clusters.json
    external_compression_review_queue.json
    external_repeated_ingestion_report.json
"""

from __future__ import annotations

import datetime
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from active_note_registry import ActiveNoteRegistry, is_isolated_note, load_active_note_registry
from hermes_paths import HERMES, OBSIDIAN_VAULT

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

EXTERNAL_COMPRESSION_DIR = HERMES / "outputs" / "external_compression"

RISK_STATES = ("NORMAL", "WARNING", "HIGH", "CRITICAL")

# (folder_rel_to_50_EXTERNAL_RESEARCH, source_type_label)
SOURCE_SUBFOLDERS: list[tuple[str, str]] = [
    ("INGESTION_QUEUE/bridge_syntheses", "bridge"),
    ("INGESTION_QUEUE/discovery_candidates", "discovery"),
    ("YOUTUBE", "youtube"),
    ("X_THREADS", "x_thread"),
    ("GITHUB", "github"),
    ("POLYMARKET", "polymarket"),
    ("INGESTION_QUEUE/manual_intake", "manual"),
]

THRESHOLDS: dict[str, int | float] = {
    "cluster_warn": 5,
    "cluster_high": 10,
    "cluster_critical": 20,
    "dup_note_warn": 20,
    "dup_note_high": 50,
    "dup_note_critical": 100,
    "max_cluster_warn": 3,
    "max_cluster_high": 10,
    "max_cluster_critical": 25,
    "repeated_batch_min_size": 3,
}

NEAR_DUP_THRESHOLD = 0.60
MAX_NEAR_DUP_PAIRS = 50
MAX_URL_DUPS = 50
MAX_CLUSTERS_OUTPUT = 300
MAX_REVIEW_QUEUE = 200

# Strip trailing hex hash: matches -[hex]{8+} at end of stem
_HASH_SUFFIX_RE = re.compile(r"-[0-9a-f]{8,}$", re.IGNORECASE)
_URL_RE = re.compile(r"https?://[^\s\)>\"']+")
_TITLE_SPLIT_RE = re.compile(r"[_\-\s]+")

# Prefixes and structural words that carry no semantic meaning in note stems
_STOPWORDS = frozenset({
    "MD", "NOTE", "NOTES", "DOC", "THE", "A", "AN", "OF", "FOR",
    "AND", "OR", "IN", "ON", "TO", "IS", "IT", "BY", "AT", "WITH",
    "DISCOVERY", "BRIDGE", "GITHUB", "P0", "P1", "P2",
    "YT", "GH", "PM", "MOCK",
})


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def extract_cluster_key(stem: str) -> str:
    """Strip trailing hex hash from a note stem to get its cluster key.

    'BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS-117e7e156161'
    → 'BRIDGE-DISCOVERY-FRONTIER_CONTINUITY_GAPS'
    """
    return _HASH_SUFFIX_RE.sub("", stem)


def extract_urls_from_content(content: str) -> list[str]:
    """Extract unique https?:// URLs from note content."""
    return list(set(_URL_RE.findall(content)))


def tokenize_title(stem: str) -> frozenset:
    """Split a cluster key into meaningful tokens for Jaccard comparison."""
    parts = _TITLE_SPLIT_RE.split(stem.upper())
    return frozenset(p for p in parts if len(p) > 1 and p not in _STOPWORDS)


def jaccard_similarity(a: frozenset, b: frozenset) -> float:
    """Compute Jaccard similarity between two token sets."""
    union = a | b
    if not union:
        return 1.0
    return len(a & b) / len(union)


def assign_risk_state(
    cluster_count: int,
    dup_note_count: int,
    max_cluster_size: int,
) -> str:
    """Map dedup metrics to a risk state. Returns worst-case across all three dimensions."""
    if (
        cluster_count >= THRESHOLDS["cluster_critical"]
        or dup_note_count >= THRESHOLDS["dup_note_critical"]
        or max_cluster_size >= THRESHOLDS["max_cluster_critical"]
    ):
        return "CRITICAL"
    if (
        cluster_count >= THRESHOLDS["cluster_high"]
        or dup_note_count >= THRESHOLDS["dup_note_high"]
        or max_cluster_size >= THRESHOLDS["max_cluster_high"]
    ):
        return "HIGH"
    if (
        cluster_count >= THRESHOLDS["cluster_warn"]
        or dup_note_count >= THRESHOLDS["dup_note_warn"]
        or max_cluster_size >= THRESHOLDS["max_cluster_warn"]
    ):
        return "WARNING"
    return "NORMAL"


def _cluster_priority(size: int) -> str:
    if size >= THRESHOLDS["max_cluster_critical"]:
        return "HIGH"
    if size >= THRESHOLDS["max_cluster_high"]:
        return "MEDIUM"
    return "LOW"


def _recommended_action(cluster_key: str, size: int, source_type: str) -> str:
    priority = _cluster_priority(size)
    if priority == "HIGH":
        return (
            f"Operator review required: {size} notes share topic key '{cluster_key}'. "
            f"Keep 1 representative note and archive {size - 1} duplicates. "
            "No automatic action."
        )
    if priority == "MEDIUM":
        return (
            f"Operator review: {size} {source_type} notes share topic key. "
            "Consolidate or archive duplicates. No automatic action."
        )
    return (
        f"Low-priority duplicate: {size} notes. "
        "Operator may archive older copies. No automatic action."
    )


# ---------------------------------------------------------------------------
# Vault scanning
# ---------------------------------------------------------------------------

def find_topic_clusters(
    folder: Path,
    source_type: str,
    vault: Path | None = None,
    registry: ActiveNoteRegistry | None = None,
) -> list[dict[str, Any]]:
    """Group notes by cluster key (stem minus trailing hash).

    Returns only clusters with size >= 2, sorted by size descending.
    """
    if not folder.exists():
        return []
    groups: dict[str, list[str]] = defaultdict(list)
    for f in folder.glob("*.md"):
        if vault is not None and registry is not None and is_isolated_note(f, vault, registry):
            continue
        key = extract_cluster_key(f.stem)
        groups[key].append(f.stem)
    return sorted(
        [
            {
                "cluster_key": key,
                "size": len(notes),
                "notes": sorted(notes),
                "source_type": source_type,
                "folder": folder.name,
                "priority": _cluster_priority(len(notes)),
            }
            for key, notes in groups.items()
            if len(notes) >= 2
        ],
        key=lambda x: x["size"],
        reverse=True,
    )


def find_url_duplicates(
    external_dir: Path,
    vault: Path | None = None,
    registry: ActiveNoteRegistry | None = None,
) -> list[dict[str, Any]]:
    """Find notes sharing the same URL across all source subfolders.

    Returns groups of size >= 2 sorted by group size descending.
    """
    url_to_notes: dict[str, list[str]] = defaultdict(list)
    for folder_rel, source_type in SOURCE_SUBFOLDERS:
        folder = external_dir / folder_rel
        if not folder.exists():
            continue
        for f in folder.glob("*.md"):
            if vault is not None and registry is not None and is_isolated_note(f, vault, registry):
                continue
            try:
                content = f.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for url in extract_urls_from_content(content):
                url_to_notes[url].append(f"{source_type}:{f.stem}")

    results = [
        {"url": url, "notes": sorted(notes), "size": len(notes)}
        for url, notes in url_to_notes.items()
        if len(notes) >= 2
    ]
    return sorted(results, key=lambda x: x["size"], reverse=True)[:MAX_URL_DUPS]


def find_near_duplicate_pairs(
    folder: Path,
    source_type: str,
    threshold: float = NEAR_DUP_THRESHOLD,
    max_pairs: int = MAX_NEAR_DUP_PAIRS,
    vault: Path | None = None,
    registry: ActiveNoteRegistry | None = None,
) -> list[dict[str, Any]]:
    """Find near-duplicate notes in a folder by Jaccard similarity on cluster keys.

    Only compares notes from DIFFERENT cluster keys (same-key duplicates are
    already captured by find_topic_clusters). Returns top max_pairs by similarity.
    """
    if not folder.exists():
        return []

    notes: list[tuple[str, str, frozenset]] = []
    for f in folder.glob("*.md"):
        if vault is not None and registry is not None and is_isolated_note(f, vault, registry):
            continue
        if len(f.stem) <= 2:
            continue
        key = extract_cluster_key(f.stem)
        tokens = tokenize_title(key)
        if len(tokens) >= 2:
            notes.append((f.stem, key, tokens))

    pairs: list[dict[str, Any]] = []
    for i, (stem_a, key_a, tok_a) in enumerate(notes):
        for j, (stem_b, key_b, tok_b) in enumerate(notes):
            if j <= i:
                continue
            if key_a == key_b:
                continue  # already captured in topic clusters
            sim = jaccard_similarity(tok_a, tok_b)
            if sim >= threshold:
                pairs.append(
                    {
                        "note_a": stem_a,
                        "note_b": stem_b,
                        "similarity": round(sim, 4),
                        "source_type": source_type,
                        "folder": folder.name,
                    }
                )
    return sorted(pairs, key=lambda x: x["similarity"], reverse=True)[:max_pairs]


# ---------------------------------------------------------------------------
# Build + read-only checks
# ---------------------------------------------------------------------------

def build_external_dedup_status(
    output_dir: Path | None = None,
    vault_dir: Path | None = None,
) -> dict[str, Any]:
    """Scan external research queue and compute dedup metrics. Writes 4 JSON outputs."""
    out_dir = output_dir or EXTERNAL_COMPRESSION_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    vault = vault_dir or OBSIDIAN_VAULT
    external_dir = vault / "50_EXTERNAL_RESEARCH"
    registry = load_active_note_registry(out_dir)
    ts = _now_iso()

    all_clusters: list[dict[str, Any]] = []
    raw_clusters: list[dict[str, Any]] = []
    all_near_dup_pairs: list[dict[str, Any]] = []
    raw_near_dup_pairs: list[dict[str, Any]] = []
    total_scanned = 0
    raw_total_scanned = 0

    for folder_rel, source_type in SOURCE_SUBFOLDERS:
        folder = external_dir / folder_rel
        if not folder.exists():
            continue
        notes = list(folder.glob("*.md"))
        raw_total_scanned += len(notes)
        total_scanned += sum(1 for f in notes if not is_isolated_note(f, vault, registry))
        raw_clusters.extend(find_topic_clusters(folder, source_type))
        raw_near_dup_pairs.extend(find_near_duplicate_pairs(folder, source_type))
        all_clusters.extend(find_topic_clusters(folder, source_type, vault=vault, registry=registry))
        all_near_dup_pairs.extend(find_near_duplicate_pairs(folder, source_type, vault=vault, registry=registry))

    # Sort and cap
    all_clusters = sorted(all_clusters, key=lambda x: x["size"], reverse=True)[:MAX_CLUSTERS_OUTPUT]
    all_near_dup_pairs = sorted(
        all_near_dup_pairs, key=lambda x: x["similarity"], reverse=True
    )[:MAX_NEAR_DUP_PAIRS]
    raw_clusters = sorted(raw_clusters, key=lambda x: x["size"], reverse=True)[:MAX_CLUSTERS_OUTPUT]
    raw_near_dup_pairs = sorted(
        raw_near_dup_pairs, key=lambda x: x["similarity"], reverse=True
    )[:MAX_NEAR_DUP_PAIRS]

    dup_note_count = sum(c["size"] for c in all_clusters)
    raw_dup_note_count = sum(c["size"] for c in raw_clusters)
    max_cluster_size = all_clusters[0]["size"] if all_clusters else 0
    cluster_count = len(all_clusters)
    raw_cluster_count = len(raw_clusters)

    url_dups = find_url_duplicates(external_dir, vault=vault, registry=registry)
    raw_url_dups = find_url_duplicates(external_dir)
    url_dup_note_count = sum(d["size"] for d in url_dups)
    raw_url_dup_note_count = sum(d["size"] for d in raw_url_dups)

    min_batch = int(THRESHOLDS["repeated_batch_min_size"])
    repeated_batches = [c for c in all_clusters if c["size"] >= min_batch]

    risk_state = assign_risk_state(cluster_count, dup_note_count, max_cluster_size)

    # external_dedup_status.json
    status: dict[str, Any] = {
        "generated_at": ts,
        "risk_state": risk_state,
        "total_notes_scanned": total_scanned,
        "raw_total_notes_scanned": raw_total_scanned,
        "raw_note_count": raw_total_scanned,
        "active_note_count": total_scanned,
        "isolated_note_count": raw_total_scanned - total_scanned,
        "cluster_count": cluster_count,
        "raw_cluster_count": raw_cluster_count,
        "dup_note_count": dup_note_count,
        "raw_duplicate_count": raw_dup_note_count,
        "raw_dup_note_count": raw_dup_note_count,
        "dup_note_ratio": round(dup_note_count / max(total_scanned, 1), 4),
        "max_cluster_size": max_cluster_size,
        "repeated_ingestion_batch_count": len(repeated_batches),
        "url_duplicate_count": len(url_dups),
        "url_dup_note_count": url_dup_note_count,
        "raw_url_duplicate_count": len(raw_url_dups),
        "raw_url_dup_note_count": raw_url_dup_note_count,
        "near_duplicate_pair_count": len(all_near_dup_pairs),
        "raw_near_duplicate_pair_count": len(raw_near_dup_pairs),
        "safety": {
            "notes_deleted": False,
            "notes_merged": False,
            "links_rewritten": False,
            "notes_moved": False,
            "vault_mutated": False,
            "runtime_modified": False,
            "trading_modified": False,
        },
    }

    # external_duplicate_clusters.json
    clusters_out: dict[str, Any] = {
        "generated_at": ts,
        "cluster_count": cluster_count,
        "raw_cluster_count": raw_cluster_count,
        "clusters": all_clusters,
        "raw_clusters": raw_clusters[:MAX_CLUSTERS_OUTPUT],
        "near_duplicate_pairs": all_near_dup_pairs,
        "raw_near_duplicate_pairs": raw_near_dup_pairs,
        "advisory": (
            "Candidate duplicates. No automatic merging or deletion. "
            "Operator review required."
        ),
    }

    # external_compression_review_queue.json
    review_queue = [
        {
            "cluster_key": c["cluster_key"],
            "size": c["size"],
            "priority": c["priority"],
            "source_type": c["source_type"],
            "folder": c["folder"],
            "recommended_action": _recommended_action(
                c["cluster_key"], c["size"], c["source_type"]
            ),
            "advisory": "No automatic action.",
        }
        for c in all_clusters[:MAX_REVIEW_QUEUE]
    ]
    review_out: dict[str, Any] = {
        "generated_at": ts,
        "review_count": len(review_queue),
        "queue": review_queue,
        "advisory": (
            "Review queue. No automatic action. Operator review required."
        ),
    }

    # external_repeated_ingestion_report.json
    repeated_out: dict[str, Any] = {
        "generated_at": ts,
        "repeated_batch_count": len(repeated_batches),
        "min_batch_size": min_batch,
        "batches": [
            {
                "cluster_key": c["cluster_key"],
                "size": c["size"],
                "source_type": c["source_type"],
                "folder": c["folder"],
                "ingestion_repeat_signal": _cluster_priority(c["size"]),
            }
            for c in repeated_batches
        ],
        "url_duplicates": url_dups,
        "advisory": (
            "Repeated ingestion detected. No automatic action. "
            "Operator review required."
        ),
    }

    (out_dir / "external_dedup_status.json").write_text(
        json.dumps(status, indent=2), encoding="utf-8"
    )
    (out_dir / "external_duplicate_clusters.json").write_text(
        json.dumps(clusters_out, indent=2), encoding="utf-8"
    )
    (out_dir / "external_compression_review_queue.json").write_text(
        json.dumps(review_out, indent=2), encoding="utf-8"
    )
    (out_dir / "external_repeated_ingestion_report.json").write_text(
        json.dumps(repeated_out, indent=2), encoding="utf-8"
    )

    return status


def external_dedup_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only check from last saved external_dedup_status.json."""
    out_dir = output_dir or EXTERNAL_COMPRESSION_DIR
    path = out_dir / "external_dedup_status.json"
    if not path.exists():
        return {
            "status": "NOT_RUN",
            "risk_state": "UNKNOWN",
            "message": "Run --external-dedup-status to generate.",
        }
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "risk_state": data.get("risk_state", "UNKNOWN"),
            "generated_at": data.get("generated_at", ""),
            "total_notes_scanned": data.get("total_notes_scanned", 0),
            "raw_note_count": data.get("raw_note_count", data.get("total_notes_scanned", 0)),
            "active_note_count": data.get("active_note_count", data.get("total_notes_scanned", 0)),
            "isolated_note_count": data.get("isolated_note_count", 0),
            "cluster_count": data.get("cluster_count", 0),
            "raw_cluster_count": data.get("raw_cluster_count", data.get("cluster_count", 0)),
            "dup_note_count": data.get("dup_note_count", 0),
            "raw_duplicate_count": data.get("raw_duplicate_count", data.get("dup_note_count", 0)),
            "dup_note_ratio": data.get("dup_note_ratio", 0.0),
            "max_cluster_size": data.get("max_cluster_size", 0),
            "repeated_ingestion_batch_count": data.get(
                "repeated_ingestion_batch_count", 0
            ),
            "url_duplicate_count": data.get("url_duplicate_count", 0),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "risk_state": "UNKNOWN"}


def external_duplicate_report_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only check from last saved external_duplicate_clusters.json."""
    out_dir = output_dir or EXTERNAL_COMPRESSION_DIR
    path = out_dir / "external_duplicate_clusters.json"
    if not path.exists():
        return {"status": "NOT_RUN", "cluster_count": 0}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "cluster_count": data.get("cluster_count", 0),
            "raw_cluster_count": data.get("raw_cluster_count", data.get("cluster_count", 0)),
            "clusters": data.get("clusters", [])[:10],
            "generated_at": data.get("generated_at", ""),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "cluster_count": 0}


def external_compression_review_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only check from last saved external_compression_review_queue.json."""
    out_dir = output_dir or EXTERNAL_COMPRESSION_DIR
    path = out_dir / "external_compression_review_queue.json"
    if not path.exists():
        return {"status": "NOT_RUN", "review_count": 0}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "review_count": data.get("review_count", 0),
            "queue": data.get("queue", [])[:5],
            "generated_at": data.get("generated_at", ""),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "review_count": 0}


def external_ingestion_repeat_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only check from last saved external_repeated_ingestion_report.json."""
    out_dir = output_dir or EXTERNAL_COMPRESSION_DIR
    path = out_dir / "external_repeated_ingestion_report.json"
    if not path.exists():
        return {"status": "NOT_RUN", "repeated_batch_count": 0}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "repeated_batch_count": data.get("repeated_batch_count", 0),
            "batches": data.get("batches", [])[:5],
            "generated_at": data.get("generated_at", ""),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "repeated_batch_count": 0}
