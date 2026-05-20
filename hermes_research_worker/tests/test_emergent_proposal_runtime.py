import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


MOCK_SIGNALS = {
    "canonical_entities": [
        "ENTITY_REPLAY_STARVATION",
        "ENTITY_EV_BLINDNESS",
        "ENTITY_CONTINUITY_DRIFT",
        "ENTITY_CONTRADICTION_PRESSURE",
    ],
    "frontiers": [
        "FRONTIER_EV_BLINDNESS",
        "FRONTIER_CONTINUITY_GAPS",
        "FRONTIER_CONTRADICTION_PRESSURE",
    ],
    "contradictions": ["PRESSURE_CONTRADICTION_ZONES"],
    "emergent_patterns": {
        "recurring_cognition_motifs": ["replay_starvation_visibility_gap"],
    },
    "cognition_cascades": {
        "cascade_edges": [
            {"source": "replay_starvation", "target": "contradiction_pressure"},
            {"source": "observability_gap", "target": "continuity_drift"},
        ],
    },
    "strategic_routing": {
        "high_leverage_frontiers": ["EV blindness / replay starvation intersection"],
    },
    "proposal_queue": {"proposal_count": 4},
}


class EmergentProposalRuntimeTests(unittest.TestCase):
    def test_proposal_candidates_generated_from_mocked_cognition_signals(self):
        from hermes_proposal_generation import synthesize_proposal_candidates

        proposals = synthesize_proposal_candidates(MOCK_SIGNALS, max_proposals=3)

        titles = [proposal["title"] for proposal in proposals]
        self.assertIn("Replay Continuity Stress Metric", titles)
        self.assertGreaterEqual(len(proposals), 1)

    def test_all_generated_proposals_are_draft_unverified_and_operator_reviewed(self):
        from hermes_proposal_generation import synthesize_proposal_candidates

        proposals = synthesize_proposal_candidates(MOCK_SIGNALS, max_proposals=3)

        for proposal in proposals:
            self.assertEqual(proposal["status"], "DRAFT")
            self.assertEqual(proposal["truth_status"], "unverified")
            self.assertEqual(proposal["confidence"], "weak_signal")
            self.assertEqual(proposal["operator_review"], "required")
            self.assertIn("autonomous", " ".join(proposal["prohibited_actions"]).lower())

    def test_generated_proposals_include_lineage_and_source_signals(self):
        from hermes_proposal_generation import synthesize_proposal_candidates

        proposals = synthesize_proposal_candidates(MOCK_SIGNALS, max_proposals=1)
        proposal = proposals[0]

        self.assertGreaterEqual(len(proposal["source_signals"]), 2)
        self.assertIn("synthesis_logic", proposal)
        self.assertGreaterEqual(len(proposal["linked_entities"]), 1)
        self.assertGreaterEqual(len(proposal["linked_frontiers"]), 1)
        self.assertIn("governance_safety_note", proposal)

    def test_duplicate_titles_are_skipped(self):
        from hermes_proposal_generation import synthesize_proposal_candidates

        proposals = synthesize_proposal_candidates(
            MOCK_SIGNALS,
            existing_titles={"Replay Continuity Stress Metric"},
            max_proposals=3,
        )

        self.assertNotIn("Replay Continuity Stress Metric", [proposal["title"] for proposal in proposals])

    def test_output_is_bounded_to_configurable_max_count(self):
        from hermes_proposal_generation import synthesize_proposal_candidates

        proposals = synthesize_proposal_candidates(MOCK_SIGNALS, max_proposals=1)

        self.assertEqual(len(proposals), 1)

    def test_no_proposal_if_source_signals_are_too_weak(self):
        from hermes_proposal_generation import synthesize_proposal_candidates

        proposals = synthesize_proposal_candidates({"canonical_entities": ["ENTITY_EV_BLINDNESS"]}, max_proposals=3)

        self.assertEqual(proposals, [])

    def test_write_generated_proposals_creates_notes_and_machine_output(self):
        from hermes_proposal_generation import synthesize_proposal_candidates, write_generated_proposals

        proposals = synthesize_proposal_candidates(MOCK_SIGNALS, max_proposals=2)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = write_generated_proposals(
                proposals,
                generated_dir=root / "generated",
                output_dir=root / "outputs",
            )
            output = json.loads(Path(result["json_path"]).read_text(encoding="utf-8"))
            note_text = Path(result["proposal_paths"][0]).read_text(encoding="utf-8")

        self.assertEqual(output["proposal_count"], len(proposals))
        self.assertIn("status: DRAFT", note_text)
        self.assertIn("operator_review: required", note_text)
        self.assertIn("source_signals", note_text)

    def test_protected_runtime_repo_is_not_referenced_or_scanned(self):
        import hermes_proposal_generation

        source = Path(hermes_proposal_generation.__file__).read_text(encoding="utf-8")

        self.assertNotIn("Polymarket-Adaptive-Quant-Engine-v.1", source)
        self.assertNotIn("SOURCE_PROJECT", source)
        self.assertNotIn("rglob", source)


if __name__ == "__main__":
    unittest.main()
