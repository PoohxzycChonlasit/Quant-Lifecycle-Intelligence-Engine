"""
hermes_compact_state.py — Read and light-update for QUANT_OS_COMPACT_STATE.md.

The only file this module is permitted to write is:
    obsidian_quant_research_os/90_MASTER_INDEX/QUANT_OS_COMPACT_STATE.md

It adds or replaces a section titled exactly:
    ## Last Hermes Scaffold Dry-Run

No update is performed during import or dry-run unless --update-compact-state
is explicitly passed on the CLI.
"""

import datetime
from pathlib import Path

from hermes_paths import COMPACT_STATE_FILE
from hermes_utf8_guard import guard_text

# Section heading that Hermes owns in the compact state file.
_HERMES_SECTION_HEADING = "## Last Hermes Scaffold Dry-Run"


def read_compact_state() -> str:
    """
    Read QUANT_OS_COMPACT_STATE.md and return its contents as a string.

    Returns an empty string if the file does not exist or cannot be read.
    """
    path: Path = COMPACT_STATE_FILE
    if not path.exists():
        return ""
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
        return guard_text(raw)
    except Exception as exc:
        print(f"[hermes_compact_state] WARNING: could not read compact state: {exc}")
        return ""


def build_dry_run_update(
    check_results: dict | None = None,
    timestamp: str | None = None,
) -> str:
    """
    Build the Markdown section string for the Last Hermes Scaffold Dry-Run entry.

    `check_results` is an optional dict of label→status strings.
    Returns the section as a string; does NOT write anything.
    """
    ts = timestamp or datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        _HERMES_SECTION_HEADING,
        "",
        f"- **Timestamp**: {ts}",
        "- **Mode**: dry-run (no model called, no Telegram, no autonomous loop)",
        "- **Runtime behavior changed**: No",
        "- **Live behavior changed**: No",
        "- **Secrets touched**: No",
    ]
    if check_results:
        lines.append("")
        lines.append("### Path / File Checks")
        for label, status in check_results.items():
            lines.append(f"- {label}: {status}")
    lines.append("")
    return "\n".join(lines)


def update_compact_state(new_section: str) -> bool:
    """
    Write `new_section` into COMPACT_STATE_FILE, replacing any existing
    _HERMES_SECTION_HEADING block or appending if not present.

    Returns True on success, False on failure.
    MUST NOT be called from dry-run path unless --update-compact-state is passed.
    """
    path: Path = COMPACT_STATE_FILE
    try:
        existing = read_compact_state()

        if _HERMES_SECTION_HEADING in existing:
            # Replace the existing Hermes section (everything from heading to
            # the next ## heading or end of file).
            parts = existing.split(_HERMES_SECTION_HEADING, 1)
            before = parts[0]
            after_raw = parts[1] if len(parts) > 1 else ""
            # Find start of next section
            next_section_idx = after_raw.find("\n## ", 1)
            if next_section_idx == -1:
                after = ""
            else:
                after = after_raw[next_section_idx:]
            updated = before.rstrip("\n") + "\n\n" + new_section.strip("\n") + "\n" + after
        else:
            updated = existing.rstrip("\n") + "\n\n" + new_section.strip("\n") + "\n"

        path.write_text(updated, encoding="utf-8")
        print(f"[hermes_compact_state] Compact state updated: {path}")
        return True
    except Exception as exc:
        print(f"[hermes_compact_state] ERROR: could not update compact state: {exc}")
        return False
