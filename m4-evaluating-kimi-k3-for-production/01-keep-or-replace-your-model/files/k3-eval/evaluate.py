"""Score the evaluation set on one model, or compare two scored models.

python3 evaluate.py <model> <effort>   send every request in tasks.jsonl to the model
python3 evaluate.py compare            apply the team's rule to the two saved results
"""
import json, os, re, statistics, subprocess, sys, time, urllib.request

CURRENT, CANDIDATE = "gpt-5.4-mini", "kimi-k3"

# USD per 1M tokens, from each provider's published price list.
# Moonshot bills writing a prompt prefix to its cache; Azure lists no cache-write price.
PRICES = {
    "kimi-k3": {"input": 3.00, "cached": 0.30, "cache_write": 3.00, "output": 15.00},
    "gpt-5.4-mini": {"input": 0.75, "cached": 0.075, "cache_write": None, "output": 4.50},
}


def endpoint(model):
    if model == "kimi-k3":
        return ("https://api.moonshot.ai/v1/chat/completions",
                {"Authorization": "Bearer " + os.environ["MOONSHOT_API_KEY"]})
    base = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
    return (base + "/openai/deployments/" + model + "/chat/completions?api-version=2025-04-01-preview",
            {"api-key": os.environ["AZURE_OPENAI_API_KEY"]})


def token_counts(usage):
    """Split the prompt into uncached input, cache reads and cache writes."""
    details = usage.get("prompt_tokens_details") or {}
    cached = details.get("cached_tokens") or 0
    written = details.get("cache_write_tokens") or 0
    return {"uncached input": usage["prompt_tokens"] - cached - written, "cached input": cached,
            "cache writes": written, "output": usage["completion_tokens"]}


def cost(model, usage):
    p = PRICES[model]
    rates = {"uncached input": p["input"], "cached input": p["cached"],
             "cache writes": p["cache_write"], "output": p["output"]}
    total = 0.0
    for kind, tokens in token_counts(usage).items():
        if tokens and rates[kind] is None:
            raise SystemExit(model + " reported " + kind + " with no published price")
        total += tokens * (rates[kind] or 0)
    return total / 1_000_000


def passes(answer, check):
    m = re.search(r"```(?:python)?\n(.*?)```", answer, re.S)
    if not m:
        return False
    try:
        return subprocess.run([sys.executable, "-c", m.group(1) + "\n" + check],
                              capture_output=True, timeout=20).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def ask(model, effort, opening, request):
    url, headers = endpoint(model)
    body = {"model": model, "reasoning_effort": effort, "stream": True,
            "stream_options": {"include_usage": True},
            "messages": [{"role": "system", "content": opening}, {"role": "user", "content": request}]}
    headers = dict(headers, **{"Content-Type": "application/json"})
    req = urllib.request.Request(url, json.dumps(body).encode(), headers)
    start, first, answer, usage = time.monotonic(), None, "", None
    with urllib.request.urlopen(req, timeout=300) as resp:
        for raw in resp:
            line = raw.decode().strip()
            if not line.startswith("data:") or line == "data: [DONE]":
                continue
            chunk = json.loads(line[5:])
            choices = chunk.get("choices") or []
            usage = chunk.get("usage") or (choices and choices[0].get("usage")) or usage
            text = choices and (choices[0].get("delta") or {}).get("content")
            if text:
                first = first or time.monotonic() - start
                answer += text
    return answer, first, time.monotonic() - start, usage


def summary(model, rows):
    passed = sum(r["passed"] for r in rows)
    median = statistics.median(r["first_text_s"] for r in rows)
    average = sum(r["cost_usd"] for r in rows) / len(rows)
    return passed, len(rows), median, average


def score(model, effort):
    opening = open("opening.txt").read()
    tasks = [json.loads(line) for line in open("tasks.jsonl") if line.strip()]
    print(model + " at " + effort + " effort, " + str(len(tasks)) + " tasks")
    print("%-19s %-6s %18s %16s %12s" % ("task", "check", "first answer text", "complete answer", "cost"))
    rows = []
    for task in tasks:
        answer, first, total, usage = ask(model, effort, opening, task["request"])
        row = {"task": task["id"], "passed": passes(answer, task["check"]),
               "first_text_s": round(first or total, 1), "complete_s": round(total, 1),
               "usage": usage, "cost_usd": cost(model, usage)}
        rows.append(row)
        print("%-19s %-6s %16.1f s %14.1f s %12s" % (row["task"], "pass" if row["passed"] else "FAIL",
              row["first_text_s"], row["complete_s"], "$%.6f" % row["cost_usd"]), flush=True)
    json.dump(rows, open("results-" + model + ".json", "w"), indent=1)
    print("%s: %d/%d passed, median wait for first answer text %.1f s, average cost per task $%.6f"
          % ((model,) + summary(model, rows)))


def compare():
    results = {m: summary(m, json.load(open("results-" + m + ".json"))) for m in (CANDIDATE, CURRENT)}
    print("%-14s %7s %34s %22s" % ("model", "passed", "median wait for first answer text", "average cost per task"))
    for m, (passed, total, median, average) in results.items():
        print("%-14s %7s %32.1f s %22s" % (m, "%d/%d" % (passed, total), median, "$%.6f" % average))
    (kp, _, km, kc), (cp, _, cm, cc) = results[CANDIDATE], results[CURRENT]
    tests = [("passes", kp >= cp), ("median wait for first answer text", km <= cm), ("average cost per task", kc < cc)]
    print()
    print("Team rule, set before scoring: %s replaces %s only if it ties or beats its passes," % (CANDIDATE, CURRENT))
    print("matches or shortens the median wait for first answer text, and lowers the average cost per task.")
    for name, ok in tests:
        print("  %-36s %s" % (name, "meets the rule" if ok else "misses the rule"))
    winner = CANDIDATE if all(ok for _, ok in tests) else CURRENT
    print("Decision for this run: " + ("switch to " if winner == CANDIDATE else "keep ") + winner)


if __name__ == "__main__":
    if sys.argv[1:] == ["compare"]:
        compare()
    else:
        score(sys.argv[1], sys.argv[2])
