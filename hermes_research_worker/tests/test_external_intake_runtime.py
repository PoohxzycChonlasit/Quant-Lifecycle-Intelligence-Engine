"""
Tests for Phase 38 — Manual External Research Intake UX.

Validates:
- Manual URL intake creates queued note without browsing
- Manual text intake creates queued note
- Source status defaults to CANDIDATE_SOURCE
- Hype filtering runs on ingested content
- Digest summarizes queued items
- Bridge-after works only for text-backed signals
- No protected runtime repo scan
- No secrets printed
"""

from __future__ import annotations

import inspect
import json
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch


# ---------------------------------------------------------------------------
# Helper: redirect all intake paths to a temp dir
# ---------------------------------------------------------------------------

@contextmanager
def _temp_intake(m):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        intake_dir = tmp_path / "manual_intake"
        output_dir = tmp_path / "outputs"
        with (
            patch.object(m, "MANUAL_INTAKE_DIR", intake_dir),
            patch.object(m, "OUTPUT_DIR", output_dir),
            patch.object(m, "MANUAL_INTAKE_STATUS_FILE", output_dir / "manual_intake_status.json"),
            patch.object(m, "LATEST_MANUAL_INTAKE_DIGEST", output_dir / "latest_manual_intake_digest.json"),
        ):
            yield intake_dir, output_dir


class TestManualIntakeURL(unittest.TestCase):
    """URL intake creates a queued DRAFT note without browsing."""

    def test_url_intake_creates_note_in_manual_intake_dir(self):
        import hermes_external_intake as m

        with _temp_intake(m) as (intake_dir, output_dir):
            result = m.manual_intake_url(
                source_type="X_THREADS",
                title="Test URL Intake",
                url="https://example.com/thread",
            )
            note_path = Path(result["note_path"])
            self.assertTrue(note_path.exists(), "Intake note file must be created")
            self.assertIn("INTAKE-", note_path.name, "Filename must start with INTAKE-")

            raw = note_path.read_text(encoding="utf-8")
            self.assertIn("url_draft_no_browsing", raw)
            self.assertIn("truth_status: unverified", raw)
            self.assertIn("operator_review: required", raw)
            self.assertIn("extraction_status: queued", raw)
            self.assertIn("bridge_status: pending", raw)

    def test_url_intake_does_not_browse(self):
        import hermes_external_intake as m

        with _temp_intake(m) as _:
            result = m.manual_intake_url(
                source_type="GITHUB",
                title="GitHub Repo Intake",
                url="https://github.com/example/repo",
            )

        safety = result["safety"]
        self.assertFalse(safety["autonomous_browsing_enabled"])
        self.assertFalse(safety["arbitrary_url_fetching_enabled"])
        self.assertTrue(result["no_autonomous_browsing"])

    def test_url_intake_source_status_defaults_to_candidate_source(self):
        import hermes_external_intake as m

        with _temp_intake(m) as (intake_dir, _):
            result = m.manual_intake_url(
                source_type="BLOGS",
                title="Blog Post",
                url="https://example.com/blog",
            )
            note_path = Path(result["note_path"])
            self.assertEqual(result["source_registry_status"], "CANDIDATE_SOURCE")
            raw = note_path.read_text(encoding="utf-8")
            self.assertIn("CANDIDATE_SOURCE", raw)


class TestManualIntakeText(unittest.TestCase):
    """Text intake creates a DRAFT note."""

    def test_text_intake_creates_note(self):
        import hermes_external_intake as m

        with _temp_intake(m) as (intake_dir, _):
            result = m.manual_intake_text(
                source_type="BLOGS",
                title="Manual Test Signal",
                text="Prediction market queue behavior may influence fill quality during thin liquidity.",
            )
            note_path = Path(result["note_path"])
            self.assertTrue(note_path.exists())
            raw = note_path.read_text(encoding="utf-8")
            self.assertIn("manual_text", raw)
            self.assertIn("truth_status: unverified", raw)
            self.assertIn("operator_review: required", raw)
            self.assertIn("CANDIDATE_SOURCE", raw)
            self.assertIn("Prediction market queue behavior", raw)

    def test_text_intake_source_status_defaults_to_candidate_source(self):
        import hermes_external_intake as m

        with _temp_intake(m) as _:
            result = m.manual_intake_text(
                source_type="PAPERS",
                title="Arb Paper",
                text="Arbitrage opportunities in prediction markets are bounded by liquidity.",
            )

        self.assertEqual(result["source_registry_status"], "CANDIDATE_SOURCE")


class TestHypeFiltering(unittest.TestCase):
    """Hype filtering runs on intake content."""

    def test_hype_filtering_flags_high_risk_text(self):
        import hermes_external_intake as m

        with _temp_intake(m) as (intake_dir, _):
            result = m.manual_intake_text(
                source_type="BLOGS",
                title="Hype Test",
                text="Guaranteed alpha with risk-free returns. 100x secret insider strategy.",
            )
            note_path = Path(result["note_path"])
            self.assertEqual(result["hype_risk"], "HIGH")
            raw = note_path.read_text(encoding="utf-8")
            self.assertIn("HIGH", raw)

    def test_low_risk_text_passes_filter(self):
        import hermes_external_intake as m

        with _temp_intake(m) as _:
            result = m.manual_intake_text(
                source_type="PAPERS",
                title="Clean Research",
                text="Orderbook imbalance and queue behavior may affect lifecycle observability.",
            )

        self.assertEqual(result["hype_risk"], "LOW")


class TestDigest(unittest.TestCase):
    """Digest summarizes queued manual intake notes."""

    def test_digest_builds_from_queued_notes(self):
        import hermes_external_intake as m

        with _temp_intake(m) as (intake_dir, output_dir):
            m.manual_intake_text(
                source_type="BLOGS",
                title="First Signal",
                text="Spread compression velocity is observable from market snapshots.",
            )
            m.manual_intake_text(
                source_type="PAPERS",
                title="Second Signal",
                text="Markov chain regime transitions may have predictive power.",
            )
            digest = m.manual_intake_digest()

            self.assertGreaterEqual(digest["total_queued"], 2)
            self.assertEqual(digest["authority"], "advisory_only")
            self.assertTrue(digest["no_autonomous_browsing"])
            self.assertTrue(digest["no_auto_trust"])

            digest_path = output_dir / "latest_manual_intake_digest.json"
            self.assertTrue(digest_path.exists())
            loaded = json.loads(digest_path.read_text(encoding="utf-8"))
            self.assertIn("total_queued", loaded)
            self.assertIn("recent_items", loaded)

    def test_digest_output_has_advisory_authority(self):
        import hermes_external_intake as m

        with _temp_intake(m) as _:
            digest = m.manual_intake_digest()

        self.assertEqual(digest["authority"], "advisory_only")
        safety = digest["safety"]
        self.assertFalse(safety["autonomous_trading_enabled"])
        self.assertFalse(safety["autonomous_truth_mutation_enabled"])
        self.assertFalse(safety["secrets_exposed"])


class TestBridgeAfter(unittest.TestCase):
    """Bridge-after only works for text-backed signals and fails gracefully."""

    def test_bridge_after_is_text_backed_only(self):
        """URL intake has no bridge_after param; text intake does."""
        import hermes_external_intake as m

        sig_url = inspect.signature(m.manual_intake_url)
        self.assertNotIn("bridge_after", sig_url.parameters)

        sig_text = inspect.signature(m.manual_intake_text)
        self.assertIn("bridge_after", sig_text.parameters)

    def test_bridge_after_false_by_default(self):
        import hermes_external_intake as m

        with _temp_intake(m) as _:
            result = m.manual_intake_text(
                source_type="BLOGS",
                title="No Bridge",
                text="Some research observation about spread behavior.",
            )

        self.assertEqual(result["bridge_status"], "pending")
        self.assertIsNone(result.get("bridge_after_result"))

    def test_bridge_after_triggers_bridge_and_note_still_created(self):
        import hermes_external_intake as m

        with _temp_intake(m) as (intake_dir, _):
            with patch(
                "hermes_external_signal_bridge.build_external_signal_bridge",
                return_value={
                    "bridge_count": 1,
                    "proposals_created": [],
                    "hype_filtered_count": 0,
                },
            ):
                result = m.manual_intake_text(
                    source_type="BLOGS",
                    title="Bridge After Test",
                    text="Orderbook imbalance and queue behavior may affect lifecycle observability.",
                    bridge_after=True,
                )
            note_path = Path(result["note_path"])
            self.assertTrue(note_path.exists(), "Note must exist even when bridge_after=True")

        self.assertEqual(result["bridge_status"], "bridged")
        br = result["bridge_after_result"]
        self.assertTrue(br["bridge_triggered"])
        self.assertEqual(br["bridge_count"], 1)


class TestSafetyIsolation(unittest.TestCase):
    """No protected runtime repo scan, no secrets printed."""

    def test_no_protected_runtime_repo_scan(self):
        import hermes_external_intake

        source = inspect.getsource(hermes_external_intake)
        forbidden = [
            "Polymarket-Adaptive-Quant-Engine",
            "SOURCE_PROJECT",
            "live_trading",
            "execution_engine",
            "wallet",
        ]
        for token in forbidden:
            self.assertNotIn(token, source, f"Must not reference: {token}")

    def test_no_credential_values_in_output(self):
        """Output JSON must not contain actual credential values."""
        import hermes_external_intake as m

        with _temp_intake(m) as _:
            status = m.manual_intake_status()
            digest = m.manual_intake_digest()

        status_str = json.dumps(status)
        digest_str = json.dumps(digest)

        # Check for actual credential value patterns (not key names)
        forbidden_values = ["BOT_TOKEN", "API_KEY", "PRIVATE_KEY", "password123"]
        for val in forbidden_values:
            self.assertNotIn(val.lower(), status_str.lower())
            self.assertNotIn(val.lower(), digest_str.lower())

        # Confirm secrets_exposed flag is False
        self.assertFalse(status["safety"]["secrets_exposed"])
        self.assertFalse(digest["safety"]["secrets_exposed"])

    def test_all_safety_flags_false(self):
        import hermes_external_intake as m

        with _temp_intake(m) as _:
            result = m.manual_intake_text(
                source_type="BLOGS",
                title="Safety Check",
                text="Checking safety flags.",
            )

        for key, value in result["safety"].items():
            self.assertFalse(value, f"Safety flag {key} must be False")

    def test_source_registry_has_five_statuses_no_auto_trusted(self):
        import hermes_external_intake as m

        self.assertIn("CANDIDATE_SOURCE", m.SOURCE_STATUSES)
        self.assertIn("WATCHLIST", m.SOURCE_STATUSES)
        self.assertIn("TRUSTED_CANDIDATE", m.SOURCE_STATUSES)
        self.assertIn("HIGH_NOISE", m.SOURCE_STATUSES)
        self.assertIn("BLOCKED_SOURCE", m.SOURCE_STATUSES)
        self.assertEqual(len(m.SOURCE_STATUSES), 5)
        # No unconditional TRUSTED status
        self.assertNotIn("TRUSTED", m.SOURCE_STATUSES)
        self.assertNotIn("APPROVED", m.SOURCE_STATUSES)
        self.assertNotIn("REVIEWED", m.SOURCE_STATUSES)


if __name__ == "__main__":
    unittest.main()
