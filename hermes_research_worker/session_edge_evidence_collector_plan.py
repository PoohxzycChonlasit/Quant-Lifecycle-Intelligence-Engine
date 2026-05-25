"""Phase 63G: Session edge evidence collector plan.

Plan-only collector schema for SESSION_EDGE evidence. No replay execution,
runtime mutation, trading, contradiction resolution, or truth promotion.
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
from typing import Any

from hermes_paths import HERMES, OBSIDIAN_VAULT
from session_edge_review_plan import TARGET_CONTRADICTION_ID


COLLECTOR_REL = "83_SESSION_EDGE_EVIDENCE_COLLECTOR"
OUTPUT_DIR = HERMES / "outputs" / "session_edge_evidence_collector"
PLAN_FILE = "session_edge_collector_plan.json"
STATUS_FILE = "session_edge_collector_status.json"

PLAN_METRICS: dict[str, str] = {
    "09h10h_sample_count": "Count observations in the 09h10h session window.",
    "outside_session_sample_count": "Count observations outside the 09h10h session window.",
    "signal_pnl": "Paper/signal-mode PnL for the candidate edge.",
    "executable_pnl": "Executable-realistic PnL after fills, fees, slippage, and latency.",
    "dust_zone_ratio": "Ratio of observations falling into dust/noise zones.",
    "loss_cluster_count": "Count clustered losses and loss streaks by session.",
    "btc_eth_split": "Separate BTC and ETH observations and outcomes.",
    "lifecycle_phase_split": "Separate discovery, validation, degradation, and retirement phases.",
    "price_bucket_split": "Bucket results by price/volatility/liquidity region.",
    "regime_split": "Split by market regime such as trend, chop, volatility, and event conditions.",
}

COLLECTOR_DOCS: dict[str, str] = {
    "COLLECTION_PLAN.md": """# Session Edge Evidence Collection Plan

Collect only evidence required for operator review of CM-20260525-CA5703.

- Plan only.
- No replay execution.
- No runtime repository mutation.
- No trading.
- No contradiction resolution.
- No truth promotion.
""",
    "METRIC_SCHEMA.md": """# Metric Schema

Required metrics:

- 09h10h sample count
- outside-session sample count
- signal PnL
- executable PnL
- dust-zone ratio
- loss cluster count
- BTC/ETH split
- lifecycle phase split
- price bucket split
- regime split
""",
    "NO_REPLAY_EXECUTION_POLICY.md": """# No Replay Execution Policy

This collector layer defines what evidence must be gathered. It must not run replay, mutate runtime repositories, trade, resolve contradictions, or promote truth.
""",
}


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safety() -> dict[str, bool]:
    return {
        "plan_only": True,
        "replay_executed": False,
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


def ensure_collector_docs(vault_dir: Path | None = None) -> list[str]:
    root = (vault_dir or OBSIDIAN_VAULT) / COLLECTOR_REL
    root.mkdir(parents=True, exist_ok=True)
    written: list[str] = []
    for name, content in COLLECTOR_DOCS.items():
        path = root / name
        if not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(str(path))
    return written


def _metrics() -> list[dict[str, str]]:
    return [
        {
            "metric_key": key,
            "description": description,
            "collection_status": "PLANNED",
            "execution_authority": "none",
        }
        for key, description in PLAN_METRICS.items()
    ]


def build_session_edge_collector_plan(
    vault_dir: Path | None = None,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    vault = vault_dir or OBSIDIAN_VAULT
    out = output_dir or OUTPUT_DIR
    docs = ensure_collector_docs(vault)
    generated_at = _now_iso()
    metrics = _metrics()
    result = {
        "status": "READY",
        "generated_at": generated_at,
        "contradiction_id": TARGET_CONTRADICTION_ID,
        "collection_mode": "PLAN_ONLY",
        "metric_count": len(metrics),
        "metrics": metrics,
        "operator_action": "Prepare evidence collection inputs; do not run replay or resolve contradiction.",
        "policy_docs": docs,
        "outputs": {
            "session_edge_collector_plan": str(out / PLAN_FILE),
            "session_edge_collector_status": str(out / STATUS_FILE),
        },
        "safety": _safety(),
    }
    status = {
        "status": "READY",
        "generated_at": generated_at,
        "contradiction_id": TARGET_CONTRADICTION_ID,
        "collection_mode": "PLAN_ONLY",
        "metric_count": len(metrics),
        "operator_action": result["operator_action"],
        "safety": _safety(),
    }
    _write_json(out / PLAN_FILE, result)
    _write_json(out / STATUS_FILE, status)
    return result


def session_edge_collector_status_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / STATUS_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    data["vault_mutated"] = False
    return data


def session_edge_collector_plan_check(output_dir: Path | None = None) -> dict[str, Any]:
    out = output_dir or OUTPUT_DIR
    path = out / PLAN_FILE
    if not path.exists():
        return {"status": "NOT_RUN", "vault_mutated": False}
    data = _load_json(path)
    data["vault_mutated"] = False
    return data


if __name__ == "__main__":
    print(json.dumps(build_session_edge_collector_plan(), indent=2))
