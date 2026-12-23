"""Price one scored task by hand: each token count times its rate, added up."""
import json, sys
from evaluate import PRICES, token_counts

model, number = sys.argv[1], int(sys.argv[2])
row = json.load(open("results-" + model + ".json"))[number - 1]
p = PRICES[model]
rates = {"uncached input": p["input"], "cached input": p["cached"], "cache writes": p["cache_write"], "output": p["output"]}
print("%s, task %d (%s), USD per 1M tokens" % (model, number, row["task"]))
total = 0.0
for kind, tokens in token_counts(row["usage"]).items():
    charge = tokens * (rates[kind] or 0) / 1_000_000
    total += charge
    print("  %-15s %6d tokens x %6.3f = $%.6f" % (kind, tokens, rates[kind] or 0, charge))
reasoning = (row["usage"].get("completion_tokens_details") or {}).get("reasoning_tokens")
print("  output includes %s reasoning tokens" % reasoning)
print("by hand  $%.6f" % total)
print("script   $%.6f" % row["cost_usd"])
