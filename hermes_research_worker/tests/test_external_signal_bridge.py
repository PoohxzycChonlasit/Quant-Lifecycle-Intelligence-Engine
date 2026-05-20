import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_external_note(root: Path, title: str, body: str, hype: str = "LOW") -> Path:
    path = root / "50_EXTERNAL_RESEARCH" / "BLOGS" / "EXT-QUEUE-SIGNAL.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join([
            f"# {title}",
            "",
            f"title: {title}",
            "status: DRAFT",
            "truth_status: unverified",
            "source_scope: external",
            "source_type: BLOGS",
            "operator_review: required",
            "",
            "## Extracted Research Signal",
            body,
            "",
            "## Hype Filter Flags",
            f"- risk: {hype}",
            "",
        ]),
        encoding="utf-8",
    )
    return path


def write_index(index_dir: Path) -> None:
    frontier = {
        "title": "Frontier Observability",
        "relative_path": "05_ACTIVE_FRONTIERS/FRONTIER_OBSERVABILITY.md",
        "cognition_category": "active_frontier",
        "short_summary": "dashboard and queue fill observability quality",
        "wiki_links": ["ENTITY_OBSERVABILITY_GAP"],
    }
    entity = {
        "title": "Entity Observability Gap",
        "relative_path": "17_CANONICAL_ENTITIES/ENTITY_OBSERVABILITY_GAP.md",
        "cognition_category": "canonical_entity",
        "short_summary": "queue fill and lifecycle visibility gap",
        "wiki_links": ["ENTITY_LIFECYCLE_FRACTURE"],
    }
    contradiction = {
        "title": "Pressure Contradiction Zones",
        "relative_path": "19_FRONTIER_PRESSURE/PRESSURE_CONTRADICTION_ZONES.md",
        "cognition_category": "pressure",
        "short_summary": "contradiction pressure in observability and lifecycle review",
        "wiki_links": ["FRONTIER_OBSERVABILITY"],
    }
    proposal = {
        "title": "Proposal Backlog Frontier Stall Review",
        "relative_path": "18_COGNITION_PROPOSALS/generated/GEN-PROPOSAL.md",
        "cognition_category": "generated_proposal",
        "short_summary": "proposal backlog and frontier stall",
        "wiki_links": ["FRONTIER_OBSERVABILITY"],
    }
    write_json(index_dir / "frontier_candidate_index.json", {
        "frontiers": [frontier],
        "contradictions": [contradiction],
        "canonical_entities": [entity],
        "pressure_notes": [contradiction],
    })
    write_json(index_dir / "proposal_candidate_index.json", {
        "generated_proposals": [proposal],
        "proposals": [proposal],
    })
    write_json(index_dir / "entity_link_index.json", {
        "wiki_link_index": {"ENTITY_OBSERVABILITY_GAP": [frontier["relative_path"]]},
    })
    write_json(index_dir / "scan_summary.json", {"total_files_indexed": 4})


class ExternalSignalBridgeTests(unittest.TestCase):
    def test_external_note_matches_internal_entity_and_frontier(self):
        from hermes_external_signal_bridge import build_external_signal_bridge

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_external_note(root / "vault", "Queue Signal", "Queue priority may affect prediction market fill quality.")
            write_index(root / "index")

            result = build_external_signal_bridge(
                vault_root=root / "vault",
                index_dir=root / "index",
                output_dir=root / "outputs",
            )

            self.assertEqual(result["bridge_count"], 1)
            bridge = result["bridge_syntheses"][0]
            self.assertIn("ENTITY_OBSERVABILITY_GAP", bridge["matched_internal_entities"])
            self.assertIn("FRONTIER_OBSERVABILITY", bridge["matched_frontiers"])

    def test_bridge_synthesis_note_created_as_weak_signal_unverified_operator_reviewed(self):
        from hermes_external_signal_bridge import build_external_signal_bridge

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_external_note(root / "vault", "Queue Signal", "Queue priority may affect prediction market fill quality.")
            write_index(root / "index")
            result = build_external_signal_bridge(vault_root=root / "vault", index_dir=root / "index", output_dir=root / "outputs")
            note_text = Path(result["bridge_syntheses"][0]["note_path"]).read_text(encoding="utf-8")

            self.assertIn("external_truth_status: unverified", note_text)
            self.assertIn("confidence: weak_signal", note_text)
            self.assertIn("operator_review: required", note_text)
            self.assertIn("No autonomous trading", note_text)
            self.assertIn("no_truth_promotion_note", note_text)

    def test_optional_proposal_creation_remains_draft_unverified(self):
        from hermes_external_signal_bridge import build_external_signal_bridge

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_external_note(root / "vault", "Queue Signal", "Queue priority may affect prediction market fill quality.")
            write_index(root / "index")
            result = build_external_signal_bridge(
                vault_root=root / "vault",
                index_dir=root / "index",
                output_dir=root / "outputs",
                generated_proposal_dir=root / "generated",
                create_proposals=True,
            )
            proposal_text = Path(result["proposals_created"][0]["path"]).read_text(encoding="utf-8")

            self.assertIn("status: DRAFT", proposal_text)
            self.assertIn("truth_status: unverified", proposal_text)
            self.assertIn("confidence: weak_signal", proposal_text)
            self.assertIn("operator_review: required", proposal_text)

    def test_hype_risk_external_notes_do_not_create_proposals_without_explicit_allow(self):
        from hermes_external_signal_bridge import build_external_signal_bridge

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_external_note(root / "vault", "Hype Signal", "Guaranteed 100x risk-free queue alpha.", hype="HIGH")
            write_index(root / "index")
            result = build_external_signal_bridge(
                vault_root=root / "vault",
                index_dir=root / "index",
                output_dir=root / "outputs",
                generated_proposal_dir=root / "generated",
                create_proposals=True,
            )

            self.assertEqual(result["proposals_created"], [])
            self.assertEqual(result["hype_filtered_count"], 1)

    def test_no_autonomous_browsing_no_runtime_scan_no_secrets(self):
        import hermes_external_signal_bridge
        from hermes_external_signal_bridge import external_bridge_status

        source = Path(hermes_external_signal_bridge.__file__).read_text(encoding="utf-8")
        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)

        with tempfile.TemporaryDirectory() as tmp:
            status = external_bridge_status(vault_root=Path(tmp) / "vault", output_dir=Path(tmp) / "outputs")

            self.assertFalse(status["safety"]["autonomous_browsing_enabled"])
            self.assertFalse(status["safety"]["protected_runtime_repo_scanned"])
            self.assertFalse(status["safety"]["secrets_exposed"])


if __name__ == "__main__":
    unittest.main()
