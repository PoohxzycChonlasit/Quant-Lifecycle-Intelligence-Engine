"""
Phase 60J: Decision Memory Orphan Isolation
Advisory isolator for archived/test decision-memory orphans.

Reads Phase 60I orphan report, classifies isolation candidates, and (with
operator approval) writes an isolation registry that excludes archived/test
orphans from active graph pressure calculations.

Isolation means: the stem is recorded in the registry so downstream consumers
can skip it. No files are moved, deleted, renamed, or relinked.
"""
from __future__ import annotations

import datetime
import json
import re
from pathlib import Path
from typing import Any

from hermes_paths import HERMES

ORPHAN_ISOLATION_DIR    = HERMES / "outputs" / "decision_orphan_isolation"
POST_COMPRESSION_DIR    = HERMES / "outputs" / "post_compression_graph_repair"
ISOLATION_REGISTRY_FILE = "isolated_decisions.json"

# Isolation eligibility labels
REASON_ARCHIVED    = "ARCHIVED_STATE"
REASON_TEST_STEM   = "TEST_STEM"
REASON_STUB        = "DRAFT_STUB"

# Protection labels (never isolated)
PROTECTED_CLASSES = frozenset(["NEAR_MISS", "TRUE_ORPHAN", "ACTIVE_ISOLATED"])

# Stem patterns that indicate test/smoke/synthetic notes (case-insensitive)
_TEST_PATTERNS = re.compile(
    r"(_Test_|_Test$|Test_Proposal|_Smoke_|_Smoke$|CLI_Unit_Test|CLI_Subprocess"
    r"|Move_Test|Invalid_Move|Invalidation_Move|Valid_Invalidation"
    r"|Multi-Link_Proposal|Full_Smoke|Phase_58F_Cleanup_Archive"
    r"|Synthetic_CLI|Summary_Count_Test)",
    re.IGNORECASE,
)

# Schema/template files that are structural scaffolding, not real decisions
_SCHEMA_STEMS = frozenset([
    "DECISION_CAPTURE_SCHEMA",
    "DECISION_LIFECYCLE",
    "OPERATOR_REVIEW_TEMPLATE",
    "PROPOSAL_STATUS_MATRIX",
    "README",
])


def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "files_moved": False,
        "files_deleted": False,
        "links_modified": False,
        "vault_mutated": False,
        "runtime_modified": False,
        "trading_modified": False,
        "notes_merged": False,
    }


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------------------
# Classification helpers
# ---------------------------------------------------------------------------

def is_test_stem(stem: str) -> bool:
    """Return True if the stem matches known test/smoke/synthetic patterns."""
    if stem in _SCHEMA_STEMS:
        return True
    return bool(_TEST_PATTERNS.search(stem))


def classify_isolation_eligibility(
    stem: str,
    classification: str,
    capture_state: str,
) -> tuple[bool, str]:
    """Return (eligible, reason) for isolation candidacy.

    Only ARCHIVED_STATE and TEST_STEM notes are eligible.
    Real operator decisions (NEAR_MISS, TRUE_ORPHAN without test pattern) are protected.
    """
    if capture_state == "ARCHIVED" or classification == REASON_ARCHIVED:
        return True, REASON_ARCHIVED

    if classification == "DRAFT_STUB":
        # Stubs are structural, not real decisions
        return True, REASON_STUB

    if is_test_stem(stem):
        return True, REASON_TEST_STEM

    return False, "PROTECTED"


# ---------------------------------------------------------------------------
# Isolation plan builder
# ---------------------------------------------------------------------------

def build_isolation_plan(
    orphan_report_dir: Path | None = None,
) -> dict[str, Any]:
    """Read Phase 60I orphan report and build an advisory isolation plan.

    Returns plan dict with:
      - eligible: list of stems to isolate
      - protected: list of stems to keep in active graph
      - summary counts
    Does NOT write anything.
    """
    rpt_dir = orphan_report_dir or POST_COMPRESSION_DIR
    report = _load_json(rpt_dir / "decision_orphan_report.json")

    orphans: list[dict[str, Any]] = report.get("classified_orphans", [])
    total_dm: int = report.get("total_decision_notes", 0)

    eligible: list[dict[str, Any]] = []
    protected: list[dict[str, Any]] = []
    reason_counts: dict[str, int] = {}

    for orphan in orphans:
        stem = orphan.get("note_stem", "")
        cls  = orphan.get("classification", "")
        cap  = orphan.get("capture_state", "UNKNOWN")

        can_isolate, reason = classify_isolation_eligibility(stem, cls, cap)

        if can_isolate:
            eligible.append({
                "note_stem": stem,
                "classification": cls,
                "isolation_reason": reason,
                "capture_state": cap,
            })
            reason_counts[reason] = reason_counts.get(reason, 0) + 1
        else:
            protected.append({
                "note_stem": stem,
                "classification": cls,
                "protection_reason": "REAL_DECISION",
                "capture_state": cap,
            })

    ts = _now_iso()
    return {
        "generated_at": ts,
        "source_report": str(rpt_dir / "decision_orphan_report.json"),
        "total_decision_notes": total_dm,
        "total_orphans": len(orphans),
        "eligible_count": len(eligible),
        "protected_count": len(protected),
        "reason_counts": reason_counts,
        "eligible": eligible,
        "protected": protected,
        "advisory": "Dry-run plan — no isolation applied.",
        "safety": _safety(),
    }


# ---------------------------------------------------------------------------
# Apply isolation
# ---------------------------------------------------------------------------

def apply_isolation(
    plan: dict[str, Any],
    output_dir: Path | None = None,
    operator_approved: bool = False,
) -> dict[str, Any]:
    """Write isolation registry from a pre-built plan.

    Requires operator_approved=True; otherwise returns dry-run result unchanged.
    Registry is append-only: existing isolated stems are preserved.
    """
    out_dir = output_dir or ORPHAN_ISOLATION_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    if not operator_approved:
        return {
            "status": "DRY_RUN",
            "message": "Pass --operator-approved to apply isolation.",
            "eligible_count": plan.get("eligible_count", 0),
            "isolated_count": 0,
            "safety": _safety(),
        }

    registry_path = out_dir / ISOLATION_REGISTRY_FILE
    existing = _load_json(registry_path)
    registry: dict[str, Any] = existing if isinstance(existing, dict) else {}

    ts = _now_iso()
    newly_isolated = 0

    for entry in plan.get("eligible", []):
        stem = entry["note_stem"]
        if stem not in registry:
            registry[stem] = {
                "isolated_at": ts,
                "isolation_reason": entry["isolation_reason"],
                "classification": entry["classification"],
                "capture_state": entry["capture_state"],
                "operator_approved": True,
            }
            newly_isolated += 1
        # If already present: preserve existing record (append-only)

    _write_json(registry_path, registry)

    # Write isolation summary
    summary = {
        "generated_at": ts,
        "total_isolated_ever": len(registry),
        "newly_isolated": newly_isolated,
        "eligible_count": plan.get("eligible_count", 0),
        "protected_count": plan.get("protected_count", 0),
        "reason_counts": plan.get("reason_counts", {}),
        "operator_approved": True,
        "safety": _safety(),
    }
    _write_json(out_dir / "isolation_summary.json", summary)

    return {
        "status": "APPLIED",
        "total_isolated_ever": len(registry),
        "newly_isolated": newly_isolated,
        "eligible_count": plan.get("eligible_count", 0),
        "protected_count": plan.get("protected_count", 0),
        "safety": _safety(),
    }


# ---------------------------------------------------------------------------
# Full pipeline entry points
# ---------------------------------------------------------------------------

def build_isolation_dry_run(
    orphan_report_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    """Build isolation plan and write dry-run outputs. No registry changes."""
    out_dir = output_dir or ORPHAN_ISOLATION_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    plan = build_isolation_plan(orphan_report_dir)
    _write_json(out_dir / "isolation_plan.json", plan)

    return {
        "status": "DRY_RUN",
        "eligible_count": plan["eligible_count"],
        "protected_count": plan["protected_count"],
        "reason_counts": plan["reason_counts"],
        "total_orphans": plan["total_orphans"],
        "total_decision_notes": plan["total_decision_notes"],
        "plan_path": str(out_dir / "isolation_plan.json"),
        "safety": _safety(),
    }


def build_isolation_apply(
    orphan_report_dir: Path | None = None,
    output_dir: Path | None = None,
    operator_approved: bool = False,
) -> dict[str, Any]:
    """Build plan and apply (if approved). Always writes isolation_plan.json."""
    out_dir = output_dir or ORPHAN_ISOLATION_DIR
    plan = build_isolation_plan(orphan_report_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    _write_json(out_dir / "isolation_plan.json", plan)
    return apply_isolation(plan, out_dir, operator_approved=operator_approved)


# ---------------------------------------------------------------------------
# Read-only status checks
# ---------------------------------------------------------------------------

def isolation_plan_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: current isolation plan summary."""
    out_dir = output_dir or ORPHAN_ISOLATION_DIR
    path = out_dir / "isolation_plan.json"
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False,
                "message": "Run --decision-orphan-isolation-dry-run first."}
    data = _load_json(path)
    return {
        "status": "READY",
        "eligible_count": data.get("eligible_count", 0),
        "protected_count": data.get("protected_count", 0),
        "reason_counts": data.get("reason_counts", {}),
        "top_eligible": data.get("eligible", [])[:10],
        "top_protected": data.get("protected", [])[:5],
        "vault_mutated": False,
    }


def isolation_registry_check(output_dir: Path | None = None) -> dict[str, Any]:
    """Read-only: current isolation registry state."""
    out_dir = output_dir or ORPHAN_ISOLATION_DIR
    registry_path = out_dir / ISOLATION_REGISTRY_FILE
    if not registry_path.exists():
        return {"status": "NOT_APPLIED", "vault_mutated": False,
                "total_isolated": 0, "message": "No isolation applied yet."}
    registry = _load_json(registry_path)
    if not isinstance(registry, dict):
        registry = {}
    reason_counts: dict[str, int] = {}
    for entry in registry.values():
        r = entry.get("isolation_reason", "UNKNOWN")
        reason_counts[r] = reason_counts.get(r, 0) + 1
    return {
        "status": "APPLIED",
        "total_isolated": len(registry),
        "reason_counts": reason_counts,
        "vault_mutated": False,
    }
