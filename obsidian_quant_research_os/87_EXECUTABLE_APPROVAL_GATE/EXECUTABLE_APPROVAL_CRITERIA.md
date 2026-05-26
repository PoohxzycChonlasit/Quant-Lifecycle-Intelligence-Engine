# Executable Approval Criteria

Gate states:

- BLOCKED
- NEEDS_EVIDENCE
- APPROVED_FOR_REVIEW

Rules:

- `executable_pnl` cannot be approved while it is `N/A`.
- Dust and minimum-size rejection block executable approval.
- Path join `0/77` blocks executable approval.
- MOS unknown blocks executable approval.
- SIGNAL_MODE may be approved only as advisory evidence.
- BLOCKER_EVIDENCE may be approved only as blocker evidence.
