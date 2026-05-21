import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def write_candidate(root: Path, title: str, query: str, provider: str = "MOCK", priority: str = "P0") -> Path:
    path = (
        root
        / "50_EXTERNAL_RESEARCH"
        / "INGESTION_QUEUE"
        / "discovery_candidates"
        / f"DISCOVERY-{provider}-{priority}-{title.replace(' ', '_').upper()}.md"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join([
            f"# {title}",
            "",
            "status: DRAFT",
            "trust_status: CANDIDATE_SOURCE",
            "truth_status: unverified",
            "confidence: weak_signal",
            "operator_review: required",
            f"discovery_provider: {provider}",
            "no_autonomous_browsing: true",
            "no_autonomous_truth_promotion: true",
            "source_type: GITHUB",
            f"priority: {priority}",
            "category: microstructure",
            f"query: {query}",
            f"provider_url: mock://{query.replace(' ', '-')}",
            "",
            "## Discovery Candidate",
            "",
            f"{title} may connect to queue priority, replay continuity, and fill quality.",
            "",
        ]),
        encoding="utf-8",
    )
    return path


def write_index(index_dir: Path) -> None:
    index_dir.mkdir(parents=True, exist_ok=True)
    (index_dir / "frontier_candidate_index.json").write_text(
        json.dumps(
            {
                "frontiers": [
                    {
                        "title": "Frontier Observability",
                        "relative_path": "05_ACTIVE_FRONTIERS/FRONTIER_OBSERVABILITY.md",
                        "short_summary": "queue priority fill quality observability",
                        "wiki_links": ["ENTITY_OBSERVABILITY_GAP"],
                    }
                ],
                "contradictions": [
                    {
                        "title": "Pressure Contradiction Zones",
                        "relative_path": "19_FRONTIER_PRESSURE/PRESSURE_CONTRADICTION_ZONES.md",
                        "short_summary": "contradiction pressure around replay continuity",
                        "wiki_links": ["FRONTIER_OBSERVABILITY"],
                    }
                ],
                "canonical_entities": [
                    {
                        "title": "Entity Observability Gap",
                        "relative_path": "17_CANONICAL_ENTITIES/ENTITY_OBSERVABILITY_GAP.md",
                        "short_summary": "fill quality and queue priority visibility",
                        "wiki_links": ["FRONTIER_OBSERVABILITY"],
                    }
                ],
                "pressure_notes": [],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (index_dir / "proposal_candidate_index.json").write_text(
        json.dumps(
            {
                "generated_proposals": [
                    {
                        "title": "Replay Continuity Stress Metric",
                        "relative_path": "18_COGNITION_PROPOSALS/generated/GEN-REPLAY.md",
                        "short_summary": "proposal gap for replay continuity and observability",
                        "wiki_links": ["ENTITY_REPLAY_STARVATION"],
                    }
                ],
                "proposals": [],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (index_dir / "scan_summary.json").write_text(json.dumps({"total_files_indexed": 4}), encoding="utf-8")


class DiscoveryBridgePipelineTests(unittest.TestCase):
    def test_discovery_candidates_create_bridge_notes(self):
        from hermes_discovery_bridge import build_discovery_bridge

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            candidate = write_candidate(root / "vault", "Queue Priority Candidate", "queue priority")
            write_index(root / "index")

            result = build_discovery_bridge(
                vault_root=root / "vault",
                index_dir=root / "index",
                output_dir=root / "outputs",
            )

            self.assertEqual(result["candidates_loaded"], 1)
            self.assertEqual(result["candidates_bridged"], 1)
            bridge = result["bridge_syntheses"][0]
            self.assertEqual(bridge["source_discovery_candidate"], str(candidate))
            self.assertEqual(bridge["external_truth_status"], "unverified")
            self.assertEqual(bridge["trust_status"], "CANDIDATE_SOURCE")
            self.assertIn("ENTITY_OBSERVABILITY_GAP", bridge["matched_entities"])
            self.assertIn("FRONTIER_OBSERVABILITY", bridge["matched_frontiers"])
            note_text = Path(bridge["note_path"]).read_text(encoding="utf-8")
            self.assertIn("source_discovery_candidate:", note_text)
            self.assertIn("discovery_provider: MOCK", note_text)
            self.assertIn("no_truth_promotion_note", note_text)

    def test_optional_proposal_creation_is_draft_unverified_and_duplicate_safe(self):
        from hermes_discovery_bridge import build_discovery_bridge

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_candidate(root / "vault", "Queue Priority Candidate", "queue priority")
            write_index(root / "index")
            first = build_discovery_bridge(
                vault_root=root / "vault",
                index_dir=root / "index",
                output_dir=root / "outputs",
                generated_proposal_dir=root / "generated",
                create_proposals=True,
            )
            second = build_discovery_bridge(
                vault_root=root / "vault",
                index_dir=root / "index",
                output_dir=root / "outputs",
                generated_proposal_dir=root / "generated",
                create_proposals=True,
            )

            self.assertEqual(first["proposals_created_count"], 1)
            proposal_text = Path(first["proposals_created"][0]["path"]).read_text(encoding="utf-8")
            self.assertIn("status: DRAFT", proposal_text)
            self.assertIn("truth_status: unverified", proposal_text)
            self.assertIn("confidence: weak_signal", proposal_text)
            self.assertIn("operator_review: required", proposal_text)
            self.assertEqual(second["proposals_created_count"], 0)
            self.assertEqual(second["duplicates_skipped"], 1)

    def test_noise_candidates_are_bridged_but_blocked_from_proposal_creation(self):
        from hermes_discovery_bridge import build_discovery_bridge

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_candidate(root / "vault", "Guaranteed Profit Candidate", "guaranteed profit queue priority")
            write_index(root / "index")

            result = build_discovery_bridge(
                vault_root=root / "vault",
                index_dir=root / "index",
                output_dir=root / "outputs",
                generated_proposal_dir=root / "generated",
                create_proposals=True,
            )

            self.assertEqual(result["candidates_bridged"], 1)
            self.assertEqual(result["proposals_created_count"], 0)
            self.assertEqual(result["noise_blocked_from_proposals"], 1)

    def test_max_proposals_per_run_is_bounded(self):
        from hermes_discovery_bridge import build_discovery_bridge

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_candidate(root / "vault", "Queue Priority One", "queue priority one")
            write_candidate(root / "vault", "Queue Priority Two", "queue priority two")
            write_index(root / "index")

            result = build_discovery_bridge(
                vault_root=root / "vault",
                index_dir=root / "index",
                output_dir=root / "outputs",
                generated_proposal_dir=root / "generated",
                create_proposals=True,
                max_proposals=1,
            )

            self.assertEqual(result["proposals_created_count"], 1)

    def test_status_digest_and_safety_are_clean(self):
        import hermes_discovery_bridge
        from hermes_discovery_bridge import discovery_bridge_status, format_discovery_bridge_digest

        source = Path(hermes_discovery_bridge.__file__).read_text(encoding="utf-8")
        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            status = discovery_bridge_status(vault_root=root / "vault", output_dir=root / "outputs")
            self.assertFalse(status["safety"]["protected_runtime_repo_scanned"])
            self.assertFalse(status["safety"]["autonomous_browsing_enabled"])
            message = format_discovery_bridge_digest(
                {
                    "candidates_bridged": 1,
                    "proposals_created_count": 0,
                    "bridge_syntheses": [{"title": "Queue Priority Observability Frontier", "discovery_provider": "MOCK", "priority": "P0"}],
                }
            )
            self.assertIn("Discovery Bridge", message)
            self.assertIn("Operator review required", message)
            self.assertNotIn("{", message)


if __name__ == "__main__":
    unittest.main()
