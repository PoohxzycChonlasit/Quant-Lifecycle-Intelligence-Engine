"""Tests for Phase 60D bridge pipeline gate integration."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from bridge_pipeline_gate import (
    BRIDGE_GATE_DECISIONS_FILE,
    bridge_gate_status,
    check_bridge_gate,
    record_bridge_gate_decision,
)
from hermes_discovery_bridge import build_discovery_bridge
from hermes_external_discovery import (
    DiscoveryCandidate,
    MockDiscoveryProvider,
    ProviderResult,
    _run_provider_results,
)


def _write(path: Path, content: str = "# note") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class TestBridgeGateDecision(unittest.TestCase):
    def test_blocks_when_dedup_gate_blocks_cluster(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / "vault"
            gate_dir = root / "gate"
            registry_dir = root / "cooldown"
            decisions_dir = root / "decisions"
            _write(vault / "INGESTION_QUEUE" / "bridge_syntheses" / "QUEUE-PRIORITY.md")
            _write(vault / "INGESTION_QUEUE" / "discovery_candidates" / "QUEUE-PRIORITY.md")

            result = check_bridge_gate(
                item_type="bridge_synthesis",
                cluster_key="QUEUE-PRIORITY",
                source_type="bridge",
                title="Queue Priority",
                query="queue priority",
                vault_dir=vault,
                gate_state_dir=gate_dir,
                cooldown_registry_dir=registry_dir,
            )
            record_bridge_gate_decision(result, decisions_dir=decisions_dir)

            self.assertEqual(result["decision"], "BLOCK")
            self.assertEqual(result["action"], "SKIP")
            self.assertEqual(result["blocked_by"], "ingestion_dedup_gate")
            payload = _read_json(decisions_dir / BRIDGE_GATE_DECISIONS_FILE.name)
            self.assertEqual(payload["blocked_skipped_count"], 1)
            self.assertEqual(payload["decisions"][0]["item_type"], "bridge_synthesis")

    def test_blocks_when_query_cooldown_blocks_frontier(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / "vault"
            gate_dir = root / "gate"
            registry_dir = root / "cooldown"
            registry_dir.mkdir(parents=True)
            (registry_dir / "query_cooldown_registry.json").write_text(
                json.dumps(
                    {
                        "frontiers": {
                            "SATURATED-FRONTIER": {
                                "key": "SATURATED-FRONTIER",
                                "state": "BLOCKED",
                                "total_submissions": 3,
                            }
                        },
                        "queries": {},
                        "sources": {},
                        "batches": {},
                        "representatives": {},
                    }
                ),
                encoding="utf-8",
            )

            result = check_bridge_gate(
                item_type="discovery_candidate",
                cluster_key="SATURATED-FRONTIER",
                source_type="GITHUB",
                title="Saturated Frontier",
                query="saturated frontier",
                vault_dir=vault,
                gate_state_dir=gate_dir,
                cooldown_registry_dir=registry_dir,
            )

            self.assertEqual(result["decision"], "COOLDOWN_BLOCK")
            self.assertEqual(result["action"], "SKIP")
            self.assertEqual(result["blocked_by"], "discovery_query_cooldown")


class TestBridgePipelineWrites(unittest.TestCase):
    def test_discovery_bridge_skips_blocked_synthesis_without_writing_note(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / "vault"
            output_dir = root / "outputs"
            index_dir = root / "index"
            gate_dir = root / "gate"
            registry_dir = root / "cooldown"
            decisions_dir = root / "decisions"
            candidate_dir = vault / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates"
            bridge_dir = vault / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "bridge_syntheses"

            _write(
                candidate_dir / "DISCOVERY-MOCK-P1-QUEUE-PRIORITY-a.md",
                "\n".join(
                    [
                        "# Queue priority candidate",
                        "query: queue priority",
                        "provider_url: mock://queue-priority",
                        "source_type: GITHUB",
                        "priority: P1",
                        "category: workflow",
                    ]
                ),
            )
            _write(vault / "INGESTION_QUEUE" / "bridge_syntheses" / "FRONTIER_OBSERVABILITY.md")
            _write(vault / "INGESTION_QUEUE" / "discovery_candidates" / "FRONTIER_OBSERVABILITY.md")
            _write(
                index_dir / "frontier_candidate_index.json",
                json.dumps(
                    {
                        "frontiers": [
                            {
                                "title": "Observability frontier",
                                "relative_path": "FRONTIER_OBSERVABILITY.md",
                                "short_summary": "queue priority fill observability",
                                "wiki_links": ["FRONTIER_OBSERVABILITY"],
                            }
                        ]
                    }
                ),
            )
            _write(index_dir / "proposal_candidate_index.json", json.dumps({"proposals": []}))

            result = build_discovery_bridge(
                vault_root=vault,
                index_dir=index_dir,
                output_dir=output_dir,
                bridge_dir=bridge_dir,
                gate_state_dir=gate_dir,
                cooldown_registry_dir=registry_dir,
                decisions_dir=decisions_dir,
            )

            self.assertEqual(result["candidates_loaded"], 1)
            self.assertEqual(result["candidates_bridged"], 0)
            self.assertEqual(result["bridge_gate_blocked_count"], 1)
            self.assertFalse(list(bridge_dir.glob("BRIDGE-DISCOVERY-*.md")))
            payload = _read_json(decisions_dir / BRIDGE_GATE_DECISIONS_FILE.name)
            self.assertEqual(payload["blocked_skipped_count"], 1)

    def test_discovery_candidate_write_skips_blocked_frontier(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / "vault"
            output_dir = root / "outputs"
            gate_dir = root / "gate"
            registry_dir = root / "cooldown"
            decisions_dir = root / "decisions"
            _write(vault / "INGESTION_QUEUE" / "discovery_candidates" / "MOCK-GITHUB-DISCOVERY-QUEUE-PRIORITY.md")
            _write(vault / "INGESTION_QUEUE" / "bridge_syntheses" / "MOCK-GITHUB-DISCOVERY-QUEUE-PRIORITY.md")

            candidate = DiscoveryCandidate(
                title="Mock Github Discovery: Queue Priority",
                source_type="GITHUB",
                priority="P1",
                category="workflow",
                query="queue priority",
                provider_url="mock://queue-priority",
            )
            result = _run_provider_results(
                provider=MockDiscoveryProvider(),
                results=[
                    ProviderResult(
                        provider="MOCK",
                        query="queue priority",
                        priority="P1",
                        category="workflow",
                        candidates=[candidate],
                    )
                ],
                vault_root=vault,
                output_dir=output_dir,
                priority=None,
                output_filename="latest_discovery_candidates.json",
                gate_state_dir=gate_dir,
                cooldown_registry_dir=registry_dir,
                decisions_dir=decisions_dir,
            )

            self.assertEqual(result["candidate_count"], 0)
            self.assertEqual(result["bridge_gate_blocked_count"], 1)
            candidate_dir = vault / "50_EXTERNAL_RESEARCH" / "INGESTION_QUEUE" / "discovery_candidates"
            self.assertFalse(list(candidate_dir.glob("DISCOVERY-*.md")))

    def test_bridge_gate_status_reads_decision_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            decisions_dir = Path(tmp)
            record_bridge_gate_decision(
                {
                    "decision": "BLOCK",
                    "action": "SKIP",
                    "item_type": "bridge_synthesis",
                    "cluster_key": "X",
                    "source_type": "bridge",
                    "reason": "blocked",
                    "ingestion_gate": {"decision": "BLOCK"},
                    "discovery_cooldown": {"decision": "OPEN"},
                    "safety": {"vault_mutated": False},
                },
                decisions_dir=decisions_dir,
                dry_run=True,
            )

            status = bridge_gate_status(decisions_dir=decisions_dir)
            self.assertEqual(status["status"], "READY")
            self.assertEqual(status["blocked_skipped_count"], 1)
            self.assertEqual(status["dry_run_count"], 1)


if __name__ == "__main__":
    unittest.main()
