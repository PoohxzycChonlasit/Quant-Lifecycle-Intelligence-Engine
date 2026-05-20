import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def sample_proposal(title: str = "Replay Continuity Stress Metric") -> dict:
    return {
        "proposal_id": f"GEN-{title.upper().replace(' ', '_')}",
        "title": title,
        "status": "DRAFT",
        "truth_status": "unverified",
        "confidence": "weak_signal",
        "operator_review": "required",
        "source_signals": ["replay_starvation", "ev_blindness"],
        "linked_entities": ["ENTITY_REPLAY_STARVATION", "ENTITY_EV_BLINDNESS"],
        "linked_frontiers": ["FRONTIER_EV_BLINDNESS"],
        "linked_contradictions": ["PRESSURE_CONTRADICTION_ZONES"],
        "why_it_matters": "Replay review may remain underpowered when EV lineage is missing.",
        "suggested_next_review": "Review replay evidence lineage before promotion work.",
        "priority": "high",
        "telegram_bot_token": "123456:SECRET_TOKEN_SHOULD_NOT_RENDER",
    }


class ProposalTelegramAlertTests(unittest.TestCase):
    def test_single_proposal_formatting_is_mobile_scannable_and_governed(self):
        from hermes_proposal_alerts import format_single_proposal_alert

        message = format_single_proposal_alert(sample_proposal())

        self.assertIn("🧠", message)
        self.assertIn("New Weak Signal / Emergent Proposal", message)
        self.assertIn("Replay Continuity Stress Metric", message)
        self.assertIn("Why it matters: Replay review may remain underpowered", message)
        self.assertIn("confidence: weak_signal", message)
        self.assertIn("truth_status: unverified", message)
        self.assertIn("priority/pressure: high", message)
        self.assertIn("ENTITY_REPLAY_STARVATION", message)
        self.assertIn("FRONTIER_EV_BLINDNESS", message)
        self.assertIn("Action: Review replay evidence lineage", message)
        self.assertIn("Advisory only. Operator review required.", message)

    def test_digest_formatting_batches_two_to_five_proposals(self):
        from hermes_proposal_alerts import format_proposal_digest

        proposals = [sample_proposal(f"Proposal {index}") for index in range(1, 4)]
        message = format_proposal_digest(proposals)

        self.assertIn("🧠 Hermes Research Digest", message)
        self.assertIn("3 new weak-signal proposals", message)
        self.assertIn("1. Proposal 1", message)
        self.assertIn("2. Proposal 2", message)
        self.assertIn("3. Proposal 3", message)
        self.assertIn("Advisory only. Operator review required.", message)

    def test_digest_limits_to_top_five_and_reports_pending_count(self):
        from hermes_proposal_alerts import format_proposal_digest

        proposals = [sample_proposal(f"Proposal {index}") for index in range(1, 7)]
        message = format_proposal_digest(proposals)

        self.assertIn("1 more pending review", message)
        self.assertIn("5. Proposal 5", message)
        self.assertNotIn("6. Proposal 6", message)

    def test_alert_format_does_not_expose_raw_token_or_secret_fields(self):
        from hermes_proposal_alerts import format_single_proposal_alert

        message = format_single_proposal_alert(sample_proposal())

        self.assertNotIn("SECRET_TOKEN_SHOULD_NOT_RENDER", message)
        self.assertNotIn("telegram_bot_token", message)

    def test_sent_marker_prevents_resending_already_sent_proposals(self):
        from hermes_proposal_alerts import load_sent_marker, mark_proposals_sent, unsent_proposals

        proposals = [sample_proposal("Proposal A"), sample_proposal("Proposal B")]
        with tempfile.TemporaryDirectory() as tmp:
            marker_path = Path(tmp) / "sent_proposal_alerts.json"
            mark_proposals_sent([proposals[0]], marker_path=marker_path)
            sent = load_sent_marker(marker_path=marker_path)
            remaining = unsent_proposals(proposals, sent)

        self.assertEqual([proposal["title"] for proposal in remaining], ["Proposal B"])

    def test_telegram_unconfigured_is_handled_safely_and_preview_is_written(self):
        from hermes_proposal_alerts import notify_generated_proposals

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            latest_json = root / "latest_generated_proposals.json"
            preview_path = root / "latest_proposal_alert_preview.md"
            marker_path = root / "sent_proposal_alerts.json"
            latest_json.write_text(json.dumps({"proposals": [sample_proposal()]}), encoding="utf-8")

            result = notify_generated_proposals(
                latest_json_path=latest_json,
                preview_path=preview_path,
                marker_path=marker_path,
                telegram_sender=lambda message: {
                    "ok": False,
                    "status": "NOT_CONFIGURED",
                    "notification_sent": False,
                },
            )

        self.assertEqual(result["status"], "NOT_CONFIGURED")
        self.assertFalse(result["notification_sent"])
        self.assertFalse(result["sent_marker_updated"])
        self.assertTrue(result["preview_written"])
        self.assertIn("latest_proposal_alert_preview.md", result["preview_path"])


if __name__ == "__main__":
    unittest.main()
