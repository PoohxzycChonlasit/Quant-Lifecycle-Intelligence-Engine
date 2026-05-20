import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class EmergentCognitionRuntimeTests(unittest.TestCase):
    def test_emergent_pattern_summary_is_weak_signal_only(self):
        from hermes_cognition_runtime import build_emergent_pattern_summary

        summary = build_emergent_pattern_summary(write_outputs=False)

        self.assertEqual(summary["authority"], "advisory_only")
        self.assertEqual(summary["pattern_authority"], "weak_signal_only")
        self.assertGreaterEqual(summary["motif_count"], 3)
        self.assertEqual(summary["causal_claim_authority"], "none")
        self.assertFalse(summary["safety"]["autonomous_truth_mutation_enabled"])

    def test_cascade_summary_tracks_propagation_without_conclusions(self):
        from hermes_cognition_runtime import build_cognition_cascade_summary

        summary = build_cognition_cascade_summary(write_outputs=False)

        self.assertGreaterEqual(summary["cascade_edge_count"], 3)
        self.assertIn("contradiction_cascade_count", summary)
        self.assertIn("continuity_drift_propagation", summary)
        self.assertEqual(summary["autonomous_conclusion_authority"], "none")
        self.assertFalse(summary["safety"]["recursive_self_improvement_enabled"])

    def test_stability_and_meta_cognition_are_bounded(self):
        from hermes_cognition_runtime import build_cognitive_stability_summary, build_meta_cognition_summary

        stability = build_cognitive_stability_summary(write_outputs=False)
        meta = build_meta_cognition_summary(write_outputs=False)

        self.assertIn("stability_score", stability)
        self.assertIn("contradiction_volatility", stability)
        self.assertEqual(stability["stability_authority"], "advisory_only")
        self.assertIn("fragmentation_score", meta)
        self.assertIn("unresolved_cognition_count", meta)
        self.assertEqual(meta["self_modification_authority"], "none")

    def test_compression_routing_and_long_horizon_are_governed(self):
        from hermes_cognition_runtime import (
            build_cognitive_compression_summary,
            build_long_horizon_continuity_summary,
            build_strategic_routing_summary,
        )

        compression = build_cognitive_compression_summary(write_outputs=False)
        routing = build_strategic_routing_summary(write_outputs=False)
        horizon = build_long_horizon_continuity_summary(write_outputs=False)

        self.assertEqual(compression["compression_authority"], "bounded_summary_only")
        self.assertGreaterEqual(compression["compressed_cluster_count"], 3)
        self.assertGreaterEqual(len(routing["high_leverage_frontiers"]), 1)
        self.assertEqual(routing["execution_authority"], "none")
        self.assertIn("theory_persistence", horizon)
        self.assertIn("contradiction_lifespan", horizon)
        self.assertEqual(horizon["governance_mutation_authority"], "none")

    def test_emergent_cognition_dashboard_export_contains_read_only_panels(self):
        from hermes_cognition_runtime import build_cognition_status, write_cognition_dashboard

        with tempfile.TemporaryDirectory() as tmp:
            status = build_cognition_status(write_outputs=False)
            dashboard = write_cognition_dashboard(status=status, output_dir=Path(tmp))
            html = Path(dashboard["html_path"]).read_text(encoding="utf-8")
            data = Path(dashboard["json_path"]).read_text(encoding="utf-8")

        self.assertIn("Emergent Patterns", html)
        self.assertIn("Cognitive Stability", html)
        self.assertIn("emergent_patterns", data)
        self.assertIn("long_horizon_continuity", data)
        self.assertFalse(status["safety"]["autonomous_governance_mutation_enabled"])


if __name__ == "__main__":
    unittest.main()
