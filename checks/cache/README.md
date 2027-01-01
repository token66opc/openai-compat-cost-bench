# checks/cache — Cache hit rate is 0

## Self-check

Log `usage.cached_tokens / prompt_tokens` per call. If the hit rate stays at (or near) 0 across repeated calls with the same prefix, the prefix is probably not stable.

## Common causes

- A dynamic timestamp in the system prompt
- Reordered messages
- Changing tool definitions
- Per-request random IDs in the prefix

## Fix

Stable prefix first, dynamic content last. Keep system prompt, tool definitions, and other reusable context byte-for-byte identical, and put timestamps, request IDs, and user-specific content after them.

Then re-run the same workload and confirm `cached_tokens` rises before scaling up. Pricing for cached tokens is subject to your provider console.
