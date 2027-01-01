# checks/rag — RAG topK cost

## Self-check

Measure the average chunk size in tokens, then price each extra retrieved chunk:

```
cost per +1 topK = average chunk tokens × input price (per token)
```

Multiply by requests per day/month to see what raising topK actually costs. Compare answer quality at topK and topK+1 on the same questions — if quality does not improve, the extra chunk is pure cost.

## Fix

Use the smallest topK that holds quality, trim or re-rank chunks before sending, and drop duplicated passages. Confirm the input price in your provider console.
