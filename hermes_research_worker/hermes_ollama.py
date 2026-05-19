"""
Local Ollama health checks for governed Hermes.

Checks are local-only. Model probes use the configured local Ollama endpoint and
do not create runtime, replay, or trading authority.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from hermes_runtime_config import HermesRuntimeConfig, load_runtime_config


def _request_json(url: str, payload: dict[str, object] | None, timeout: int) -> dict[str, Any]:
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method="POST" if payload else "GET")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read().decode("utf-8", errors="replace")
    return json.loads(raw) if raw else {}


def list_models(config: HermesRuntimeConfig | None = None) -> dict[str, object]:
    """Return local Ollama tag status."""

    cfg = config or load_runtime_config()
    url = cfg.ollama_host.rstrip("/") + "/api/tags"
    try:
        data = _request_json(url, None, cfg.ollama_timeout)
        models = [item.get("name", "") for item in data.get("models", []) if item.get("name")]
        return {"ok": True, "host": cfg.ollama_host, "models": models}
    except urllib.error.URLError as exc:
        return {"ok": False, "host": cfg.ollama_host, "error": exc.__class__.__name__}
    except Exception as exc:
        return {"ok": False, "host": cfg.ollama_host, "error": exc.__class__.__name__}


def select_model(config: HermesRuntimeConfig | None = None) -> dict[str, object]:
    """Select preferred or fallback model from local Ollama model list."""

    cfg = config or load_runtime_config()
    tags = list_models(cfg)
    if not tags.get("ok"):
        return {"ok": False, "selected_model": None, "reason": tags.get("error", "OLLAMA_UNAVAILABLE")}
    models = set(tags.get("models", []))
    if cfg.model in models:
        return {"ok": True, "selected_model": cfg.model, "source": "preferred"}
    if cfg.fallback_model in models:
        return {"ok": True, "selected_model": cfg.fallback_model, "source": "fallback"}
    return {
        "ok": False,
        "selected_model": None,
        "reason": "MODEL_NOT_FOUND",
        "preferred": cfg.model,
        "fallback": cfg.fallback_model,
    }


def probe_model(config: HermesRuntimeConfig | None = None) -> dict[str, object]:
    """Run a one-token local model probe against Ollama."""

    cfg = config or load_runtime_config()
    selected = select_model(cfg)
    if not selected.get("ok"):
        return {"ok": False, "status": "MODEL_UNAVAILABLE", **selected}
    model = str(selected["selected_model"])
    url = cfg.ollama_host.rstrip("/") + "/api/generate"
    payload = {
        "model": model,
        "prompt": "Reply with OK.",
        "stream": False,
        "options": {"num_predict": 8},
    }
    try:
        data = _request_json(url, payload, cfg.ollama_timeout)
        completed = bool(data.get("done"))
        visible_text = bool(data.get("response") or data.get("thinking"))
        return {
            "ok": completed or visible_text,
            "status": "OK" if completed or visible_text else "EMPTY_RESPONSE",
            "model": model,
        }
    except urllib.error.URLError as exc:
        return {"ok": False, "status": "OLLAMA_PROBE_FAILED", "model": model, "error": exc.__class__.__name__}
    except Exception as exc:
        return {"ok": False, "status": "OLLAMA_PROBE_FAILED", "model": model, "error": exc.__class__.__name__}


def ollama_status(run_probe: bool = False, config: HermesRuntimeConfig | None = None) -> dict[str, object]:
    """Return local Ollama and model availability status."""

    cfg = config or load_runtime_config()
    tags = list_models(cfg)
    selected = select_model(cfg)
    status = {
        "host": cfg.ollama_host,
        "preferred_model": cfg.model,
        "fallback_model": cfg.fallback_model,
        "ollama_reachable": bool(tags.get("ok")),
        "available_models": tags.get("models", []),
        "model_selected": selected.get("selected_model"),
        "model_available": bool(selected.get("ok")),
    }
    if run_probe:
        status["model_probe"] = probe_model(cfg)
    return status
