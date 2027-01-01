# checks/retry — Retry cost

## Self-check

Count retries per `request_id`. If one logical request is retried by the SDK, your code, and a proxy at the same time, attempts multiply and so does cost.

## Fix

- One retry owner: pick a single layer to retry and disable retries elsewhere.
- Backoff + jitter + budget: exponential backoff with jitter, capped by a total retry/time budget.
- Never replay after streaming: once bytes have been sent, a blind replay is unsafe; surface the partial result or restart explicitly.

Distinguish transient rate limits from quota exhaustion — retrying the latter only burns time. Log `request_id`, attempt number, and status for every try.
