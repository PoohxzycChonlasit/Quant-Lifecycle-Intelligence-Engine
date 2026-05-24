"""
governance_consolidation_audit.py — Phase 60A: Governance Consolidation Audit.

Read-only audit of the full governance stack (Phase 59A–59H).
Reads existing engine output files. Writes 4 JSON summaries to
outputs/governance_consolidation/.

Advisory only. No mutation. No execution. No new modules. No replay.
"""

from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES
from hermes_governance_router import (
    compute_executable_reality,
    normalize_state,
    STATE_SEVERITY,
)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

CONSOLIDATION_DIR = HERMES / "outputs" / "governance_consolidation"
OUTPUTS_BASE = HERMES / "outputs"

GOVERNANCE_HEALTH_JSON = CONSOLIDATION_DIR / "governance_health.json"
GOVERNANCE_INVENTORY_JSON = CONSOLIDATION_DIR / "governance_inventory.json"
GOVERNANCE_RISKS_JSON = CONSOLIDATION_DIR / "governance_risks.json"
CONSOLIDATION_SUMMARY_JSON = CONSOLIDATION_DIR / "consolidation_summary.json"

_SAFETY_BLOCK: dict[str, bool] = {
    "runtime_modified": False,
    "trading_modified": False,
    "vault_mutated": False,
}

# ---------------------------------------------------------------------------
# Module registry — one entry per governance subsystem
# ---------------------------------------------------------------------------

MODULE_REGISTRY: list[dict[str, Any]] = [
    {
        "id": "research-attention",
        "phase": "59A",
        "name": "Research Attention Engine",
        "module": "research_attention_engine",
        "output_path": "governance/attention_status.json",
        "state_field": "overall_health",
        "cli_commands": ["--attention-status", "--attention-budget"],
        "telegram_formatter": "format_attention_status_card",
        "vault_folder": "58_ATTENTION_ENGINE",
        "status": "ACTIVE",
    },
    {
        "id": "decision-memory",
        "phase": "59C",
        "name": "Decision Memory",
        "module": "decision_memory_capture",
        "output_path": "decision_memory/decision_memory_status.json",
        "state_field": None,  # computed from records_needing_operator_attention
        "cli_commands": ["--decision-memory-status", "--decision-memory-capture"],
        "telegram_formatter": "format_decision_memory_card",
        "vault_folder": "60_DECISION_MEMORY",
        "status": "ACTIVE",
    },
    {
        "id": "memory-decay",
        "phase": "59D",
        "name": "Memory Decay Engine",
        "module": "memory_decay_engine",
        "output_path": "memory_decay/memory_decay_status.json",
        "state_field": "overall_health",
        "cli_commands": ["--memory-decay-status", "--memory-decay-build"],
        "telegram_formatter": "format_memory_decay_card",
        "vault_folder": "61_MEMORY_DECAY",
        "status": "ACTIVE",
    },
    {
        "id": "ontology-pressure",
        "phase": "pre-59A",
        "name": "Ontology Pressure Monitor",
        "module": "ontology_pressure_monitor",
        "output_path": "ontology_pressure/ontology_pressure_status.json",
        "state_field": "overall_health",
        "cli_commands": ["--ontology-pressure", "--entity-capacity", "--memory-debt", "--growth-pressure"],
        "telegram_formatter": "format_ontology_pressure_card",
        "vault_folder": "57_ONTOLOGY_PRESSURE",
        "status": "ACTIVE",
    },
    {
        "id": "compression",
        "phase": "59E",
        "name": "Cognition Compression Engine",
        "module": "cognition_compression_engine",
        "output_path": "compression/compression_status.json",
        "state_field": "compression_state",
        "cli_commands": ["--compression-status", "--duplicate-report"],
        "telegram_formatter": "format_compression_card",
        "vault_folder": "62_COGNITION_COMPRESSION",
        "status": "ACTIVE",
    },
    {
        "id": "graph-health",
        "phase": "59E",
        "name": "Graph Repair Monitor",
        "module": "graph_repair_monitor",
        "output_path": "graph_repair/graph_repair_status.json",
        "state_field": "graph_health",
        "cli_commands": ["--graph-repair-status", "--orphan-clusters"],
        "telegram_formatter": "format_graph_health_card",
        "vault_folder": "62_COGNITION_COMPRESSION",
        "status": "ACTIVE",
    },
    {
        "id": "external-queue",
        "phase": "59F",
        "name": "External Research Dedup Planner",
        "module": "external_research_dedup_planner",
        "output_path": "external_compression/external_dedup_status.json",
        "state_field": "risk_state",
        "cli_commands": [
            "--external-dedup-status",
            "--external-duplicate-report",
            "--external-compression-review",
            "--external-ingestion-repeat-report",
        ],
        "telegram_formatter": "format_external_queue_card",
        "vault_folder": "63_EXTERNAL_RESEARCH_COMPRESSION",
        "status": "ACTIVE",
    },
    {
        "id": "governance-router",
        "phase": "59G",
        "name": "Governance Router",
        "module": "hermes_governance_router",
        "output_path": "governance/governance_notification_log.json",
        "state_field": "executable_reality_state",
        "cli_commands": ["--governance-notify", "--governance-status"],
        "telegram_formatter": "format_executable_reality_card",
        "vault_folder": "64_GOVERNANCE_ROUTER",
        "status": "ACTIVE",
    },
    {
        "id": "operator-actions",
        "phase": "59H",
        "name": "Operator Action Center",
        "module": "operator_action_center",
        "output_path": "operator_actions/action_queue.json",
        "state_field": None,  # derived from total_actions / critical_actions
        "cli_commands": ["--operator-actions", "--operator-action-status"],
        "telegram_formatter": "format_operator_action_card",
        "vault_folder": "65_OPERATOR_ACTIONS",
        "status": "ACTIVE",
    },
]

# Systems identified as needed but not yet built
MISSING_SYSTEMS: list[dict[str, str]] = [
    {
        "id": "ingestion-dedup-gate",
        "name": "Ingestion Dedup Gate",
        "description": (
            "Before writing a new external note, check if a note with the same cluster "
            "key already exists. Prevents repeated ingestion at source."
        ),
        "referenced_in": "63_EXTERNAL_RESEARCH_COMPRESSION/REPEATED_INGESTION_POLICY.md",
        "priority": "HIGH",
        "blocks": "external-queue CRITICAL state resolution",
    },
    {
        "id": "query-cooldown",
        "name": "Discovery Query Cooldown",
        "description": (
            "Prevent re-running the same discovery query within N days. "
            "Reduces repeated ingestion of same topic clusters."
        ),
        "referenced_in": "63_EXTERNAL_RESEARCH_COMPRESSION/REPEATED_INGESTION_POLICY.md",
        "priority": "HIGH",
        "blocks": "repeated ingestion batch growth",
    },
    {
        "id": "auto-compression-executor",
        "name": "Compression Executor",
        "description": (
            "Operator-approved automatic archival of duplicate clusters. "
            "Currently all compression is manual per COMPRESSION_SAFETY.md."
        ),
        "referenced_in": "62_COGNITION_COMPRESSION/COMPRESSION_SAFETY.md",
        "priority": "MEDIUM",
        "blocks": "compression state resolution speed",
    },
    {
        "id": "governance-dashboard-live",
        "name": "Live Governance Web Dashboard",
        "description": (
            "Real-time web dashboard showing all 6 governance channels + executable reality. "
            "Currently available only via Telegram and CLI."
        ),
        "referenced_in": "66_GOVERNANCE_CONSOLIDATION/SYSTEM_HEALTH_REPORT.md",
        "priority": "LOW",
        "blocks": "None",
    },
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _decision_memory_state(data: dict[str, Any]) -> str:
    attention = int(data.get("records_needing_operator_attention", 0) or 0)
    if attention > 5:
        return "CRITICAL"
    if attention > 2:
        return "HIGH"
    if attention > 0:
        return "WARNING"
    return "NORMAL"


def _operator_actions_state(data: dict[str, Any]) -> str:
    critical = int(data.get("critical_actions", 0) or 0)
    high = int(data.get("high_actions", 0) or 0)
    warning = int(data.get("warning_actions", 0) or 0)
    if critical > 0:
        return "CRITICAL"
    if high > 0:
        return "HIGH"
    if warning > 0:
        return "WARNING"
    return "NORMAL"


def _extract_module_state(module: dict[str, Any], data: dict[str, Any]) -> str:
    if not data:
        return "UNKNOWN"
    mid = module["id"]
    if mid == "decision-memory":
        return _decision_memory_state(data)
    if mid == "operator-actions":
        return _operator_actions_state(data)
    state_field = module.get("state_field")
    if state_field:
        raw = data.get(state_field, "UNKNOWN")
        return normalize_state(str(raw))
    return "UNKNOWN"


# ---------------------------------------------------------------------------
# Build functions
# ---------------------------------------------------------------------------

def read_all_module_states(
    outputs_base: Path,
) -> dict[str, dict[str, Any]]:
    """Read all module output files. Returns {module_id: data}."""
    states: dict[str, dict[str, Any]] = {}
    for module in MODULE_REGISTRY:
        path = outputs_base / module["output_path"]
        states[module["id"]] = _read_json(path)
    return states


def build_governance_health(
    module_states: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Compute consolidated governance health across all registered modules."""
    channel_states: dict[str, str] = {}
    channel_details: dict[str, dict[str, Any]] = {}

    for module in MODULE_REGISTRY:
        mid = module["id"]
        data = module_states.get(mid, {})
        state = _extract_module_state(module, data)
        channel_states[mid] = state
        generated_at = data.get("generated_at", "") if data else ""
        channel_details[mid] = {
            "state": state,
            "phase": module["phase"],
            "name": module["name"],
            "last_updated": generated_at[:19] if generated_at else "NEVER",
            "output_exists": bool(data),
        }

    reality = compute_executable_reality(
        {k: v for k, v in channel_states.items() if k != "governance-router"}
    )

    counts: dict[str, int] = {"CRITICAL": 0, "HIGH": 0, "WARNING": 0, "NORMAL": 0, "UNKNOWN": 0}
    for state in channel_states.values():
        norm = normalize_state(state)
        counts[norm if norm in counts else "UNKNOWN"] += 1

    return {
        "generated_at": _now_iso(),
        "overall_governance_health": reality["overall_state"],
        "channel_health": channel_details,
        "executable_reality": reality,
        "critical_count": counts["CRITICAL"],
        "high_count": counts["HIGH"],
        "warning_count": counts["WARNING"],
        "normal_count": counts["NORMAL"],
        "unknown_count": counts["UNKNOWN"],
        "action_required": reality["action_required"],
        "safety": dict(_SAFETY_BLOCK),
    }


def build_governance_inventory() -> dict[str, Any]:
    """Build a complete inventory of all governance modules."""
    return {
        "generated_at": _now_iso(),
        "audit_phase": "60A",
        "phases_audited": ["59A", "59C", "59D", "59E", "59F", "59G", "59H"],
        "total_modules": len(MODULE_REGISTRY),
        "active_modules": sum(1 for m in MODULE_REGISTRY if m["status"] == "ACTIVE"),
        "modules": [
            {
                "id": m["id"],
                "phase": m["phase"],
                "name": m["name"],
                "module_file": f"{m['module']}.py",
                "output_path": m["output_path"],
                "cli_commands": m["cli_commands"],
                "telegram_formatter": m["telegram_formatter"],
                "vault_folder": m["vault_folder"],
                "status": m["status"],
            }
            for m in MODULE_REGISTRY
        ],
        "missing_systems": MISSING_SYSTEMS,
        "missing_count": len(MISSING_SYSTEMS),
        "safety": dict(_SAFETY_BLOCK),
    }


def build_governance_risks(
    module_states: dict[str, dict[str, Any]],
    health: dict[str, Any],
) -> dict[str, Any]:
    """Identify current governance risks from live module states."""
    critical_risks: list[dict[str, str]] = []
    high_risks: list[dict[str, str]] = []
    warning_risks: list[dict[str, str]] = []

    ch = health.get("channel_health", {})

    # --- Compression ---
    comp = module_states.get("compression", {})
    if ch.get("compression", {}).get("state") == "CRITICAL":
        critical_risks.append({
            "id": "compression-critical",
            "channel": "compression",
            "risk": "Duplicate cluster backlog: 200+ duplicate pairs, 177 compression candidates",
            "metric": f"dup_pairs={comp.get('duplicate_pair_count', '?')} candidates={comp.get('compression_candidate_count', '?')}",
            "action": "Run --duplicate-report and archive excess notes per COMPRESSION_SAFETY.md",
        })

    # --- External Queue ---
    ext = module_states.get("external-queue", {})
    if ch.get("external-queue", {}).get("state") == "CRITICAL":
        dup_ratio = float(ext.get("dup_note_ratio", 0) or 0)
        critical_risks.append({
            "id": "external-queue-critical",
            "channel": "external-queue",
            "risk": (
                f"External queue is {dup_ratio:.1%} duplicate notes. "
                f"Largest cluster: {ext.get('max_cluster_size', '?')} notes."
            ),
            "metric": (
                f"dup_notes={ext.get('dup_note_count', '?')} "
                f"clusters={ext.get('cluster_count', '?')} "
                f"repeat_batches={ext.get('repeated_ingestion_batch_count', '?')}"
            ),
            "action": "Run --external-dedup-status. Halt ingestion. Apply dedup gate.",
        })

    # --- Ontology Pressure ---
    ont = module_states.get("ontology-pressure", {})
    if ch.get("ontology-pressure", {}).get("state") == "CRITICAL":
        pstates = ont.get("pressure_states", {})
        crit_dims = [k for k, v in pstates.items() if v == "CRITICAL"]
        high_dims = [k for k, v in pstates.items() if v == "HIGH"]
        critical_risks.append({
            "id": "ontology-pressure-critical",
            "channel": "ontology-pressure",
            "risk": (
                f"Ontology pressure critical on {len(crit_dims)} dimensions: {', '.join(crit_dims)}. "
                f"High on: {', '.join(high_dims)}."
            ),
            "metric": (
                f"note_count={ont.get('tracked_metrics', {}).get('note_count', '?')} "
                f"queue_size={ont.get('tracked_metrics', {}).get('queue_size', '?')} "
                f"orphan_ratio={ont.get('tracked_metrics', {}).get('orphan_ratio', '?')}"
            ),
            "action": "Pause bridge generation. Review ontology_pressure_status.json.",
        })

    # --- Research Attention ---
    att = module_states.get("research-attention", {})
    if ch.get("research-attention", {}).get("state") in ("CRITICAL", "HIGH"):
        pressure = att.get("pressure", {})
        mem_pct = float(pressure.get("memory_pressure_pct", 0) or 0)
        total_notes = int(pressure.get("total_notes", 0) or 0)
        state = ch["research-attention"]["state"]
        risk_entry = {
            "id": "research-attention-pressure",
            "channel": "research-attention",
            "risk": f"Research memory pressure at {mem_pct:.1f}% with {total_notes} notes",
            "metric": f"memory_pressure_pct={mem_pct:.1f} total_notes={total_notes}",
            "action": "Reduce note intake. Run research lifecycle to archive stale notes.",
        }
        if state == "CRITICAL":
            critical_risks.append(risk_entry)
        else:
            high_risks.append(risk_entry)

    # --- Graph Health ---
    grp = module_states.get("graph-health", {})
    graph_state = ch.get("graph-health", {}).get("state", "UNKNOWN")
    if graph_state in ("CRITICAL", "WARNING"):
        orphan_ratio = float(grp.get("orphan_ratio", 0) or 0)
        orphan_count = int(grp.get("orphan_count", 0) or 0)
        gov_gaps = int(grp.get("governance_gap_count", 0) or 0)
        bidir = float(grp.get("bidirectional_density", 0) or 0)
        risk_entry = {
            "id": "graph-fragmentation",
            "channel": "graph-health",
            "risk": (
                f"Graph fragmentation: {orphan_ratio:.1%} orphan ratio ({orphan_count} orphans), "
                f"bidir density {bidir:.4f}, {gov_gaps} governance gaps"
            ),
            "metric": (
                f"orphan_ratio={orphan_ratio:.4f} orphans={orphan_count} "
                f"bidir={bidir:.4f} gov_gaps={gov_gaps}"
            ),
            "action": "Run --orphan-clusters and add Obsidian wikilinks to connect isolated notes.",
        }
        if graph_state == "CRITICAL":
            critical_risks.append(risk_entry)
        else:
            warning_risks.append(risk_entry)

    # --- Decision Memory ---
    dec = module_states.get("decision-memory", {})
    dec_state = ch.get("decision-memory", {}).get("state", "UNKNOWN")
    if dec_state in ("CRITICAL", "HIGH", "WARNING"):
        attention = int(dec.get("records_needing_operator_attention", 0) or 0)
        draft = dec.get("state_counts", {}).get("DRAFT", 0)
        risk_entry = {
            "id": "decision-backlog",
            "channel": "decision-memory",
            "risk": f"{attention} decision records awaiting operator attention. {draft} in DRAFT state.",
            "metric": f"attention={attention} draft={draft} total={dec.get('total_records', '?')}",
            "action": "Review decision_memory_status.json. Resolve pending records.",
        }
        if dec_state == "CRITICAL":
            critical_risks.append(risk_entry)
        elif dec_state == "HIGH":
            high_risks.append(risk_entry)
        else:
            warning_risks.append(risk_entry)

    # --- Missing systems as structural risks ---
    for ms in MISSING_SYSTEMS:
        if ms["priority"] in ("HIGH", "CRITICAL"):
            high_risks.append({
                "id": f"missing-{ms['id']}",
                "channel": "architecture",
                "risk": f"Missing system: {ms['name']} — {ms['description']}",
                "metric": f"blocks={ms['blocks']}",
                "action": f"Build {ms['name']} to resolve. See {ms['referenced_in']}.",
            })

    return {
        "generated_at": _now_iso(),
        "risk_count": len(critical_risks) + len(high_risks) + len(warning_risks),
        "critical_count": len(critical_risks),
        "high_count": len(high_risks),
        "warning_count": len(warning_risks),
        "critical_risks": critical_risks,
        "high_risks": high_risks,
        "warning_risks": warning_risks,
        "missing_systems": MISSING_SYSTEMS,
        "safety": dict(_SAFETY_BLOCK),
    }


def build_consolidation_summary(
    health: dict[str, Any],
    inventory: dict[str, Any],
    risks: dict[str, Any],
    module_states: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Build overall audit summary."""
    ext = module_states.get("external-queue", {})
    comp = module_states.get("compression", {})
    grp = module_states.get("graph-health", {})
    dec = module_states.get("decision-memory", {})
    ops = module_states.get("operator-actions", {})
    att = module_states.get("research-attention", {})

    return {
        "generated_at": _now_iso(),
        "audit_phase": "60A",
        "phases_audited": ["59A", "59C", "59D", "59E", "59F", "59G", "59H"],
        "overall_governance_health": health.get("overall_governance_health", "UNKNOWN"),
        "active_modules": inventory.get("active_modules", 0),
        "total_modules": inventory.get("total_modules", 0),
        "missing_systems": inventory.get("missing_count", 0),
        "critical_channels": health.get("executable_reality", {}).get("critical_channels", []),
        "warning_channels": health.get("executable_reality", {}).get("warning_channels", []),
        "operator_load": {
            "total_actions": ops.get("total_actions", 0),
            "critical_actions": ops.get("critical_actions", 0),
            "escalation_required": bool(ops.get("critical_actions", 0)),
        },
        "pressure_summary": {
            "ontology_pressure_state": health["channel_health"].get("ontology-pressure", {}).get("state", "UNKNOWN"),
            "compression_state": health["channel_health"].get("compression", {}).get("state", "UNKNOWN"),
            "external_queue_state": health["channel_health"].get("external-queue", {}).get("state", "UNKNOWN"),
            "note_count": att.get("pressure", {}).get("total_notes", 0),
            "memory_pressure_pct": att.get("pressure", {}).get("memory_pressure_pct", 0.0),
        },
        "duplication_summary": {
            "compression_dup_pairs": comp.get("duplicate_pair_count", 0),
            "compression_candidates": comp.get("compression_candidate_count", 0),
            "external_dup_notes": ext.get("dup_note_count", 0),
            "external_dup_ratio": ext.get("dup_note_ratio", 0.0),
            "external_clusters": ext.get("cluster_count", 0),
            "external_max_cluster": ext.get("max_cluster_size", 0),
        },
        "graph_summary": {
            "graph_health": health["channel_health"].get("graph-health", {}).get("state", "UNKNOWN"),
            "orphan_count": grp.get("orphan_count", 0),
            "orphan_ratio": grp.get("orphan_ratio", 0.0),
            "bidirectional_density": grp.get("bidirectional_density", 0.0),
            "governance_gaps": grp.get("governance_gap_count", 0),
        },
        "decision_summary": {
            "total_records": dec.get("total_records", 0),
            "attention_needed": dec.get("records_needing_operator_attention", 0),
            "draft_count": dec.get("state_counts", {}).get("DRAFT", 0),
            "state_counts": dec.get("state_counts", {}),
        },
        "risks": {
            "total": risks.get("risk_count", 0),
            "critical": risks.get("critical_count", 0),
            "high": risks.get("high_count", 0),
            "warning": risks.get("warning_count", 0),
        },
        "safety": dict(_SAFETY_BLOCK),
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run_consolidation_audit(
    output_dir: Path | None = None,
    outputs_base: Path | None = None,
) -> dict[str, Any]:
    """Run full governance consolidation audit. Write 4 JSON files.

    Read-only. Advisory only. No mutation.
    """
    out_dir = output_dir or CONSOLIDATION_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    base = outputs_base or OUTPUTS_BASE

    module_states = read_all_module_states(base)
    health = build_governance_health(module_states)
    inventory = build_governance_inventory()
    risks = build_governance_risks(module_states, health)
    summary = build_consolidation_summary(health, inventory, risks, module_states)

    _write_json(out_dir / "governance_health.json", health)
    _write_json(out_dir / "governance_inventory.json", inventory)
    _write_json(out_dir / "governance_risks.json", risks)
    _write_json(out_dir / "consolidation_summary.json", summary)

    return {
        "generated_at": _now_iso(),
        "output_dir": str(out_dir),
        "health": health,
        "inventory": inventory,
        "risks": risks,
        "summary": summary,
        "safety": dict(_SAFETY_BLOCK),
    }
