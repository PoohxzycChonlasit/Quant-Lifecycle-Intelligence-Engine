import os
import sys
import unittest
import tempfile
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class GovernedRuntimeConfigTests(unittest.TestCase):
    def test_runtime_config_uses_env_overrides_and_keeps_safety_flags(self):
        from hermes_runtime_config import load_runtime_config

        config = load_runtime_config(
            {
                "HERMES_MODEL": "qwen2.5:latest",
                "HERMES_OLLAMA_HOST": "http://127.0.0.1:11434",
                "HERMES_OLLAMA_TIMEOUT": "17",
                "HERMES_RETRIEVAL_MAX_DOCS": "3",
            }
        )

        self.assertEqual(config.model, "qwen2.5:latest")
        self.assertEqual(config.ollama_host, "http://127.0.0.1:11434")
        self.assertEqual(config.ollama_timeout, 17)
        self.assertEqual(config.retrieval_max_documents, 3)
        self.assertTrue(config.research_only)
        self.assertTrue(config.no_runtime_writes)
        self.assertFalse(config.autonomous_trading_enabled)
        self.assertFalse(config.autonomous_replay_enabled)
        self.assertFalse(config.autonomous_vault_rewrite_enabled)

    def test_telegram_config_never_exposes_token_in_status(self):
        from hermes_telegram import load_telegram_config, telegram_status

        secret = "123456:SECRET_TOKEN"
        config = load_telegram_config(
            {
                "HERMES_TELEGRAM_BOT_TOKEN": secret,
                "HERMES_TELEGRAM_CHAT_ID": "987654",
                "HERMES_TELEGRAM_ENABLED": "1",
            }
        )
        status = telegram_status(config)

        self.assertTrue(status["configured"])
        self.assertEqual(status["mode"], "notification_only")
        self.assertNotIn(secret, repr(status))
        self.assertEqual(status["token"], "SET")
        self.assertEqual(status["chat_id"], "SET")

    def test_telegram_disabled_when_env_missing(self):
        from hermes_telegram import load_telegram_config, telegram_status

        config = load_telegram_config({})
        status = telegram_status(config)

        self.assertFalse(status["configured"])
        self.assertEqual(status["status"], "NOT_CONFIGURED")
        self.assertEqual(status["token"], "UNSET")
        self.assertEqual(status["chat_id"], "UNSET")

    def test_startup_plan_is_governed_and_non_runtime(self):
        from hermes_startup_runtime import build_startup_plan

        plan = build_startup_plan()

        self.assertEqual(plan["mode"], "governed_semi_autonomous")
        self.assertFalse(plan["runtime_repo_in_scope"])
        self.assertFalse(plan["autonomous_trading_enabled"])
        self.assertFalse(plan["autonomous_replay_execution_enabled"])
        self.assertFalse(plan["autonomous_vault_rewriting_enabled"])
        self.assertIn("compact_state_load", plan["allowed_steps"])

    def test_env_file_loader_reads_values_without_overwriting_existing_env(self):
        from hermes_env import load_env_file

        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text(
                "\n".join(
                    [
                        "HERMES_TELEGRAM_ENABLED=1",
                        "HERMES_TELEGRAM_BOT_TOKEN=from-file",
                        "HERMES_TELEGRAM_CHAT_ID=123456789",
                    ]
                ),
                encoding="utf-8",
            )
            env = {"HERMES_TELEGRAM_BOT_TOKEN": "already-set"}
            loaded = load_env_file(env_path, environ=env, override=False)

        self.assertTrue(loaded["loaded"])
        self.assertIn("HERMES_TELEGRAM_ENABLED", loaded["keys_loaded"])
        self.assertEqual(env["HERMES_TELEGRAM_BOT_TOKEN"], "already-set")
        self.assertEqual(env["HERMES_TELEGRAM_CHAT_ID"], "123456789")
        self.assertNotIn("from-file", repr(loaded))

    def test_telegram_setup_status_masks_secret_like_values(self):
        from hermes_telegram import load_telegram_config, telegram_setup_status

        config = load_telegram_config(
            {
                "HERMES_TELEGRAM_ENABLED": "1",
                "HERMES_TELEGRAM_BOT_TOKEN": "123456:SECRET_TOKEN",
                "HERMES_TELEGRAM_CHAT_ID": "987654321",
            }
        )
        status = telegram_setup_status(config)

        self.assertEqual(status["bot_token"], "SET")
        self.assertEqual(status["chat_id"], "SET")
        self.assertNotIn("SECRET_TOKEN", repr(status))
        self.assertNotIn("987654321", repr(status))
        self.assertIn("notification-only", "\n".join(status["setup_steps"]))

    def test_notification_summary_contains_governance_boundaries(self):
        from hermes_notifications import build_startup_summary_message

        message = build_startup_summary_message(
            {
                "ollama": {"ollama_reachable": True, "model_selected": "qwen3:latest"},
                "telegram": {"status": "READY"},
                "compact_state_loaded": True,
                "refreshed": ["research_state", "task_queue"],
                "safety": {
                    "runtime_behavior_changed": False,
                    "autonomous_trading_enabled": False,
                    "autonomous_replay_execution_enabled": False,
                    "autonomous_vault_rewriting_enabled": False,
                },
            }
        )

        self.assertIn("Hermes governed startup", message)
        self.assertIn("qwen3:latest", message)
        self.assertIn("runtime_behavior_changed=False", message)
        self.assertIn("autonomous_trading=False", message)


if __name__ == "__main__":
    unittest.main()
