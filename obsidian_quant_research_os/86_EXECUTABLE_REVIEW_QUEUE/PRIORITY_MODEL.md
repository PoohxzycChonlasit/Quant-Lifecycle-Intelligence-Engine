# Executable Review Queue Priority Model

Priority order:

CRITICAL > HIGH > MEDIUM > LOW.

Default queue pressure:

- BLOCKER items rank highest when they could prevent false executable approval.
- PATH_JOIN and MOS blockers rank HIGH when executable truth cannot be established.
- DUST items rank MEDIUM unless they imply false approval risk.
- FRONTIER items rank MEDIUM or LOW unless they become unlocks.
- UNLOCK items are advisory progress only and never approve execution.
