"""
Safe local .env loading for governed Hermes.

Values are loaded for process use only. Status returns key names and counts,
never secret values.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import MutableMapping


DEFAULT_ENV_FILE = Path(__file__).resolve().parent / ".env"
SECRET_KEY_MARKERS = ("TOKEN", "SECRET", "KEY", "CHAT_ID")


def _parse_env_line(line: str) -> tuple[str, str] | None:
    stripped = line.strip()
    if not stripped or stripped.startswith("#") or "=" not in stripped:
        return None
    key, value = stripped.split("=", 1)
    key = key.strip()
    value = value.strip().strip('"').strip("'")
    if not key:
        return None
    return key, value


def load_env_file(
    path: str | Path = DEFAULT_ENV_FILE,
    *,
    environ: MutableMapping[str, str] | None = None,
    override: bool = False,
) -> dict[str, object]:
    """Load dotenv-style key/value pairs without returning secret values."""

    env = os.environ if environ is None else environ
    env_path = Path(path)
    loaded_keys: list[str] = []
    skipped_existing: list[str] = []
    if not env_path.exists():
        return {"loaded": False, "path": str(env_path), "keys_loaded": [], "skipped_existing": []}

    for line in env_path.read_text(encoding="utf-8", errors="replace").splitlines():
        parsed = _parse_env_line(line)
        if parsed is None:
            continue
        key, value = parsed
        if key in env and not override:
            skipped_existing.append(key)
            continue
        env[key] = value
        loaded_keys.append(key)

    return {
        "loaded": True,
        "path": str(env_path),
        "keys_loaded": loaded_keys,
        "skipped_existing": skipped_existing,
    }


def merged_env_with_dotenv(path: str | Path = DEFAULT_ENV_FILE) -> dict[str, str]:
    """Return a copy of os.environ after loading local .env values."""

    env = dict(os.environ)
    load_env_file(path, environ=env, override=False)
    return env


def mask_value(value: str | None, *, visible_tail: int = 4) -> str:
    """Mask a secret-like value for logs/status output."""

    if not value:
        return "UNSET"
    if len(value) <= visible_tail:
        return "SET"
    return f"SET:***{value[-visible_tail:]}"
