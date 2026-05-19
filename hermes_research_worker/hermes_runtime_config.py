"""
Governed runtime configuration for Hermes.

This module centralizes local model, Ollama, Telegram, and scoped retrieval
settings. It never reads secret values for display, never enables trading, and
never grants runtime or replay authority.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping

from hermes_env import merged_env_with_dotenv


DEFAULT_MODEL = "qwen3:latest"
FALLBACK_MODEL = "qwen2.5:latest"
DEFAULT_OLLAMA_HOST = "http://localhost:11434"
DEFAULT_OLLAMA_TIMEOUT = 30
DEFAULT_RETRIEVAL_MAX_DOCUMENTS = 5


def _env_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(value: str | None, default: int, minimum: int = 1) -> int:
    try:
        parsed = int(str(value).strip())
    except (TypeError, ValueError):
        return default
    return max(minimum, parsed)


@dataclass(frozen=True)
class HermesRuntimeConfig:
    """Safe local runtime settings for governed Hermes operation."""

    model: str
    fallback_model: str
    ollama_host: str
    ollama_timeout: int
    retrieval_max_documents: int
    telegram_enabled: bool
    research_only: bool = True
    no_runtime_writes: bool = True
    autonomous_trading_enabled: bool = False
    autonomous_replay_enabled: bool = False
    autonomous_vault_rewrite_enabled: bool = False
    autonomous_truth_mutation_enabled: bool = False

    def as_safe_dict(self) -> dict[str, object]:
        return {
            "model": self.model,
            "fallback_model": self.fallback_model,
            "ollama_host": self.ollama_host,
            "ollama_timeout": self.ollama_timeout,
            "retrieval_max_documents": self.retrieval_max_documents,
            "telegram_enabled": self.telegram_enabled,
            "research_only": self.research_only,
            "no_runtime_writes": self.no_runtime_writes,
            "autonomous_trading_enabled": self.autonomous_trading_enabled,
            "autonomous_replay_enabled": self.autonomous_replay_enabled,
            "autonomous_vault_rewrite_enabled": self.autonomous_vault_rewrite_enabled,
            "autonomous_truth_mutation_enabled": self.autonomous_truth_mutation_enabled,
        }


def load_runtime_config(environ: Mapping[str, str] | None = None) -> HermesRuntimeConfig:
    """Load governed runtime config from environment variables."""

    env = merged_env_with_dotenv() if environ is None else environ
    return HermesRuntimeConfig(
        model=env.get("HERMES_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL,
        fallback_model=env.get("HERMES_FALLBACK_MODEL", FALLBACK_MODEL).strip() or FALLBACK_MODEL,
        ollama_host=env.get("HERMES_OLLAMA_HOST", DEFAULT_OLLAMA_HOST).strip() or DEFAULT_OLLAMA_HOST,
        ollama_timeout=_env_int(env.get("HERMES_OLLAMA_TIMEOUT"), DEFAULT_OLLAMA_TIMEOUT),
        retrieval_max_documents=_env_int(
            env.get("HERMES_RETRIEVAL_MAX_DOCS"),
            DEFAULT_RETRIEVAL_MAX_DOCUMENTS,
        ),
        telegram_enabled=_env_bool(env.get("HERMES_TELEGRAM_ENABLED"), False),
    )


def scoped_retrieval_policy(config: HermesRuntimeConfig | None = None) -> dict[str, object]:
    """Return the fixed scoped retrieval policy for governed startup."""

    cfg = config or load_runtime_config()
    return {
        "compact_state_first": True,
        "broad_scan_allowed": False,
        "runtime_repo_in_scope": False,
        "max_documents": cfg.retrieval_max_documents,
        "excluded_boundaries": [
            "runtime_trading_code",
            "replay_execution",
            "secrets",
            "autonomous_vault_rewrite",
        ],
    }
