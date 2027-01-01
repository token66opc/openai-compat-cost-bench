# openai-compat-cost-bench

Lightweight Python tool to benchmark latency, token usage, and cost across OpenAI-compatible LLM endpoints (DeepSeek / GLM / Kimi) with 429 retry handling.

No dependencies — Python 3 standard library only.

## What this checks

Before you scale an OpenAI-compatible workload, check what it really costs: latency, `usage` tokens, cache hits, agent-loop steps, context growth, retries, RAG topK, and model routing. Run your real prompt, read the returned usage, and fix the biggest leak first — see the `checks/` guides below.

```python
from openai import OpenAI
client = OpenAI(base_url="https://66opc.com/v1", api_key="sk-...")
resp = client.chat.completions.create(model="<model-id-from-console>", messages=[{"role": "user", "content": "hi"}])
print(resp.usage)  # prompt_tokens / completion_tokens / cached_tokens
# then: python3 bench.py --runs 3 --input-price <p> --output-price <p>
```

## Models & availability

Any OpenAI-compatible gateway works; this tool was tested against DeepSeek / GLM / Kimi models through a compatible gateway. Model IDs, availability, and mapped/aliased names vary by provider — use the exact model ID shown in your provider console.

## Pricing

Pricing is subject to the provider console at the time of use. Prices here are inputs you supply per 1M tokens (`--input-price` / `--output-price`); always confirm current input, output, and cached-token prices in the console before estimating cost.

> Disclosure: the sign-up link https://66opc.com/sign-up?aff=MP1y contains the author's affiliate parameter; it does not affect your cost. Start with a small test.

## Checks (Day 1–7)

| Day | Check | What to measure / fix |
| --- | --- | --- |
| Day 1 | [checks/cache](checks/cache/README.md) | Cache hit rate is 0 — log `usage.cached_tokens / prompt_tokens`; stable prefix first, dynamic content last |
| Day 2 | [checks/agent-loop](checks/agent-loop/README.md) | Count steps and repeated tool calls; cap `max_steps`, deduplicate, break on no-progress |
| Day 3 | [checks/context](checks/context/README.md) | `prompt_tokens` growth per step; truncate or summarize |
| Day 4 | [checks/retry](checks/retry/README.md) | Retries per `request_id`; one retry owner, backoff + jitter + budget, never replay after streaming |
| Day 5 | [checks/rag](checks/rag/README.md) | Cost per +1 topK = average chunk tokens × input price |
| Day 6 | [checks/routing](checks/routing/README.md) | Classify with a small model; generate with a large model only when needed |
| Day 7 | Run `bench.py` | Re-run your real prompt, reconcile `request_id` and usage against the console, compare cost before/after |

## Step 1: Get an API key

Any OpenAI-compatible gateway works. If you don't have one yet and want to test DeepSeek / GLM / Kimi models right away, you can register at the compatible gateway used for testing this tool (https://66opc.com/sign-up?aff=MP1y) and set `OPENAI_BASE_URL=https://66opc.com/v1`.

## Quick start

```bash
cp .env.example .env   # fill in OPENAI_BASE_URL, OPENAI_API_KEY, MODEL
set -a && source .env && set +a   # bench.py also has a built-in .env parser
python3 bench.py --runs 3 --input-price 1 --output-price 2
```

Prices are per 1M tokens, in whatever currency your provider bills. The script prints per-run latency and token usage, then average latency and estimated total cost.

## Files

```
bench.py       # benchmark script (standard library only)
.env.example   # example configuration, copy to .env
README.md
checks/        # Day 1-6 cost self-check guides (cache, agent-loop, context, retry, rag, routing)
LICENSE        # MIT
```

> Never commit your real `.env` or API key (`sk-...`) to git. `.env` is listed in `.gitignore`.

## Why

Headline prices don't tell you what a workload actually costs. Run your real prompt a few times, read the actual `usage` numbers, and estimate:

```
cost ≈ (input_tokens / 1e6) × input_price + (output_tokens / 1e6) × output_price
```

Switching models or providers is just a `.env` change, so you can A/B test cost, latency and quality without touching code.

## Common errors

- **401** — check the key for stray spaces/line breaks; make sure the base URL ends with `/v1` exactly once.
- **403** — check balance, key permissions, and that the model name matches your provider console exactly (gateways often use mapped/aliased model IDs).
- **429** — rate/concurrency limit. This tool retries with exponential backoff (1s, 2s, 4s); for batch jobs, also lower concurrency and chunk the work.

## Notes

Start with small runs to verify quality, latency and billing before scaling up.

Disclosure: The gateway link above contains the author's affiliate parameter (it does not affect your cost). Start with a small test; actual billing and model names follow the provider console.

## Pay-as-you-go API vs monthly subscription

A monthly chat subscription and a pay-as-you-go API solve different problems. A subscription is for interactive use in the vendor's own app. An API is for scripts, batch jobs, and tools that accept an OpenAI-compatible base URL — you pay only for the tokens you actually send and receive.

Quick check before you commit to either:
1. Estimate one real task: input tokens + output tokens.
2. Multiply by your provider's per-1M-token prices (see the cost formula above).
3. Multiply by how many times you run it per month.
4. Compare that number with a monthly subscription fee. If the API estimate is well below it and your tool supports a custom base URL, pay-as-you-go is usually the cheaper route; if you mostly chat interactively all day, a subscription can still win.

Run bench.py with your real prompt first — measured usage beats headline prices. Actual billing, model names and prices follow your provider console at the time.

## License

MIT


## Production pitfalls

### 429: rate limit vs quota exhaustion

Not every 429 should be retried. Transient rate limits recover with exponential backoff, jitter, and a total retry budget; quota exhaustion does not, and retrying it only burns time. Keep retry and failover as separate layers, and never replay a streaming request after bytes have already been sent — the partial output makes a blind retry unsafe. Background: [429-survival-kit](https://raw.githubusercontent.com/api429/429-survival-kit/main/README.md), [OBEY-api-gateway](https://github.com/fdanobey/OBEY-api-gateway).

### TTFT and idle disconnects

Long time-to-first-token means a long stretch with no bytes on the wire, which proxies may cut as an idle connection. Short upstream idle timeouts similarly break long-context or cold-start requests. When a stream dies before the first token, check idle timeout settings on every hop before blaming the model. Background: [litellm#34819](https://github.com/BerriAI/litellm/issues/34819), [gpustack#4725](https://github.com/gpustack/gpustack/issues/4725).

### Reconcile by request_id and model ID

Gateway billing can drift from what was actually served: silent downgrades, cache-billing differences, and usage statistics that do not match the model that answered have all been reported. Log the `request_id` and the exact model ID returned for every call, and reconcile your own token counts against the provider console instead of trusting either side alone. Background: [GateScope (arXiv:2604.21083)](https://arxiv.org/html/2604.21083v1), [openai/codex#70670](https://github.com/openai/codex/issues/70670).

---

Disclosure: the maintainer may earn a referral commission if you sign up through https://66opc.com/sign-up?aff=MP1y
