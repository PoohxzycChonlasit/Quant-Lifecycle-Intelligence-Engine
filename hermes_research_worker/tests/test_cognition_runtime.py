import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class CognitionRuntimeTests(unittest.TestCase):
    def test_frontier_pressure_summary_routes_blocking_contradiction(self):
        from hermes_cognition_runtime import build_frontier_pressure_summary

        summary = build_frontier_pressure_summary(write_outputs=False)

        self.assertGreaterEqual(summary["pressure_note_count"], 3)
        self.assertEqual(summary["highest_pressure"]["urgency"], "P0_BLOCKING")
        self.assertIn("CONTRADICTION", summary["highest_pressure"]["name"].upper())
        self.assertFalse(summary["safety"]["autonomous_replay_execution_enabled"])
        self.assertFalse(summary["safety"]["autonomous_truth_mutation_enabled"])

    def test_proposal_queue_summary_is_draft_only_and_operator_reviewed(self):
        from hermes_cognition_runtime import build_proposal_queue_summary

        summary = build_proposal_queue_summary(write_outputs=False)

        self.assertGreaterEqual(summary["proposal_count"], 4)
        self.assertEqual(summary["non_draft_count"], 0)
        self.assertIn("operator review", summary["next_operator_action"].lower())
        self.assertFalse(summary["safety"]["autonomous_execution_enabled"])

    def test_session_guidance_returns_safe_next_action(self):
        from hermes_cognition_runtime import build_session_guidance_summary

        summary = build_session_guidance_summary(write_outputs=False)

        self.assertIn("frontier", summary)
        self.assertIn("proposal", summary)
        self.assertIn("contradiction", summary["next_best_cognition_action"].lower())
        self.assertEqual(summary["authority"], "advisory_only")

    def test_dashboard_export_contains_read_only_cognition_payload(self):
        from hermes_cognition_runtime import build_cognition_status, write_cognition_dashboard

        with tempfile.TemporaryDirectory() as tmp:
            status = build_cognition_status(write_outputs=False)
            dashboard = write_cognition_dashboard(status=status, output_dir=Path(tmp))
            html = Path(dashboard["html_path"]).read_text(encoding="utf-8")
            data = Path(dashboard["json_path"]).read_text(encoding="utf-8")

        self.assertIn("Hermes Cognition Dashboard", html)
        self.assertIn("read-only", html.lower())
        self.assertIn("frontier_pressure", data)
        self.assertFalse(status["safety"]["autonomous_vault_rewriting_enabled"])


if __name__ == "__main__":
    unittest.main()
