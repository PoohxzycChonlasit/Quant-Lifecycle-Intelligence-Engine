"""
hermes_paths.py — Canonical path definitions for the Hermes Research Worker.

All paths are anchored to the workspace root.
Hermes has no runtime authority and must not modify source, runtime, strategy,
wallet, risk, execution, or replay files.
"""

from pathlib import Path

# ---------------------------------------------------------------------------
# Workspace root
# ---------------------------------------------------------------------------
ROOT = Path(r"C:\Users\POOHXYZ\Desktop\quant")

# ---------------------------------------------------------------------------
# Canonical project paths
# ---------------------------------------------------------------------------
SOURCE_PROJECT   = ROOT / "Polymarket-Adaptive-Quant-Engine-v.1"
OBSIDIAN_VAULT   = ROOT / "obsidian_quant_research_os"
QUANT_RESEARCH_OS = ROOT / "QUANT_RESEARCH_OS"
BOOTSTRAP        = ROOT / "shared_ai_bootstrap"
HERMES           = ROOT / "hermes_research_worker"

# ---------------------------------------------------------------------------
# Compact state (the single file Hermes is permitted to update)
# ---------------------------------------------------------------------------
COMPACT_STATE_FILE = (
    OBSIDIAN_VAULT / "90_MASTER_INDEX" / "QUANT_OS_COMPACT_STATE.md"
)

# ---------------------------------------------------------------------------
# Hermes-owned output directory (future/optional — not yet created)
# ---------------------------------------------------------------------------
HERMES_REPORTS = HERMES / "outputs" / "hermes_reports"


def canonical_paths() -> dict:
    """Return mandatory canonical paths as a name→Path dict.

    HERMES_REPORTS is intentionally excluded: it is a future output directory
    that does not exist until first use and must not be flagged as MISSING.
    """
    return {
        "ROOT":             ROOT,
        "SOURCE_PROJECT":   SOURCE_PROJECT,
        "OBSIDIAN_VAULT":   OBSIDIAN_VAULT,
        "QUANT_RESEARCH_OS": QUANT_RESEARCH_OS,
        "BOOTSTRAP":        BOOTSTRAP,
        "HERMES":           HERMES,
        "COMPACT_STATE_FILE": COMPACT_STATE_FILE,
    }


def optional_paths() -> dict:
    """Return optional/future paths that are informational only (no MISSING status)."""
    return {
        "HERMES_REPORTS": HERMES_REPORTS,
    }


def expected_startup_files() -> list:
    """Return the ordered list of required startup docs for Hermes."""
    return [
        BOOTSTRAP / "START_HERE_FOR_ALL_AGENTS.md",
        ROOT / "PROJECT_DISCOVERY_REPORT.md",
        ROOT / "QUANT_RESEARCH_OS" / "MASTER_QUANT_OS_INDEX.md",
        COMPACT_STATE_FILE,
    ]
