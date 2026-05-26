import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


class ExecutableFarmingNotificationTests(unittest.TestCase):
    def test_farming_card_contains_required_fields_and_safety(self):
        from hermes_telegram_formatter import format_executable_farming_card

        card = format_executable_farming_card({
            "farming_state": "SEEDING",
            "pressure_state": "LOW",
            "unlock_readiness": "LOCKED",
            "top_target": {"target_id": "EXECUTABLE_PNL_DISCOVERY"},
            "top_pressure_target": {"pressure_id": "EXECUTABLE_PNL_PRESSURE"},
            "frontier_count": 0,
            "operator_action": "Operator review required; keep executable truth locked.",
        })

        self.assertIn("Farming State: SEEDING", card)
        self.assertIn("Pressure: LOW", card)
        self.assertIn("Unlock Readiness: LOCKED", card)
        self.assertIn("Top Target: EXECUTABLE_PNL_DISCOVERY", card)
        self.assertIn("Top Pressure: EXECUTABLE_PNL_PRESSURE", card)
        self.assertIn("Frontier Count: 0", card)
        self.assertIn("Action: Operator review required", card)
        self.assertIn("FARMING_PROGRESS", card)
        self.assertIn("PRESSURE_CHANGE", card)
        self.assertIn("FRONTIER_SIGNAL", card)
        self.assertIn("UNLOCK_READINESS", card)
        self.assertIn("Priority: LOW", card)
        self.assertIn("Advisory only", card)
        self.assertIn("No replay execution", card)

    def test_farming_card_derives_pressure_payload_defaults(self):
        from hermes_telegram_formatter import format_executable_farming_card

        card = format_executable_farming_card({
            "pressure_state": "HIGH",
            "unlock_readiness": "LOCKED",
            "top_pressure_target": {"pressure_id": "MOS_PRESSURE"},
            "frontier_count": 2,
            "operator_action": "Operator review required.",
        })

        self.assertIn("Farming State: SEEDING", card)
        self.assertIn("Pressure: HIGH", card)
        self.assertIn("Priority: HIGH", card)
        self.assertIn("Top Target: NONE", card)
        self.assertIn("Top Pressure: MOS_PRESSURE", card)
        self.assertIn("Frontier Count: 2", card)

    def test_antispam_suppresses_duplicate_locked_seed_notifications(self):
        from hermes_telegram_formatter import anti_spam_decision, format_executable_farming_card

        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "markers.json"
            card = format_executable_farming_card({
                "farming_state": "SEEDING",
                "pressure_state": "LOW",
                "unlock_readiness": "LOCKED",
                "top_target": {"target_id": "EXECUTABLE_PNL_DISCOVERY"},
                "top_pressure_target": {"pressure_id": "EXECUTABLE_PNL_PRESSURE"},
                "frontier_count": 0,
                "operator_action": "Operator review required.",
            })
            first = anti_spam_decision(
                "executable-farming-dashboard",
                card,
                marker_path=marker,
                now=1000,
                rate_limit_seconds=900,
            )
            second = anti_spam_decision(
                "executable-farming-dashboard",
                card,
                marker_path=marker,
                now=1100,
                rate_limit_seconds=900,
            )

        self.assertTrue(first["should_send"])
        self.assertFalse(second["should_send"])
        self.assertEqual(second["status"], "SUPPRESSED_DUPLICATE")

    def test_cli_help_exposes_notify_capable_commands(self):
        completed = subprocess.run(
            [sys.executable, "hermes_worker.py", "--help"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )

        self.assertIn("--executable-farming-dashboard", completed.stdout)
        self.assertIn("--executable-unlock-pressure", completed.stdout)
        self.assertIn("--notify-telegram", completed.stdout)


if __name__ == "__main__":
    unittest.main()
