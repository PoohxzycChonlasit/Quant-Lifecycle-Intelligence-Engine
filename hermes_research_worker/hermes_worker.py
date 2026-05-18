"""
hermes_worker.py — CLI entry point for the Hermes Research Worker scaffold.

Usage:
    python hermes_worker.py --dry-run
    python hermes_worker.py --check-paths
    python hermes_worker.py --dry-run --update-compact-state

Hermes has NO runtime authority.
It does not call models, run Telegram, perform live trading, or scan the vault broadly.
"""

import argparse
import subprocess
import sys
from pathlib import Path

# Local imports (stdlib + hermes modules only)
import hermes_config as cfg
from hermes_paths import canonical_paths, optional_paths, expected_startup_files
from hermes_compact_state import (
    read_compact_state,
    build_dry_run_update,
    update_compact_state,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _check_ollama_model(model: str, timeout: int) -> str:
    """
    Run `ollama list` via subprocess and check whether `model` appears.
    Returns a status string; never raises.
    """
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if model in result.stdout:
            return f"AVAILABLE ({model} found in `ollama list`)"
        else:
            return f"NOT FOUND — `ollama list` ran but {model!r} not listed"
    except FileNotFoundError:
        return "WARNING: `ollama` command not found on PATH — model check skipped"
    except subprocess.TimeoutExpired:
        return f"WARNING: `ollama list` timed out after {timeout}s — model check skipped"
    except Exception as exc:
        return f"WARNING: model check failed ({exc}) — continuing"


def _section(title: str) -> None:
    print()
    print("=" * 60)
    print(f"  {title}")
    print("=" * 60)


# ---------------------------------------------------------------------------
# Sub-commands
# ---------------------------------------------------------------------------

def cmd_check_paths() -> dict:
    """Report canonical paths and startup docs without any writes."""
    _section("CHECK-PATHS")
    results: dict = {}

    print("\n[Canonical Paths]")
    for name, path in canonical_paths().items():
        exists = Path(path).exists()
        status = "OK" if exists else "MISSING"
        print(f"  {status}  {name}: {path}")
        results[name] = status

    print("\n[Optional / Future Paths]")
    for name, path in optional_paths().items():
        exists = Path(path).exists()
        status = "OK" if exists else "NOT YET CREATED"
        print(f"  {status}  {name}: {path}")
        results[name] = status

    print("\n[Startup Docs]")
    for doc_path in expected_startup_files():
        exists = Path(doc_path).exists()
        status = "OK" if exists else "MISSING"
        label = str(doc_path).replace(str(cfg.STARTUP_FILES[0].parent.parent), "...")
        print(f"  {status}  {label}")
        results[f"startup:{doc_path.name}"] = status

    return results


def cmd_dry_run(update_compact: bool = False) -> None:
    """
    Dry-run: validate scaffold state without calling any model or service.
    If update_compact is True, write the dry-run summary to compact state.
    """
    _section("DRY-RUN — Hermes Research Worker Scaffold")
    print()
    print(f"  Model configured : {cfg.MODEL}")
    print(f"  RESEARCH_ONLY    : {cfg.RESEARCH_ONLY}")
    print(f"  NO_RUNTIME_WRITES: {cfg.NO_RUNTIME_WRITES}")
    print(f"  TELEGRAM_ENABLED : {cfg.TELEGRAM_ENABLED}")
    print(f"  AUTONOMOUS_LOOP  : {cfg.AUTONOMOUS_LOOP_ENABLED}")
    print()

    # Path checks
    check_results = cmd_dry_run_paths = cmd_check_paths()

    # Compact state
    _section("Compact State Check")
    compact_content = read_compact_state()
    if compact_content:
        preview = compact_content[:200].replace("\n", " ")
        print(f"  OK  Compact state found ({len(compact_content)} chars). Preview: {preview!r}…")
        check_results["compact_state"] = "OK"
    else:
        print("  MISSING  Compact state file not found or empty.")
        check_results["compact_state"] = "MISSING"

    # Ollama model availability
    _section("Model Availability Check")
    model_status = _check_ollama_model(cfg.MODEL, cfg.OLLAMA_TIMEOUT)
    print(f"  {model_status}")
    check_results[f"ollama:{cfg.MODEL}"] = model_status

    _section("Dry-Run Safety Confirmation")
    print("  runtime behavior changed : No")
    print("  live behavior changed    : No")
    print("  secrets touched          : No")
    print("  model called             : No")
    print("  Telegram sent            : No")
    print("  autonomous loop started  : No")
    print()

    if update_compact:
        _section("Updating Compact State")
        section_text = build_dry_run_update(check_results=check_results)
        ok = update_compact_state(section_text)
        if ok:
            print("  Compact state updated with dry-run results.")
        else:
            print("  WARNING: compact state update failed — see messages above.")
    else:
        print("  (Pass --update-compact-state to write dry-run results to compact state.)")

    print()
    print("Dry-run complete.")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="hermes_worker",
        description="Hermes Research Worker — scaffold phase CLI (research-only, no runtime authority).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print scaffold status and check paths/docs. Does not call any model.",
    )
    parser.add_argument(
        "--check-paths",
        action="store_true",
        help="Report canonical paths and startup docs. No writes.",
    )
    parser.add_argument(
        "--update-compact-state",
        action="store_true",
        help=(
            "When combined with --dry-run, write dry-run results to "
            "QUANT_OS_COMPACT_STATE.md. "
            "Only writes that single file. Must be explicitly passed."
        ),
    )

    args = parser.parse_args()

    if not any([args.dry_run, args.check_paths]):
        parser.print_help()
        sys.exit(0)

    if args.check_paths:
        cmd_check_paths()

    if args.dry_run:
        cmd_dry_run(update_compact=args.update_compact_state)


if __name__ == "__main__":
    main()
