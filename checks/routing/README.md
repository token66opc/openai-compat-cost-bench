# checks/routing — Model routing

## Self-check

What share of requests really need the large model? Log the model used, task type, tokens, and outcome per request; if easy classification, extraction, or formatting work runs on the large model, routing is the leak.

## Fix

Classify with a small model first, and generate with the large model only when needed (hard reasoning, low classifier confidence, or failed validation). Keep the fallback explicit and measure quality on the same set before/after.

Model availability and pricing are subject to your provider console — use the exact model IDs shown there.
