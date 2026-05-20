import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class CognitionCoordinationRuntimeTests(unittest.TestCase):
    def test_agent_coordination_summary_is_bounded_and_advisory(self):
        from hermes_cognition_runtime import build_agent_coordination_summary

        summary = build_agent_coordination_summary(write_outputs=False)

        self.assertEqual(summary["authority"], "advisory_only")
        self.assertGreaterEqual(summary["agent_role_count"], 5)
        self.assertGreaterEqual(summary["frontier_ownership_count"], 5)
        self.assertIn("Contradiction Agent", summary["coordination_graph"])
        self.assertFalse(summary["safety"]["autonomous_execution_enabled"])
        self.assertFalse(summary["safety"]["autonomous_governance_mutation_enabled"])

    def test_cognition_arbitration_preserves_operator_review(self):
        from hermes_cognition_runtime import build_cognition_arbitration_summary

        summary = build_cognition_arbitration_summary(write_outputs=False)

        self.assertEqual(summary["arbitration_authority"], "operator_review_required")
        self.assertGreaterEqual(summary["conflict_score"], 1)
        self.assertGreaterEqual(summary["proposal_overlap_count"], 1)
        self.assertIn("contradiction", summary["arbitration_guidance"].lower())
        self.assertFalse(summary["safety"]["autonomous_truth_mutation_enabled"])

    def test_cross_frontier_summary_tracks_pressure_propagation(self):
        from hermes_cognition_runtime import build_cross_frontier_intelligence_summary

        summary = build_cross_frontier_intelligence_summary(write_outputs=False)

        self.assertGreaterEqual(summary["cross_frontier_note_count"], 3)
        self.assertGreaterEqual(summary["dependency_edge_count"], 3)
        self.assertIn("pressure_propagation", summary)
        self.assertEqual(summary["causal_claim_authority"], "none")
        self.assertFalse(summary["safety"]["autonomous_replay_execution_enabled"])

    def test_entity_relationship_summary_is_linkage_only(self):
        from hermes_cognition_runtime import build_entity_relationship_summary

        summary = build_entity_relationship_summary(write_outputs=False)

        self.assertGreaterEqual(summary["entity_count"], 6)
        self.assertGreaterEqual(summary["relationship_edge_count"], 6)
        self.assertIn("canonical_entity_clusters", summary)
        self.assertEqual(summary["truth_promotion_authority"], "none")

    def test_workload_and_quality_summaries_route_operator_attention(self):
        from hermes_cognition_runtime import build_cognition_quality_summary, build_workload_balancing_summary

        workload = build_workload_balancing_summary(write_outputs=False)
        quality = build_cognition_quality_summary(write_outputs=False)

        self.assertGreaterEqual(len(workload["workload_hotspots"]), 1)
        self.assertIn("proposal_backlog_count", workload)
        self.assertEqual(workload["reprioritization_authority"], "none")
        self.assertIn("frontier_clarity_score", quality)
        self.assertIn("continuity_integrity_score", quality)
        self.assertEqual(quality["quality_authority"], "weak_signal_only")

    def test_coordination_dashboard_export_contains_read_only_panels(self):
        from hermes_cognition_runtime import build_cognition_status, write_cognition_dashboard

        with tempfile.TemporaryDirectory() as tmp:
            status = build_cognition_status(write_outputs=False)
            dashboard = write_cognition_dashboard(status=status, output_dir=Path(tmp))
            html = Path(dashboard["html_path"]).read_text(encoding="utf-8")
            data = Path(dashboard["json_path"]).read_text(encoding="utf-8")

        self.assertIn("Agent Coordination", html)
        self.assertIn("Cognition Quality", html)
        self.assertIn("agent_coordination", data)
        self.assertIn("cross_frontier_intelligence", data)
        self.assertFalse(status["safety"]["recursive_self_improvement_enabled"])


if __name__ == "__main__":
    unittest.main()
