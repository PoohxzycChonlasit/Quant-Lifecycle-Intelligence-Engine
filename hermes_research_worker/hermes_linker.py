"""
hermes_linker.py — Cross-document link resolution stubs for Hermes Research Worker.

Placeholder module. Not yet implemented.
Future purpose: resolve [[WikiLink]] references in Obsidian vault notes to actual
file paths, supporting safe targeted reads within the context budget.

Operating constraints (apply to all future implementations):
- Resolve links to file paths only; do not auto-read linked files.
- Never resolve links that point outside the OBSIDIAN_VAULT or allowed read scope.
- Do not perform broad vault scans; process explicit lists of links only.
- No writes of any kind.
"""

from pathlib import Path


def resolve_wikilink(link_text: str, vault_root: Path) -> Path | None:
    """
    Stub: resolve a [[WikiLink]] string to an absolute path within vault_root.
    Returns None until implemented.
    """
    return None


def extract_wikilinks(markdown_text: str) -> list:
    """
    Stub: extract all [[WikiLink]] references from a markdown string.
    Returns empty list until implemented.
    """
    return []


def build_link_map(file_paths: list) -> dict:
    """
    Stub: build a map of link_text → resolved_path for a list of files.
    Returns empty dict until implemented.
    """
    return {}
