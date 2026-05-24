"""Operator-approved compression executor.

Default path is dry-run. Apply requires explicit operator approval.
No delete is performed; duplicates are moved to a scoped archive folder.
"""

from __future__ import annotations

import datetime
import json
import shutil
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT


OUTPUTS_ROOT = HERMES / "outputs"
PLAN_DIR = OUTPUTS_ROOT / "compression_plan"
EXTERNAL_COMPRESSION_DIR = OUTPUTS_ROOT / "external_compression"
INGESTION_GOVERNANCE_DIR = OUTPUTS_ROOT / "ingestion_governance"
POLICY_DIR = OBSIDIAN_VAULT / "69_COMPRESSION_EXECUTOR"

FOLDER_MAP = {
    "bridge_syntheses": OBSIDIAN_VAULT / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "bridge_syntheses",
    "discovery_candidates": OBSIDIAN_VAULT / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates",
}


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")


def _safety(vault_mutated: bool = False) -> dict[str, bool]:
    return {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "replay_trading_runtime_executed": False,
        "compression_apply_vault_mutation": vault_mutated,
        "files_deleted": False,
    }


def ensure_policy_docs(vault_root: Path = OBSIDIAN_VAULT) -> list[str]:
    policy_dir = vault_root / "69_COMPRESSION_EXECUTOR"
    policy_dir.mkdir(parents=True, exist_ok=True)
    docs = {
        "COMPRESSION_EXECUTOR_POLICY.md": "# Compression Executor Policy\n\nDefault mode is dry-run. No deletion. Apply requires operator approval.\n",
        "OPERATOR_APPROVAL_POLICY.md": "# Operator Approval Policy\n\nApply requires `--compression-executor-apply --operator-approved`.\n",
        "ARCHIVE_SAFETY_POLICY.md": "# Archive Safety Policy\n\nPreserve one representative per cluster. Move duplicates only; never delete.\n",
    }
    written = []
    for name, text in docs.items():
        path = policy_dir / name
        if not path.exists():
            path.write_text(text, encoding="utf-8")
        written.append(str(path))
    return written


def _note_path(vault_root: Path, folder: str, stem: str) -> Path:
    mapping = {
        "bridge_syntheses": vault_root / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "bridge_syntheses",
        "discovery_candidates": vault_root / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates",
    }
    return mapping.get(folder, vault_root / folder) / f"{stem}.md"


def build_compression_plan(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    outputs_root: Path = OUTPUTS_ROOT,
) -> dict[str, Any]:
    ensure_policy_docs(vault_root)
    clusters_path = outputs_root / "external_compression" / "external_duplicate_clusters.json"
    registry_path = outputs_root / "ingestion_governance" / "historical_saturation_registry.json"
    clusters = _read_json(clusters_path).get("clusters", [])
    registry = _read_json(registry_path)

    plan_clusters = []
    move_count = 0
    for cluster in clusters:
        notes = [str(n) for n in cluster.get("notes", [])]
        if not notes:
            continue
        representative = notes[0]
        move_candidates = notes[1:]
        folder = str(cluster.get("folder", ""))
        plan_clusters.append({
            "cluster_key": str(cluster.get("cluster_key", "")),
            "folder": folder,
            "representative": representative,
            "representative_path": str(_note_path(vault_root, folder, representative)),
            "move_candidates": move_candidates,
            "move_count": len(move_candidates),
            "source_size": int(cluster.get("size", len(notes))),
        })
        move_count += len(move_candidates)

    result = {
        "generated_at": _now(),
        "mode": "PLAN",
        "cluster_count": len(plan_clusters),
        "move_candidate_count": move_count,
        "historical_registry_loaded": bool(registry),
        "clusters": plan_clusters,
        "policy_docs": ensure_policy_docs(vault_root),
        "safety": _safety(False),
    }
    _write_json(outputs_root / "compression_plan" / "compression_executor_plan.json", result)
    return result


def dry_run_compression(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    outputs_root: Path = OUTPUTS_ROOT,
) -> dict[str, Any]:
    plan = build_compression_plan(vault_root=vault_root, outputs_root=outputs_root)
    result = {
        **plan,
        "mode": "DRY_RUN",
        "would_move_count": plan["move_candidate_count"],
        "moved_count": 0,
        "vault_mutated": False,
        "safety": _safety(False),
    }
    _write_json(outputs_root / "compression_plan" / "compression_executor_dry_run.json", result)
    return result


def apply_compression(
    *,
    vault_root: Path = OBSIDIAN_VAULT,
    outputs_root: Path = OUTPUTS_ROOT,
    operator_approved: bool = False,
) -> dict[str, Any]:
    plan = build_compression_plan(vault_root=vault_root, outputs_root=outputs_root)
    if not operator_approved:
        result = {
            **plan,
            "mode": "APPLY",
            "status": "BLOCKED_NEEDS_OPERATOR_APPROVAL",
            "moved_count": 0,
            "vault_mutated": False,
            "safety": _safety(False),
        }
        _write_json(outputs_root / "compression_plan" / "compression_executor_apply_report.json", result)
        return result

    moved = []
    for cluster in plan["clusters"]:
        folder = cluster["folder"]
        archive_dir = vault_root / "69_COMPRESSION_EXECUTOR" / "ARCHIVED_DUPLICATES" / folder
        archive_dir.mkdir(parents=True, exist_ok=True)
        for stem in cluster["move_candidates"]:
            src = _note_path(vault_root, folder, stem)
            if not src.exists():
                continue
            dst = archive_dir / src.name
            if dst.exists():
                dst = archive_dir / f"{src.stem}-{int(datetime.datetime.now().timestamp())}{src.suffix}"
            shutil.move(str(src), str(dst))
            moved.append({"from": str(src), "to": str(dst)})

    result = {
        **plan,
        "mode": "APPLY",
        "status": "APPLIED",
        "moved_count": len(moved),
        "moved": moved,
        "vault_mutated": bool(moved),
        "safety": _safety(bool(moved)),
    }
    _write_json(outputs_root / "compression_plan" / "compression_executor_apply_report.json", result)
    return result
