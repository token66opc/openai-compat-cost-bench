# checks/agent-loop — Agent loop cost

## Self-check

Count steps and repeated tool calls per task. Log step number, tool name, arguments hash, and token usage for every iteration; a rising step count with the same tool calls is the usual cost leak.

## Fix

- Cap `max_steps` so a stuck loop cannot run (and bill) forever.
- Deduplicate repeated tool calls with identical arguments.
- Break on no-progress: stop when consecutive steps add no new information or state change.

Re-run the same task and compare steps, tool calls, and total tokens before/after.
