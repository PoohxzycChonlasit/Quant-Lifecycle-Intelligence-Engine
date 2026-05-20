import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class CognitionMemoryRuntimeTests(unittest.TestCase):
    def test_cognition_memory_summary_is_bounded_and_governed(self):
        from hermes_cognition_runtime import build_cognition_memory_summary

        summary = build_cognition_memory_summary(write_outputs=False, append_snapshot=False)

        self.assertEqual(summary["authority"], "advisory_only")
        self.assertEqual(summary["memory_scope"], "bounded_cognition_history")
        self.assertGreaterEqual(summary["frontier_memory_count"], 5)
        self.assertGreaterEqual(summary["proposal_memory_count"], 4)
        self.assertGreaterEqual(summary["contradiction_memory_count"], 1)
        self.assertGreaterEqual(summary["operator_review_memory_count"], 1)
        self.assertFalse(summary["safety"]["autonomous_truth_mutation_enabled"])
        self.assertFalse(summary["safety"]["autonomous_governance_mutation_enabled"])

    def test_pressure_history_tracks_current_escalation_without_execution(self):
        from hermes_cognition_runtime import build_pressure_history_summary

        summary = build_pressure_history_summary(write_outputs=False)

        self.assertGreaterEqual(summary["pressure_history_count"], 3)
        self.assertEqual(summary["highest_current_pressure"]["urgency"], "P0_BLOCKING")
        self.assertIsInstance(summary["escalation_detected"], bool)
        self.assertIn("review_frequency", summary)
        self.assertFalse(summary["safety"]["autonomous_replay_execution_enabled"])

    def test_proposal_history_exposes_required_lifecycle_states(self):
        from hermes_cognition_runtime import build_proposal_history_summary

        summary = build_proposal_history_summary(write_outputs=False)

        for state in ["DRAFT", "REVIEWED", "STALE", "ESCALATED", "REJECTED", "ARCHIVED"]:
            self.assertIn(state, summary["allowed_states"])
        self.assertGreaterEqual(summary["proposal_count"], 4)
        self.assertEqual(summary["activation_authority"], "none")
        self.assertFalse(summary["safety"]["autonomous_execution_enabled"])

    def test_cognition_timeline_summarizes_longitudinal_evolution(self):
        from hermes_cognition_runtime import build_cognition_timeline_summary

        summary = build_cognition_timeline_summary(write_outputs=False)

        self.assertEqual(summary["authority"], "advisory_only")
        self.assertGreaterEqual(summary["timeline_count"], 3)
        self.assertIn("frontier_evolution", summary)
        self.assertIn("contradiction_evolution", summary)
        self.assertIn("proposal_evolution", summary)
        self.assertIn("drift_progression", summary)

    def test_research_heatmap_routes_operator_attention(self):
        from hermes_cognition_runtime import build_research_heatmap_summary

        summary = build_research_heatmap_summary(write_outputs=False)

        self.assertIn("hottest_frontier", summary)
        self.assertIn("most_stale_frontier", summary)
        self.assertIn("highest_contradiction_pressure", summary)
        self.assertIn("oldest_unresolved_proposal", summary)
        self.assertIn("most_linked_canonical_entity", summary)
        self.assertGreaterEqual(len(summary["operator_attention_hotspots"]), 1)
        self.assertFalse(summary["safety"]["recursive_self_improvement_enabled"])

    def test_cognition_memory_snapshot_appends_jsonl_and_latest_summary(self):
        from hermes_cognition_runtime import append_cognition_memory_snapshot, build_cognition_memory_summary

        summary = build_cognition_memory_summary(write_outputs=False, append_snapshot=False)
        with tempfile.TemporaryDirectory() as tmp:
            first = append_cognition_memory_snapshot(summary, output_dir=Path(tmp))
            second = append_cognition_memory_snapshot(summary, output_dir=Path(tmp))
            ledger = Path(second["jsonl_path"]).read_text(encoding="utf-8").splitlines()
            latest = Path(first["latest_json_path"]).read_text(encoding="utf-8")

        self.assertEqual(len(ledger), 2)
        self.assertIn("bounded_cognition_history", latest)


if __name__ == "__main__":
    unittest.main()
