# Executable Dashboard Summary Model

Dashboard fields:

- `review_queue_count`
- `gate_status`
- `blocker_count`
- `unlock_state`
- `top_blocker`
- `top_unlock_requirement`
- `executable_truth_state`

`executable_truth_state` remains `LOCKED` while any approval gate, blocker, or unlock tracker state is locked.

