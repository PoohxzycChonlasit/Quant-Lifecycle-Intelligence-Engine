"""
Phase 61D: Manual Memory Review Planner

Scans 04_REPLAY, 10_REPORTS, and 20_SESSION_INTELLIGENCE for notes that are
candidates for operator-led isolation. Classifies each note as SAFE_REVIEW,
NEEDS_OPERATOR, or PROTECTED based on inbound wikilink count and stem pattern.

No mutation of any kind. No registry. No apply. Advisory output only.

Inbound link counts exclude links from already-isolated notes (61B, 61C, 60J)
so isolation already applied does not inflate protection scores.
"""
from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT

MANUAL_REVIEW_DIR = HERMES / "outputs" / "manual_memory_review"
REVIEW_STATUS_FILE = "review_status.json"
REVIEW_PLAN_FILE   = "review_plan.json"

# Folders scanned for review candidates
CANDIDATE_FOLDERS = ("04_REPLAY", "10_REPORTS", "20_SESSION_INTELLIGENCE")

# Classification labels
CLASSIFICATION_SAFE_REVIEW    = "SAFE_REVIEW"
CLASSIFICATION_NEEDS_OPERATOR = "NEEDS_OPERATOR"
CLASSIFICATION_PROTECTED      = "PROTECTED"

# ≥ this many active inbound links → PROTECTED
PROTECTED_INBOUND_THRESHOLD = 4

# Stem suffixes that flag governance templates even with 0 inbound links
_GOVERNANCE_STEM_RE = re.compile(
    r"(_MODEL|_ROUTING|_REQUIREMENTS|_GUIDANCE|_TEMPLATE|_SCHEMA|_STANDARD|_POLICY)$",
    re.IGNORECASE,
)

_WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)")
_GENERATED_RE = re.compile(r"Generated:\s*(\d{4}-\d{2}-\d{2})", re.IGNORECASE)

# Already-isolated registries — links from these sources are ignored
_ISOLATION_REGISTRIES: tuple[Path, ...] = (
    HERMES / "outputs" / "compression_archive_lifecycle"   / "archive_registry.json",
    HERMES / "outputs" / "secondary_memory_debt_reducer"   / "secondary_reduction_registry.json",
    HERMES / "outputs" / "decision_orphan_isolation"       / "isolated_decisions.json",
)


def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "files_moved":       False,
        "files_deleted":     False,
        "vault_mutated":     False,
        "notes_overwritten": False,
        "runtime_modified":  False,
    }


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


# ---------------------------------------------------------------------------
# Isolation registry helpers
# ---------------------------------------------------------------------------

def load_isolated_source_paths(
    registry_paths: tuple[Path, ...] | None = None,
) -> frozenset[str]:
    """
    Return the set of relative source_paths (or stems, for 60J) already registered
    in isolation registries. Links FROM these notes are ignored when counting inbound.
    """
    paths = registry_paths if registry_paths is not None else _ISOLATION_REGISTRIES
    isolated: set[str] = set()
    for rp in paths:
        data = _load_json(rp)
        if not isinstance(data, dict):
            continue
        for key, val in data.items():
            # 61B registry: keyed by stem; value has source_path
            # 61C registry: keyed by source_path
            # 60J registry: keyed by stem
            if isinstance(val, dict) and "source_path" in val:
                isolated.add(str(val["source_path"]).replace("\\", "/"))
            # Always add the key itself (handles stem-keyed registries)
            isolated.add(key)
    return frozenset(isolated)


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------

def classify_review_candidate(
    stem: str,
    inbound_count: int,
) -> tuple[str, str]:
    """Return (classification, reason)."""
    if inbound_count >= PROTECTED_INBOUND_THRESHOLD:
        return (
            CLASSIFICATION_PROTECTED,
            f"strongly anchored — {inbound_count} active inbound link(s)",
        )
    if inbound_count > 0:
        return (
            CLASSIFICATION_NEEDS_OPERATOR,
            f"{inbound_count} active inbound reference(s) — review before isolating",
        )
    if _GOVERNANCE_STEM_RE.search(stem):
        return (
            CLASSIFICATION_NEEDS_OPERATOR,
            "governance/model template — operator review required even with 0 inbound links",
        )
    return (
        CLASSIFICATION_SAFE_REVIEW,
        "0 active inbound links, not a governance template",
    )


def is_machine_generated(text: str) -> bool:
    """Return True if the note header contains a Generated: timestamp."""
    for line in text.split("\n")[:25]:
        if _GENERATED_RE.search(line):
            return True
    return False


# ---------------------------------------------------------------------------
# Scan
# ---------------------------------------------------------------------------

def scan_inbound_links(
    vault: Path,
    candidate_stems: frozenset[str],
    isolated_source_paths: frozenset[str],
) -> dict[str, list[str]]:
    """
    For each candidate stem, collect relative paths of non-isolated notes
    that wikilink to it, excluding notes within CANDIDATE_FOLDERS.
    """
    inbound: dict[str, list[str]] = {s: [] for s in candidate_stems}

    for md in vault.rglob("*.md"):
        rel = str(md.relative_to(vault)).replace("\\", "/")
        # Skip if this note is in a candidate folder (self-links don't count)
        top_folder = rel.split("/")[0]
        if top_folder in CANDIDATE_FOLDERS:
            continue
        # Skip if this note is from an isolated source
        if rel in isolated_source_paths:
            continue
        # Also skip if the stem is in isolated_source_paths (60J style)
        if md.stem in isolated_source_paths:
            continue

        try:
            text = md.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        for m in _WIKILINK_RE.finditer(text):
            ref = m.group(1).strip()
            if ref in inbound:
                inbound[ref].append(rel)

    return inbound


def scan_outbound_links(note_path: Path) -> list[str]:
    """Return list of wikilink targets from the note."""
    try:
        text = note_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    return [m.group(1).strip() for m in _WIKILINK_RE.finditer(text)]


def scan_review_candidates(
    vault_dir: Path | None = None,
    registry_paths: tuple[Path, ...] | None = None,
) -> list[dict[str, Any]]:
    """Scan CANDIDATE_FOLDERS and classify every .md note found."""
    vault = vault_dir or OBSIDIAN_VAULT
    isolated = load_isolated_source_paths(registry_paths)

    # Collect all note paths in scope
    note_paths: list[Path] = []
    for folder in CANDIDATE_FOLDERS:
        d = vault / folder
        if d.exists():
            note_paths.extend(sorted(d.rglob("*.md")))

    if not note_paths:
        return []

    candidate_stems = frozenset(n.stem for n in note_paths)
    inbound_map = scan_inbound_links(vault, candidate_stems, isolated)

    records: list[dict[str, Any]] = []
    for note in note_paths:
        stem     = note.stem
        rel_path = str(note.relative_to(vault)).replace("\\", "/")
        folder   = note.relative_to(vault).parts[0]

        try:
            text       = note.read_text(encoding="utf-8", errors="ignore")
            size_bytes = note.stat().st_size
        except OSError:
            text, size_bytes = "", 0

        inbound_refs  = inbound_map.get(stem, [])
        inbound_count = len(inbound_refs)
        outbound      = scan_outbound_links(note)
        classification, reason = classify_review_candidate(stem, inbound_count)

        records.append({
            "stem":             stem,
            "folder":           folder,
            "source_path":      rel_path,
            "classification":   classification,
            "reason":           reason,
            "inbound_count":    inbound_count,
            "inbound_sources":  inbound_refs[:5],   # cap to 5 for readability
            "outbound_count":   len(outbound),
            "size_bytes":       size_bytes,
            "machine_generated": is_machine_generated(text),
        })

    return records


# ---------------------------------------------------------------------------
# Build status + plan
# ---------------------------------------------------------------------------

def build_manual_memory_review_status(
    vault_dir:      Path | None = None,
    output_dir:     Path | None = None,
    registry_paths: tuple[Path, ...] | None = None,
) -> dict[str, Any]:
    """
    Scan candidate folders, classify notes, write review_status.json and
    review_plan.json. No mutation. No registry.
    """
    vault   = vault_dir  or OBSIDIAN_VAULT
    out_dir = output_dir or MANUAL_REVIEW_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = _now_iso()

    candidates = scan_review_candidates(vault, registry_paths)

    safe       = [c for c in candidates if c["classification"] == CLASSIFICATION_SAFE_REVIEW]
    needs_op   = [c for c in candidates if c["classification"] == CLASSIFICATION_NEEDS_OPERATOR]
    protected  = [c for c in candidates if c["classification"] == CLASSIFICATION_PROTECTED]

    # Current active note count (total minus all registered isolation)
    reg_paths = registry_paths if registry_paths is not None else _ISOLATION_REGISTRIES
    total_vault = sum(1 for _ in vault.rglob("*.md"))
    total_isolated = sum(
        len(_load_json(rp)) if isinstance(_load_json(rp), dict) else 0
        for rp in reg_paths
    )
    active_now = max(0, total_vault - total_isolated)

    # Projections — three scenarios (never claim <600 unless math supports it)
    proj_safe_only     = max(0, active_now - len(safe))
    proj_safe_plus_op  = max(0, active_now - len(safe) - len(needs_op))
    proj_all_16        = max(0, active_now - len(candidates))
    gap_to_600         = max(0, active_now - 600)

    # Folder breakdown
    folder_counts: dict[str, dict[str, int]] = {}
    for c in candidates:
        fc = folder_counts.setdefault(c["folder"], {
            CLASSIFICATION_SAFE_REVIEW: 0,
            CLASSIFICATION_NEEDS_OPERATOR: 0,
            CLASSIFICATION_PROTECTED: 0,
            "total": 0,
        })
        fc[c["classification"]] += 1
        fc["total"] += 1

    # --- review_plan.json ---
    plan: dict[str, Any] = {
        "generated_at":        ts,
        "total_candidates":    len(candidates),
        "safe_review_count":   len(safe),
        "needs_operator_count": len(needs_op),
        "protected_count":     len(protected),
        "active_now":          active_now,
        "gap_to_600":          gap_to_600,
        "projections": {
            "safe_only":              proj_safe_only,
            "safe_plus_needs_operator": proj_safe_plus_op,
            "all_candidates":         proj_all_16,
            "note": (
                "Projections assume isolation reduces active count by the candidate count. "
                "Reaching <600 requires scope beyond these 3 folders."
            ) if proj_safe_plus_op >= 600 else (
                "Isolating SAFE + NEEDS_OPERATOR notes brings active below 600."
            ),
        },
        "folder_breakdown":    folder_counts,
        "safe_review_notes":   safe,
        "needs_operator_notes": needs_op,
        "protected_notes":     [
            {k: v for k, v in p.items() if k != "inbound_sources"}
            for p in protected
        ],
        "advisory": (
            "Review-only output. No notes are moved, deleted, or automatically isolated. "
            "Operator decision is required for all NEEDS_OPERATOR items. "
            "PROTECTED items must not be isolated."
        ),
        "safety": _safety(),
    }
    _write_json(out_dir / REVIEW_PLAN_FILE, plan)

    # --- review_status.json ---
    status: dict[str, Any] = {
        "generated_at":        ts,
        "total_vault_notes":   total_vault,
        "total_isolated":      total_isolated,
        "active_now":          active_now,
        "gap_to_600":          gap_to_600,
        "total_candidates":    len(candidates),
        "safe_review_count":   len(safe),
        "needs_operator_count": len(needs_op),
        "protected_count":     len(protected),
        "projected_if_safe_only":        proj_safe_only,
        "projected_if_safe_plus_needs":  proj_safe_plus_op,
        "projected_if_all_candidates":   proj_all_16,
        "folder_breakdown":    folder_counts,
        "vault_mutated":       False,
        "safety":              _safety(),
    }
    _write_json(out_dir / REVIEW_STATUS_FILE, status)

    return status


# ---------------------------------------------------------------------------
# Read-only checks
# ---------------------------------------------------------------------------

def manual_review_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: last saved review status."""
    out_dir = output_dir or MANUAL_REVIEW_DIR
    path    = out_dir / REVIEW_STATUS_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --manual-memory-review-status first."}
    data = _load_json(path)
    return {
        "status":               "READY",
        "active_now":           data.get("active_now", 0),
        "gap_to_600":           data.get("gap_to_600", 0),
        "total_candidates":     data.get("total_candidates", 0),
        "safe_review_count":    data.get("safe_review_count", 0),
        "needs_operator_count": data.get("needs_operator_count", 0),
        "protected_count":      data.get("protected_count", 0),
        "projected_if_safe_only":       data.get("projected_if_safe_only", 0),
        "projected_if_safe_plus_needs": data.get("projected_if_safe_plus_needs", 0),
        "folder_breakdown":     data.get("folder_breakdown", {}),
        "vault_mutated":        False,
    }


def manual_review_plan_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: last saved review plan."""
    out_dir = output_dir or MANUAL_REVIEW_DIR
    path    = out_dir / REVIEW_PLAN_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --manual-memory-review-status first."}
    data = _load_json(path)
    return {
        "status":               "READY",
        "total_candidates":     data.get("total_candidates", 0),
        "safe_review_count":    data.get("safe_review_count", 0),
        "needs_operator_count": data.get("needs_operator_count", 0),
        "protected_count":      data.get("protected_count", 0),
        "projections":          data.get("projections", {}),
        "safe_review_notes":    data.get("safe_review_notes", []),
        "needs_operator_notes": data.get("needs_operator_notes", []),
        "vault_mutated":        False,
    }
