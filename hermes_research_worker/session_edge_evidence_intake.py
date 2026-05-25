"""Phase 63H: Session edge evidence intake schema.

Defines future intake fields for SESSION_EDGE evidence ingestion. Schema only:
no replay execution, runtime reads, contradiction resolution, truth promotion,
or runtime repository mutation.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from session_edge_review_plan import TARGET_CONTRADICTION_ID


INTAKE_REL = "84_SESSION_EDGE_INTAKE"
OUTPUT_DIR = HERMES / "outputs" / "session_edge_intake"
SCHEMA_FILE = "session_edge_intake_schema.json"
STATUS_FILE = "session_edge_intake_status.json"

INTAKE_SCHEMA_FIELDS: dict[str, str] = {
    "session_window": "Session label or time window, e.g. 09h10h or outside-session.",
    "asset": "Instrument or asset symbol such as BTC or ETH.",
    "lifecycle_phase": "Lifecycle phase for the evidence sample.",
    "signal_pnl": "Signal/paper PnL associated with the sample.",
    "executable_pnl": "Executable-realistic PnL after execution assumptions.",
    "dust_ratio": "Dust/noise-zone ratio for the sample.",
    "loss_cluster": "Loss cluster or loss-streak indicator/count.",
    "regime": "Market regime classification.",
    "price_bucket": "Price, volatility, liquidity, or level bucket.",
    "sample_count": "Number of observations represented by the row.",
    "source_type": "Evidence source type, e.g. paper, executable-sim, audit, external.",
    "evidence_quality": "Operator-assessed quality tier for evidence acceptance.",
}

INTAKE_DOCS: dict[str, str] = {
    "INTAKE_SCHEMA.md": """# Session Edge Intake Schema

Schema-only intake definition for future SESSION_EDGE evidence ingestion.

Required fields:

- session_window
- asset
- lifecycle_phase
- signal_pnl
- executable_pnl
- dust_ratio
- loss_cluster
- regime
- price_bucket
- sample_count
- source_type
- evidence_quality
""",
    "SOURCE_MAPPING.md": """# Source Mapping

Map future evidence sources to the intake schema without reading runtime repositories or executing replay.

- paper evidence maps to signal_pnl
- executable-realistic evidence maps to executable_pnl
- audit notes map to evidence_quality and source_type
- market/session splits map to regime, price_bucket, asset, and session_window
""",
    "EVIDENCE_ACCEPTANCE_POLICY.md": """# Evidence Acceptance Policy

Evidence acceptance is operator-governed.

- Schema only.
- No replay execution.
- No runtime reads.
- No runtime repository mutation.
- No contradiction resolution.
- No truth promotion.
""",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "schema_only": True,
        "replay_executed": False,
        "runtime_read": False,
        "runtime_repo_mutated": False,
        "runtime_modified": False,
        "trading_modified": False,
        "contradiction_resolved": False,
        "truth_promoted": False,
    }


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False), encoding="utf-8")


def _load_json(path: Path) -> Any:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def ensure_intake_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / INTAKE_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in INTAKE_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _schema_fields() -> list[dict[str, str]]:
    return [
        {
            "field": field,
            "description": description,
            "required": "true",
            "authority": "operator_review_required",
        }
        for field, description in INTAKE_SCHEMA_FIELDS.items()
    ]


def build_session_edge_intake_schema(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    vault = vault_dir or OBSIDIAN_VAULT
    out = output_dir or OUTPUT_DIR
    docs = ensure_intake_docs(vault)
    generated_at = _now_iso()
    schema_fields = _schema_fields()
    result = {
        "status": "READY",
        "generated_at": generated_at,
        "contradiction_id": TARGET_CONTRADICTION_ID,
        "schema_mode": "SCHEMA_ONLY",
        "field_count": len(schema_fields),
        "schema_fields": schema_fields,
        "operator_action": "Use schema for future evidence intake only; do not run replay or resolve contradiction.",
        "policy_docs": docs,
        "outputs": {
            "session_edge_intake_schema": str(out / SCHEMA_FILE),
            "session_edge_intake_status": str(out / STATUS_FILE),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "contradiction_id": TARGET_CONTRADICTION_ID,
        "schema_mode": "SCHEMA_ONLY",
        "field_count": len(schema_fields),
        "operator_action": result["operator_action"],
        "safety": _safety(),
    }
    _write_json(out / SCHEMA_FILE, result)
    _write_json(out / STATUS_FILE, status)
    return result


def session_edge_intake_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / STATUS_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    data["vault_mutated"] = False
    return data


def session_edge_intake_schema_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / SCHEMA_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    data["vault_mutated"] = False
    return data


if __name__ == "__main__":
    print(json.dumps(build_session_edge_intake_schema(), indent=2))
