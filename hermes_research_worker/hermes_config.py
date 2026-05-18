"""
hermes_config.py — Safe static configuration for Hermes Research Worker.

RESEARCH_ONLY and NO_RUNTIME_WRITES are hard-coded True.
These must not be overridden at runtime without explicit operator approval.
"""

from hermes_paths import expected_startup_files

# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
MODEL = "qwen3:latest"

# ---------------------------------------------------------------------------
# Safety flags — do not change without operator approval
# ---------------------------------------------------------------------------
RESEARCH_ONLY      = True   # Hermes never initiates trading, replay, or live actions
NO_RUNTIME_WRITES  = True   # Hermes never writes into SOURCE_PROJECT or runtime/ trees

# ---------------------------------------------------------------------------
# Context budget (files Hermes may read per task, per START_HERE rules)
# ---------------------------------------------------------------------------
DEFAULT_CONTEXT_BUDGET = 7   # normal task limit
DEEP_RESEARCH_BUDGET   = 15  # requires operator approval

# ---------------------------------------------------------------------------
# Startup files Hermes must read before any task
# ---------------------------------------------------------------------------
STARTUP_FILES = expected_startup_files()

# ---------------------------------------------------------------------------
# Ollama endpoint (local; no remote calls unless operator approves)
# ---------------------------------------------------------------------------
OLLAMA_HOST    = "http://localhost:11434"
OLLAMA_TIMEOUT = 10  # seconds for subprocess availability check

# ---------------------------------------------------------------------------
# Telegram — disabled in scaffold phase
# ---------------------------------------------------------------------------
TELEGRAM_ENABLED = False  # Must remain False until Telegram module is wired

# ---------------------------------------------------------------------------
# Autonomous loop — disabled in scaffold phase
# ---------------------------------------------------------------------------
AUTONOMOUS_LOOP_ENABLED = False
