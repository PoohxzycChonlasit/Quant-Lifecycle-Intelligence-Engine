"""
hermes_knowledge.py — Knowledge retrieval stubs for Hermes Research Worker.

Placeholder module. Not yet implemented.
Future purpose: read and index research docs, compact state, and discovery reports
to answer structured research queries.

Operating constraints (apply to all future implementations):
- Read scope only: startup docs, compact state, obsidian vault (explicit files only).
- No broad vault scans without operator approval.
- No writes to SOURCE_PROJECT, runtime/, logs/, or replay files.
- Context budget: DEFAULT_CONTEXT_BUDGET (7 files) for normal tasks.
"""


def load_startup_context() -> dict:
    """
    Stub: load required startup files into a structured context dict.
    Returns empty dict until implemented.
    """
    return {}


def query_compact_state(query: str) -> str:
    """
    Stub: answer a query against compact state content.
    Returns NEEDS_EVIDENCE until implemented.
    """
    return "NEEDS_EVIDENCE"


def summarize_discovery_report() -> str:
    """
    Stub: return a concise summary of PROJECT_DISCOVERY_REPORT.md.
    Returns NEEDS_EVIDENCE until implemented.
    """
    return "NEEDS_EVIDENCE"
