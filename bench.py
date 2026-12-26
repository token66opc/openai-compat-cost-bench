#!/usr/bin/env python3
"""Benchmark latency, token usage and estimated cost across OpenAI-compatible endpoints.

Usage:
  cp .env.example .env   # fill in your endpoint(s)
  python bench.py --prompt "Summarize this in one sentence: ..." --runs 3
"""
import argparse, json, os, statistics, time, urllib.request, urllib.error

def load_env(path=".env"):
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

def call(base_url, api_key, model, prompt, timeout=120):
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    start = time.time()
    for attempt in range(4):  # 429 / transient errors: exponential backoff 1s, 2s, 4s
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read())
            return time.time() - start, data.get("usage", {}), data["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='ignore')[:300]}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default="Introduce yourself in one sentence.")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--input-price", type=float, default=0, help="price per 1M input tokens")
    ap.add_argument("--output-price", type=float, default=0, help="price per 1M output tokens")
    args = ap.parse_args()
    load_env()
    base_url = os.environ.get("OPENAI_BASE_URL") or os.environ["BASE_URL"]; api_key = os.environ.get("OPENAI_API_KEY") or os.environ["API_KEY"]; model = os.environ["MODEL"]
    latencies, in_tok, out_tok = [], 0, 0
    for i in range(args.runs):
        latency, usage, text = call(base_url, api_key, model, args.prompt)
        latencies.append(latency)
        in_tok += usage.get("prompt_tokens", 0); out_tok += usage.get("completion_tokens", 0)
        print(f"run {i+1}: {latency:.2f}s  in={usage.get('prompt_tokens')} out={usage.get('completion_tokens')}")
    cost = in_tok / 1e6 * args.input_price + out_tok / 1e6 * args.output_price
    print(f"\nmodel={model} runs={args.runs} avg_latency={statistics.mean(latencies):.2f}s "
          f"input_tokens={in_tok} output_tokens={out_tok} estimated_cost={cost:.6f}")

if __name__ == "__main__":
    main()
