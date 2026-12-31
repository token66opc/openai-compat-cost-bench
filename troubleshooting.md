# Troubleshooting

Quick checks for OpenAI-compatible endpoints. Work top to bottom; change one thing at a time.

| Symptom | Likely cause | Check |
|---|---|---|
| 401 Unauthorized | Key missing, mistyped, or not loaded | Re-copy the key with no spaces or line breaks; confirm the process actually reads the environment variable |
| 404 on chat completions | Base URL wrong | Base URL should end with /v1 exactly once; the full path is /v1/chat/completions |
| 403 Forbidden | Balance, key permission, or model name | Check balance and that the model ID matches your provider console exactly; gateways often use mapped IDs |
| 429 Too Many Requests | Rate or concurrency limit, or quota exhausted | Read the error body: transient limits recover with backoff and lower concurrency; quota exhaustion does not recover by retrying |
| Stream dies before first token | Idle timeout or proxy buffering | Test with stream=false first; then check proxy read timeout and buffering settings |
| Cost higher than expected | Retries, long context, or cache accounting | Log request_id, model ID and usage per call; count retry attempts; reconcile against the provider console |

## Minimal test

Run one small non-streaming request before debugging your full tool. If the minimal request fails, the problem is key, base URL, model name or balance — not your application. If it succeeds, add streaming, tools and concurrency back one at a time.

## Estimate monthly cost

1. Run bench.py with one real prompt and note input/output tokens.
2. Multiply by your provider's per-1M-token prices.
3. Multiply by runs per month.
4. Compare with a monthly subscription fee before committing.

Actual billing, model names and prices follow your provider console at the time.
