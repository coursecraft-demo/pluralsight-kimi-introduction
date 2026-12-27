"""Price one scored task using its reported counts and the published rates."""
import json
from pathlib import Path
import sys
from evaluate import PRICES

model, number = sys.argv[1], int(sys.argv[2])
row = json.loads(Path(f"results-{model}.json").read_text())[number - 1]
print(f"{model}, task {number} ({row['task']}), USD per 1M tokens")
rates = PRICES[model]
print("Published prices:")
for kind, rate in rates.items():
    print(f"  {kind:<22} ${rate:.3f}")
counts = row["counts"]
if counts is None:
    raise SystemExit("Task cost unavailable: reported usage cannot be priced.")
print("Charges:")
total = 0.0
for kind, tokens in counts.items():
    charge = tokens * rates[kind] / 1_000_000
    total += charge
    print(f"  {kind:<22} {tokens:5} tokens x ${rates[kind]:.3f} = ${charge:.6f}")
details = row["usage"].get("prompt_tokens_details") or {}
if details.get("cached_tokens") is None and row["usage"].get("cached_tokens") is None:
    print("  Cache read count not reported, no read charge")
reasoning = (row["usage"].get("completion_tokens_details") or {}).get("reasoning_tokens")
if reasoning is not None:
    print(f"  Output includes {reasoning} reasoning tokens")
print(f"By hand  ${total:.6f}")
print(f"Script   ${row['cost_usd']:.6f}")
