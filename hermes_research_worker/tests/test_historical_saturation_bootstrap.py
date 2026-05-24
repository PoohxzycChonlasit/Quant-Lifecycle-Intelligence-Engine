"""Tests for Phase 60E historical saturation bootstrap."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from bridge_pipeline_gate import check_bridge_gate
from historical_saturation_bootstrap import (
    HISTORICAL_BLOCKLIST_FILE,
    HISTORICAL_REGISTRY_FILE,
    SATURATION_BOOTSTRAP_REPORT_FILE,
    build_historical_saturation_registry,
    check_historical_saturation,
    historical_saturation_status,
)


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


class TestHistoricalSaturationBootstrap(unittest.TestCase):
    def test_bootstrap_writes_registry_and_blocklist_from_historical_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            input_dir = root / "external_compression"
            governance_dir = root / "ingestion_governance"
            _write_json(
                input_dir / "external_duplicate_clusters.json",
                {
                    "cluster_count": 2,
                    "clusters": [
                        {
                            "cluster_key": "BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS",
                            "size": 68,
                            "notes": ["REP-1", "DUP-2"],
                            "source_type": "bridge",
                            "folder": "bridge_syntheses",
                        },
                        {
                            "cluster_key": "DISCOVERY-MOCK-P0-QUEUE_PRIORITY",
                            "size": 2,
                            "notes": ["QUEUE-1", "QUEUE-2"],
                            "source_type": "discovery",
                            "folder": "discovery_candidates",
                        },
                    ],
                },
            )
            _write_json(
                input_dir / "external_repeated_ingestion_report.json",
                {
                    "repeated_batch_count": 1,
                    "batches": [
                        {
                            "cluster_key": "BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS",
                            "size": 68,
                            "ingestion_repeat_signal": "HIGH",
                        }
                    ],
                },
            )

            result = build_historical_saturation_registry(
                duplicate_clusters_path=input_dir / "external_duplicate_clusters.json",
                repeated_ingestion_path=input_dir / "external_repeated_ingestion_report.json",
                compression_plan_path=root / "compression_plan.json",
                bridge_decisions_path=governance_dir / "bridge_gate_decisions.json",
                output_dir=governance_dir,
                saturation_threshold=3,
                largest_cluster_block_count=1,
            )

            self.assertEqual(result["historical_clusters_loaded"], 2)
            self.assertEqual(result["blocklist_count"], 1)
            self.assertTrue((governance_dir / HISTORICAL_REGISTRY_FILE.name).exists())
            self.assertTrue((governance_dir / HISTORICAL_BLOCKLIST_FILE.name).exists())
            self.assertTrue((governance_dir / SATURATION_BOOTSTRAP_REPORT_FILE.name).exists())

            registry = json.loads(
                (governance_dir / HISTORICAL_REGISTRY_FILE.name).read_text(encoding="utf-8")
            )
            entry = registry["entries"][0]
            self.assertEqual(entry["state"], "BLOCK")
            self.assertEqual(entry["representative"], "REP-1")
            self.assertEqual(entry["duplicate_count"], 67)
            self.assertEqual(entry["note_count"], 68)
            self.assertEqual(entry["repeat_batches"], 1)
            self.assertEqual(entry["frontier"], "FRONTIER-CONTINUITY-GAPS")
            self.assertIn("reason", entry)

    def test_check_historical_saturation_blocks_exact_and_frontier_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_json(
                root / HISTORICAL_REGISTRY_FILE.name,
                {
                    "entries": [
                        {
                            "cluster_key": "BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS",
                            "frontier": "FRONTIER-CONTINUITY-GAPS",
                            "representative": "REP-1",
                            "duplicate_count": 67,
                            "note_count": 68,
                            "repeat_batches": 1,
                            "state": "BLOCK",
                            "reason": "historical repeated batch HIGH",
                        }
                    ],
                    "blocked_cluster_keys": [
                        "BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS"
                    ],
                    "blocked_frontiers": ["FRONTIER-CONTINUITY-GAPS"],
                },
            )

            exact = check_historical_saturation(
                "BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS",
                registry_dir=root,
            )
            frontier = check_historical_saturation("FRONTIER-CONTINUITY-GAPS", registry_dir=root)

            self.assertEqual(exact["decision"], "BLOCK")
            self.assertEqual(frontier["decision"], "BLOCK")
            self.assertEqual(frontier["matched_by"], "frontier")

    def test_bridge_gate_consults_historical_saturation_before_allowing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry_dir = root / "governance"
            _write_json(
                registry_dir / HISTORICAL_REGISTRY_FILE.name,
                {
                    "entries": [
                        {
                            "cluster_key": "BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS",
                            "frontier": "FRONTIER-CONTINUITY-GAPS",
                            "representative": "REP-1",
                            "duplicate_count": 67,
                            "note_count": 68,
                            "repeat_batches": 1,
                            "state": "BLOCK",
                            "reason": "historical repeated batch HIGH",
                        }
                    ],
                    "blocked_cluster_keys": [
                        "BRIDGE-DISCOVERY-DISCOVERY_BRIDGE_FRONTIER_CONTINUITY_GAPS"
                    ],
                    "blocked_frontiers": ["FRONTIER-CONTINUITY-GAPS"],
                },
            )

            result = check_bridge_gate(
                item_type="bridge_synthesis",
                cluster_key="FRONTIER-CONTINUITY-GAPS",
                source_type="bridge",
                title="Discovery Bridge - FRONTIER_CONTINUITY_GAPS",
                query="continuity gaps",
                vault_dir=root / "vault",
                gate_state_dir=root / "gate",
                cooldown_registry_dir=root / "cooldown",
                historical_registry_dir=registry_dir,
            )

            self.assertEqual(result["decision"], "HISTORICAL_BLOCK")
            self.assertEqual(result["action"], "SKIP")
            self.assertEqual(result["blocked_by"], "historical_saturation_registry")
            self.assertEqual(result["historical_saturation"]["decision"], "BLOCK")

    def test_status_reports_not_run_without_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = historical_saturation_status(output_dir=Path(tmp))
            self.assertEqual(result["status"], "NOT_RUN")
            self.assertEqual(result["historical_clusters_loaded"], 0)


if __name__ == "__main__":
    unittest.main()
