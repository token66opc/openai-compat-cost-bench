# checks/context — Context growth

## Self-check

Track `prompt_tokens` growth per step. If every step re-sends an ever-growing history, tool output, or retrieved context, input cost grows even when the actual task does not.

## Fix

- Truncate: drop stale turns, verbose tool output, and duplicated context; keep only what the next step needs.
- Summarize: replace long history with a short summary, keeping decisions, IDs, and open questions.

Re-run the same task and compare `prompt_tokens` per step and total cost before/after.
