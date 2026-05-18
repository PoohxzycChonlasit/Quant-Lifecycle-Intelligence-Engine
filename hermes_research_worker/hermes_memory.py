"""
hermes_memory.py — Session memory stubs for Hermes Research Worker.

Placeholder module. Not yet implemented.
Future purpose: maintain lightweight in-session context (read files, prior queries,
intermediate findings) without persisting runtime state or writing to source trees.

Operating constraints (apply to all future implementations):
- In-session only; no cross-session persistence to runtime or source files.
- Must not store or log secrets, wallet data, or live trading state.
- Allowed write target for future persistence: hermes_research_worker/outputs/ only.
"""


def init_session() -> dict:
    """
    Stub: initialize a clean in-session memory store.
    Returns empty dict until implemented.
    """
    return {}


def record_file_read(session: dict, path: str) -> None:
    """
    Stub: record that a file was read this session (for context budget tracking).
    No-op until implemented.
    """
    pass


def get_context_budget_remaining(session: dict, budget: int) -> int:
    """
    Stub: return how many more files may be read in this session.
    Returns full budget until implemented.
    """
    return budget


def clear_session(session: dict) -> None:
    """
    Stub: clear the session memory store.
    No-op until implemented.
    """
    pass
