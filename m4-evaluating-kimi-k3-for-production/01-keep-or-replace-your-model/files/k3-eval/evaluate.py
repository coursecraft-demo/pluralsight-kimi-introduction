"""Score the same SDK tasks against two deployed models."""
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import subprocess
import sys
import time
import urllib.request

CURRENT, CANDIDATE = "gpt-5.4-mini", "kimi-k3"
READ = "cached input"
WRITE_5M = "5-minute cache writes"
WRITE_1H = "1-hour cache writes"
PRICES = {
    CANDIDATE: {"uncached input": 3.00, READ: 0.30, WRITE_5M: 3.00,
                WRITE_1H: 6.00, "output": 15.00},
    CURRENT: {"uncached input": 0.75, READ: 0.075, "output": 4.50},
}
CASE = {
    "retry-after": "Common: Retry-After seconds or HTTP date; no negative wait",
    "webhook-signature": "Harder: verify a webhook signature; reject tampered bodies and bad headers",
    "paginate": "Common: page through list results; stop when the cursor is empty",
    "backoff": "Known failure: start at 0.5 s, double, cap at 8 s",
}


def read_tasks():
    return [json.loads(line) for line in Path("tasks.jsonl").read_text().splitlines() if line.strip()]


def add_task():
    tasks = read_tasks()
    pending = Path("new-task.json").read_text()
    new_task = json.loads(pending)
    if any(task["id"] == new_task["id"] for task in tasks):
        raise SystemExit("Retry-delay request is already in the set")
    for task in tasks:
        print(CASE[task["id"]])
    with Path("tasks.jsonl").open("a") as handle:
        handle.write(pending)
    print("Added fourth request:", CASE[new_task["id"]])
    print("Check on the appended request:")
    print(new_task["check"].rstrip())


def endpoint(model):
    if model == CANDIDATE:
        return ("https://api.moonshot.ai/v1/chat/completions",
                {"Authorization": "Bearer " + os.environ["MOONSHOT_API_KEY"]})
    base = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
    return (base + "/openai/deployments/" + model + "/chat/completions?api-version=2025-04-01-preview",
            {"api-key": os.environ["AZURE_OPENAI_API_KEY"]})


def cache_usage(model, usage, tiers):
    details = usage.get("prompt_tokens_details") or {}
    reads = details.get("cached_tokens", usage.get("cached_tokens"))
    writes = details.get("cache_write_tokens")
    if model == CURRENT:
        return reads, writes, None
    if writes and None not in tiers and sum(tiers) == writes:
        return reads, writes, tiers
    return reads, writes, (0, 0) if writes == 0 else None


def token_counts(model, usage, cached):
    if not usage or "prompt_tokens" not in usage or "completion_tokens" not in usage:
        return None
    reads, writes, tiers = cached
    if model == CANDIDATE and tiers is None:
        return None
    uncached = usage["prompt_tokens"] - (reads or 0) - (writes or 0)
    counts = {"uncached input": uncached, READ: reads or 0}
    if model == CANDIDATE:
        counts.update({WRITE_5M: tiers[0], WRITE_1H: tiers[1]})
    counts["output"] = usage["completion_tokens"]
    return counts


def passes(answer, check):
    block = re.search(r"```(?:python)?\n(.*?)```", answer, re.S)
    if not block:
        return False
    try:
        result = subprocess.run([sys.executable, "-I", "-c", block.group(1) + "\n" + check],
                                env={"PATH": os.defpath}, capture_output=True, timeout=20)
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        return False


def ask(model, effort, opening, request):
    url, headers = endpoint(model)
    body = {"model": model, "reasoning_effort": effort, "stream": True,
            "stream_options": {"include_usage": True},
            "messages": [{"role": "system", "content": opening}, {"role": "user", "content": request}]}
    req = urllib.request.Request(url, json.dumps(body).encode(),
                                 dict(headers, **{"Content-Type": "application/json"}))
    first = last = None
    fragments = []
    usage = {}
    start = time.monotonic()
    with urllib.request.urlopen(req, timeout=180) as resp:
        tiers = tuple(
            int(value) if value is not None and value.isdecimal() else None
            for value in (resp.headers.get("Msh-Usage-Cache-Write-Tokens-5m"),
                          resp.headers.get("Msh-Usage-Cache-Write-Tokens-1h"))
        )
        for raw in resp:
            received = time.monotonic() - start
            line = raw.decode().strip()
            if not line.startswith("data:") or line == "data: [DONE]":
                continue
            chunk = json.loads(line[5:])
            choices = chunk.get("choices") or []
            usage = chunk.get("usage") or (choices and choices[0].get("usage")) or usage
            text = choices and (choices[0].get("delta") or {}).get("content")
            if isinstance(text, str):
                fragments.append(text)
                if text.strip():
                    if first is None:
                        first = received
                    last = received
    return "".join(fragments), first, last, usage, tiers, time.monotonic() - start


def summary(rows):
    waits = [r["first_text_s"] for r in rows if r["first_text_s"] is not None]
    costs = [r["cost_usd"] for r in rows if r["cost_usd"] is not None]
    median = statistics.median(waits) if waits else None
    average = statistics.mean(costs) if len(costs) == len(rows) else None
    return sum(r["passed"] for r in rows), len(rows), len(waits), median, average


def fmt(value, pattern, missing):
    return missing if value is None else pattern.format(value)


def score(model, effort):
    opening = Path("opening.txt").read_text()
    tasks = read_tasks()
    provider = "Kimi API Platform" if model == CANDIDATE else "Microsoft Foundry"
    print(f"{model} at {effort} effort on {provider}, {len(tasks)} tasks", flush=True)
    print(opening.splitlines()[0])
    print("Shared opening: one Python block + Globomantics Python SDK reference v4.2")
    prompt_id = hashlib.sha256(opening.encode()).hexdigest()[:12]
    print(f"Opening text fingerprint: {prompt_id}")
    print(f"{'task':<19} {'check':<5} {'first text':>10} {'last text':>10} "
          f"{'cache read':>11} {'cache write':>11} {'cost':>12}", flush=True)
    rows = []
    for task in tasks:
        answer, first, last, usage, tiers, closed = ask(model, effort, opening, task["request"])
        cached = cache_usage(model, usage, tiers)
        counts = token_counts(model, usage, cached)
        cost = (sum(n * PRICES[model][key] for key, n in counts.items()) / 1_000_000
                if counts is not None else None)
        row = {"task": task["id"], "passed": first is not None and passes(answer, task["check"]),
               "first_text_s": first, "last_text_s": last, "stream_closed_s": closed,
               "usage": usage, "write_tier_headers": tiers, "counts": counts, "cost_usd": cost,
               "opening_fingerprint": prompt_id}
        rows.append(row)
        print(f"{row['task']:<19} {'pass' if row['passed'] else 'FAIL':<5} "
              f"{fmt(first, '{:.1f} s', 'no answer'):>10} {fmt(last, '{:.1f} s', 'no answer'):>10} "
              f"{fmt(cached[0], '{}', 'n/r'):>11} {fmt(cached[1], '{}', 'n/r'):>11} "
              f"{fmt(cost, '${:.6f}', 'unavailable'):>12}", flush=True)
    print("Cache counts are tokens. n/r = not reported.")
    Path(f"results-{model}.json").write_text(json.dumps(rows, indent=1))
    passed, total, timed, median, average = summary(rows)
    print(f"{passed}/{total} passed, {timed}/{total} timed, "
          f"median first text {fmt(median, '{:.1f} s', 'unavailable')}, "
          f"avg cost {fmt(average, '${:.6f}', 'unavailable')}")


def compare():
    results = {}
    for model in (CANDIDATE, CURRENT):
        rows = json.loads(Path(f"results-{model}.json").read_text())
        results[model] = summary(rows)
    print(f"{'model':<16} {'passes':>7} {'timed':>7} {'median first text':>20} {'avg cost/task':>16}")
    for model, (passed, total, timed, median, average) in results.items():
        print(f"{model:<16} {f'{passed}/{total}':>7} {f'{timed}/{total}':>7} "
              f"{fmt(median, '{:.1f} s', 'unavailable'):>20} "
              f"{fmt(average, '${:.6f}', 'unavailable'):>16}")
    kp, kn, kt, km, kc = results[CANDIDATE]
    cp, cn, ct, cm, cc = results[CURRENT]
    tests = [("passes", kp >= cp),
             ("median first text", kt == kn and ct == cn and km is not None and cm is not None and km <= cm),
             ("average cost per task", kc is not None and cc is not None and kc < cc)]
    print("\nTeam rule set before scoring: switch if K3 ties or beats passes,")
    print("ties or shortens median first-text wait, and lowers average cost per task.")
    for label, passes_rule in tests:
        print(f"  {label:<24} {'meets the rule' if passes_rule else 'misses the rule'}")
    decision = "switch to " + CANDIDATE if all(ok for _, ok in tests) else "keep " + CURRENT
    print("Decision for this run: " + decision)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["add"]:
        add_task()
    elif args == ["compare"]:
        compare()
    else:
        score(*args)
