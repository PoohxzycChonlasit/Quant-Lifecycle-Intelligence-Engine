"""
hermes_config.py — Safe static configuration for Hermes Research Worker.

RESEARCH_ONLY and NO_RUNTIME_WRITES are hard-coded True.
These must not be overridden at runtime without explicit operator approval.
"""

import os

from hermes_paths import expected_startup_files

# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
MODEL = os.environ.get("HERMES_MODEL", "qwen3:latest")
FALLBACK_MODEL = os.environ.get("HERMES_FALLBACK_MODEL", "qwen2.5:latest")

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
OLLAMA_HOST    = os.environ.get("HERMES_OLLAMA_HOST", "http://localhost:11434")
OLLAMA_TIMEOUT = int(os.environ.get("HERMES_OLLAMA_TIMEOUT", "30"))

# ---------------------------------------------------------------------------
# Telegram — disabled in scaffold phase
# ---------------------------------------------------------------------------
TELEGRAM_ENABLED = os.environ.get("HERMES_TELEGRAM_ENABLED", "").lower() in {"1", "true", "yes", "on"}

# ---------------------------------------------------------------------------
# Autonomous loop — disabled in scaffold phase
# ---------------------------------------------------------------------------
AUTONOMOUS_LOOP_ENABLED = False
