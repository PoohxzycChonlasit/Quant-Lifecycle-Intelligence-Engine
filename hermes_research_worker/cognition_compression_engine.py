"""
cognition_compression_engine.py - Phase 59E: Cognition Compression Foundation.

Read-only. No vault mutation. No note deletion. No note merging.
No link rewriting. No automatic compression. Advisory only.

Detects:
- Near-duplicate notes by Jaccard title similarity (>= 0.60)
- Repeated external research topics
- Compression candidates (notes involved in duplicate pairs)
- Folder cluster density (shared-target note density)

Compression states: NORMAL, WARNING, HIGH, CRITICAL

Outputs to outputs/compression/:
    compression_status.json
    duplicate_report.json
    compression_candidates.json
    cluster_density.json
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from active_note_registry import ActiveNoteRegistry, is_isolated_note, load_active_note_registry
from hermes_paths import HERMES, OBSIDIAN_VAULT

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

COMPRESSION_DIR = HERMES / "outputs" / "compression"

COMPRESSION_STATUS_JSON     = COMPRESSION_DIR / "compression_status.json"
DUPLICATE_REPORT_JSON       = COMPRESSION_DIR / "duplicate_report.json"
COMPRESSION_CANDIDATES_JSON = COMPRESSION_DIR / "compression_candidates.json"
CLUSTER_DENSITY_JSON        = COMPRESSION_DIR / "cluster_density.json"

COMPRESSION_STATES = ("NORMAL", "WARNING", "HIGH", "CRITICAL")

DUPLICATE_TITLE_THRESHOLD = 0.60
MAX_DUPLICATE_PAIRS = 200

# Folders to scan for compression candidates (folder_rel -> layer label)
SCAN_FOLDERS: dict[str, str] = {
    "50_EXTERNAL_RESEARCH":    "external",
    "52_NOVEL_SYNTHESIS":      "synthesis",
    "53_EMERGENT_FRONTIERS":   "synthesis",
    "18_COGNITION_PROPOSALS":  "proposals",
    "23_COGNITION_MEMORY":     "memory",
    "55_QUANT_LEARNING_OS":    "learning",
    "56_QUANT_REASONING_LAYER": "reasoning",
}

THRESHOLDS: dict[str, int] = {
    "duplicate_pair_warn":     20,
    "duplicate_pair_high":     50,
    "duplicate_pair_critical": 100,
    "candidate_warn":          30,
    "candidate_high":          60,
    "candidate_critical":      100,
    "external_repeat_warn":    10,
    "external_repeat_high":    30,
    "external_repeat_critical": 60,
}

_TITLE_SPLIT_RE = re.compile(r"[_\-\s]+")
_STOPWORDS = frozenset({
    "MD", "NOTE", "NOTES", "DOC", "THE", "A", "AN", "OF", "FOR",
    "AND", "OR", "IN", "ON", "TO", "IS", "IT", "BY", "AT", "WITH",
})


# ---------------------------------------------------------------------------
# Pure helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def tokenize_title(stem: str) -> frozenset:
    """Split a note stem into meaningful tokens for Jaccard comparison."""
    parts = _TITLE_SPLIT_RE.split(stem.upper())
    return frozenset(p for p in parts if len(p) > 1 and p not in _STOPWORDS)


def jaccard_similarity(a: frozenset, b: frozenset) -> float:
    """Compute Jaccard similarity between two token sets."""
    union = a | b
    if not union:
        return 1.0
    return len(a & b) / len(union)


def assign_compression_state(duplicate_pairs: int, candidates: int) -> str:
    """Map duplicate count and candidate count to a compression state."""
    if (duplicate_pairs >= THRESHOLDS["duplicate_pair_critical"]
            or candidates >= THRESHOLDS["candidate_critical"]):
        return "CRITICAL"
    if (duplicate_pairs >= THRESHOLDS["duplicate_pair_high"]
            or candidates >= THRESHOLDS["candidate_high"]):
        return "HIGH"
    if (duplicate_pairs >= THRESHOLDS["duplicate_pair_warn"]
            or candidates >= THRESHOLDS["candidate_warn"]):
        return "WARNING"
    return "NORMAL"


# ---------------------------------------------------------------------------
# Vault scanning
# ---------------------------------------------------------------------------

def find_duplicate_pairs(
    folder: Path,
    threshold: float = DUPLICATE_TITLE_THRESHOLD,
    max_pairs: int = MAX_DUPLICATE_PAIRS,
    vault: Path | None = None,
    registry: ActiveNoteRegistry | None = None,
) -> list[dict[str, Any]]:
    """Find near-duplicate notes within a folder by title Jaccard similarity.

    Returns list of {note_a, note_b, similarity, folder} dicts, sorted by
    descending similarity, capped at max_pairs.
    """
    if not folder.exists():
        return []

    notes = [
        (f.stem, tokenize_title(f.stem))
        for f in folder.rglob("*.md")
        if len(f.stem) > 2
        and not (vault is not None and registry is not None and is_isolated_note(f, vault, registry))
    ]

    pairs: list[dict[str, Any]] = []
    for i, (stem_a, tokens_a) in enumerate(notes):
        if len(tokens_a) < 2:
            continue
        for j, (stem_b, tokens_b) in enumerate(notes):
            if j <= i:
                continue
            if len(tokens_b) < 2:
                continue
            sim = jaccard_similarity(tokens_a, tokens_b)
            if sim >= threshold:
                pairs.append({
                    "note_a": stem_a,
                    "note_b": stem_b,
                    "similarity": round(sim, 4),
                    "folder": folder.name,
                })

    return sorted(pairs, key=lambda x: x["similarity"], reverse=True)[:max_pairs]


def compute_folder_density(
    folder: Path,
    vault: Path | None = None,
    registry: ActiveNoteRegistry | None = None,
) -> dict[str, Any]:
    """Compute cluster density stats for a folder."""
    if not folder.exists():
        return {
            "folder": folder.name,
            "exists": False,
            "note_count": 0,
            "duplicate_pairs": 0,
            "density_ratio": 0.0,
        }

    raw_notes = list(folder.rglob("*.md"))
    if vault is not None and registry is not None:
        notes = [f for f in raw_notes if not is_isolated_note(f, vault, registry)]
    else:
        notes = raw_notes
    note_count = len(notes)
    if note_count < 2:
        return {
            "folder": folder.name,
            "exists": True,
            "note_count": note_count,
            "raw_note_count": len(raw_notes),
            "active_note_count": note_count,
            "isolated_note_count": len(raw_notes) - note_count,
            "duplicate_pairs": 0,
            "density_ratio": 0.0,
        }

    pairs = find_duplicate_pairs(folder, threshold=DUPLICATE_TITLE_THRESHOLD, vault=vault, registry=registry)
    max_possible = note_count * (note_count - 1) / 2
    density_ratio = round(len(pairs) / max_possible, 4) if max_possible > 0 else 0.0

    return {
        "folder": folder.name,
        "exists": True,
        "note_count": note_count,
        "raw_note_count": len(raw_notes),
        "active_note_count": note_count,
        "isolated_note_count": len(raw_notes) - note_count,
        "duplicate_pairs": len(pairs),
        "density_ratio": density_ratio,
    }


# ---------------------------------------------------------------------------
# Build + read-only checks
# ---------------------------------------------------------------------------

def build_compression_status(
    output_dir: Path | None = None,
    vault_dir: Path | None = None,
) -> dict[str, Any]:
    """Scan vault folders and compute compression metrics. Writes 4 JSON outputs."""
    out_dir = output_dir or COMPRESSION_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    vault = vault_dir or OBSIDIAN_VAULT
    registry = load_active_note_registry(out_dir)
    ts = _now_iso()

    all_pairs: list[dict[str, Any]] = []
    raw_pairs: list[dict[str, Any]] = []
    candidate_stems: set[str] = set()
    raw_candidate_stems: set[str] = set()
    folder_densities: list[dict[str, Any]] = []
    external_repeat_count = 0

    for folder_rel, layer in SCAN_FOLDERS.items():
        folder = vault / folder_rel
        raw_folder_pairs = find_duplicate_pairs(folder)
        raw_pairs.extend(raw_folder_pairs)
        for p in raw_folder_pairs:
            raw_candidate_stems.add(p["note_a"])
            raw_candidate_stems.add(p["note_b"])

        pairs = find_duplicate_pairs(folder, vault=vault, registry=registry)
        for p in pairs:
            all_pairs.append(p)
            candidate_stems.add(p["note_a"])
            candidate_stems.add(p["note_b"])
        if layer == "external":
            external_repeat_count += len(pairs)
        density = compute_folder_density(folder, vault=vault, registry=registry)
        folder_densities.append(density)

    # Deduplicate across folders (same pair from different scans)
    seen: set[tuple] = set()
    unique_pairs: list[dict[str, Any]] = []
    for p in all_pairs:
        key = (min(p["note_a"], p["note_b"]), max(p["note_a"], p["note_b"]))
        if key not in seen:
            seen.add(key)
            unique_pairs.append(p)
    unique_pairs = sorted(unique_pairs, key=lambda x: x["similarity"], reverse=True)[
        :MAX_DUPLICATE_PAIRS
    ]
    raw_seen: set[tuple] = set()
    raw_unique_pairs: list[dict[str, Any]] = []
    for p in raw_pairs:
        key = (min(p["note_a"], p["note_b"]), max(p["note_a"], p["note_b"]))
        if key not in raw_seen:
            raw_seen.add(key)
            raw_unique_pairs.append(p)

    compression_state = assign_compression_state(len(unique_pairs), len(candidate_stems))
    avg_density = round(
        sum(d["density_ratio"] for d in folder_densities) / max(len(folder_densities), 1), 4
    )
    total_scanned = sum(d["note_count"] for d in folder_densities)
    raw_total_scanned = sum(d.get("raw_note_count", d["note_count"]) for d in folder_densities)
    isolated_total = sum(d.get("isolated_note_count", 0) for d in folder_densities)

    candidates_list = [
        {"note_name": s, "reason": "near-duplicate title pair"}
        for s in sorted(candidate_stems)
    ]

    # compression_status.json
    status: dict[str, Any] = {
        "generated_at": ts,
        "compression_state": compression_state,
        "total_notes_scanned": total_scanned,
        "raw_total_notes_scanned": raw_total_scanned,
        "raw_note_count": raw_total_scanned,
        "active_note_count": total_scanned,
        "isolated_note_count": isolated_total,
        "duplicate_pair_count": len(unique_pairs),
        "raw_duplicate_count": len(raw_unique_pairs),
        "raw_duplicate_pair_count": len(raw_unique_pairs),
        "compression_candidate_count": len(candidate_stems),
        "raw_compression_candidate_count": len(raw_candidate_stems),
        "external_repeat_count": external_repeat_count,
        "cluster_density_avg": avg_density,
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

    # duplicate_report.json
    duplicate_report: dict[str, Any] = {
        "generated_at": ts,
        "pair_count": len(unique_pairs),
        "raw_pair_count": len(raw_unique_pairs),
        "threshold": DUPLICATE_TITLE_THRESHOLD,
        "pairs": unique_pairs,
        "advisory": "Candidate duplicates. No automatic merging. Operator review required.",
    }

    # compression_candidates.json
    candidates_out: dict[str, Any] = {
        "generated_at": ts,
        "candidate_count": len(candidate_stems),
        "candidates": candidates_list,
        "advisory": "Compression candidates. No automatic action. Operator review required.",
    }

    # cluster_density.json
    cluster_out: dict[str, Any] = {
        "generated_at": ts,
        "folder_count": len(folder_densities),
        "avg_density": avg_density,
        "folder_densities": folder_densities,
        "advisory": "High density = many similar-title notes in a folder. Advisory only.",
    }

    (out_dir / "compression_status.json").write_text(
        json.dumps(status, indent=2), encoding="utf-8"
    )
    (out_dir / "duplicate_report.json").write_text(
        json.dumps(duplicate_report, indent=2), encoding="utf-8"
    )
    (out_dir / "compression_candidates.json").write_text(
        json.dumps(candidates_out, indent=2), encoding="utf-8"
    )
    (out_dir / "cluster_density.json").write_text(
        json.dumps(cluster_out, indent=2), encoding="utf-8"
    )

    return status


def compression_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only check from last saved compression_status.json."""
    out_dir = output_dir or COMPRESSION_DIR
    path = out_dir / "compression_status.json"
    if not path.exists():
        return {
            "status": "NOT_RUN",
            "compression_state": "UNKNOWN",
            "message": "Run --compression-status to generate.",
        }
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "compression_state": data.get("compression_state", "UNKNOWN"),
            "generated_at": data.get("generated_at", ""),
            "total_notes_scanned": data.get("total_notes_scanned", 0),
            "raw_note_count": data.get("raw_note_count", data.get("total_notes_scanned", 0)),
            "active_note_count": data.get("active_note_count", data.get("total_notes_scanned", 0)),
            "isolated_note_count": data.get("isolated_note_count", 0),
            "duplicate_pair_count": data.get("duplicate_pair_count", 0),
            "raw_duplicate_count": data.get("raw_duplicate_count", data.get("duplicate_pair_count", 0)),
            "compression_candidate_count": data.get("compression_candidate_count", 0),
            "external_repeat_count": data.get("external_repeat_count", 0),
            "cluster_density_avg": data.get("cluster_density_avg", 0.0),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "compression_state": "UNKNOWN"}


def duplicate_report_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only check from last saved duplicate_report.json."""
    out_dir = output_dir or COMPRESSION_DIR
    path = out_dir / "duplicate_report.json"
    if not path.exists():
        return {"status": "NOT_RUN", "pair_count": 0}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {
            "status": "READY",
            "pair_count": data.get("pair_count", 0),
            "raw_pair_count": data.get("raw_pair_count", data.get("pair_count", 0)),
            "pairs": data.get("pairs", [])[:10],
            "generated_at": data.get("generated_at", ""),
        }
    except (json.JSONDecodeError, OSError):
        return {"status": "ERROR", "pair_count": 0}
