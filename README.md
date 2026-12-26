# openai-compat-cost-bench

Lightweight Python tool to benchmark latency, token usage, and cost across OpenAI-compatible LLM endpoints (DeepSeek / GLM / Kimi) with 429 retry handling.

No dependencies — Python 3 standard library only.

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

## License

MIT
