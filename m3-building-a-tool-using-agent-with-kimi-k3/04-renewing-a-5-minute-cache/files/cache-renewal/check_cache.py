QUESTION = "Name one function defined in these files."

def build_request(source_files, question):
    return {
        "model": "kimi-k3",
        "messages": [
            {"role": "system", "content": source_files},
            {"role": "user", "content": question},
        ],
        "reasoning_effort": "low",
        "max_tokens": 300,
    }


import datetime
import json
import os
import time
import urllib.request
from pathlib import Path

API = "https://api.moonshot.ai/v1/chat/completions"
SRC = Path(__file__).resolve().parent / "requests" / "src"
CHAR_LIMIT = 80_000


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def format_elapsed(seconds):
    whole = int(round(seconds))
    return f"{seconds:.1f}s ({whole // 60}:{whole % 60:02d})"


def pack():
    parts, total = [], 0
    for path in sorted(SRC.rglob("*.py"), key=lambda p: p.as_posix()):
        if total >= CHAR_LIMIT:
            break
        rel = "src/" + path.relative_to(SRC).as_posix()
        text = f"=== {rel} ===\n" + path.read_bytes().decode("utf-8", "replace")
        parts.append(text)
        total += len(text)
    header = (
        f"Cache lifetime check started {utc_now()}. "
        "The source files of a library follow, one per section.\n\n"
    )
    return len(parts), header + "\n\n".join(parts)


def send_call(label, body, t0):
    req = urllib.request.Request(
        API,
        data=json.dumps(body).encode(),
        method="POST",
        headers={
            "Authorization": "Bearer " + os.environ["KIMI_API_KEY"],
            "Content-Type": "application/json",
        },
    )
    elapsed = time.monotonic() - t0
    print(f"{label}  sent {utc_now()}  elapsed {format_elapsed(elapsed)}", flush=True)
    with urllib.request.urlopen(req, timeout=120) as reply:
        headers = reply.headers
        usage = json.load(reply).get("usage", {})
    details = usage.get("prompt_tokens_details") or {}
    cached = details.get("cached_tokens") or 0
    written = details.get("cache_write_tokens") or 0
    write_5m = int(headers.get("Msh-Usage-Cache-Write-Tokens-5m") or 0)
    write_1h = int(headers.get("Msh-Usage-Cache-Write-Tokens-1h") or 0)
    print(
        f"  prompt_tokens: {usage['prompt_tokens']:,}  "
        f"cached_tokens: {cached:,}  "
        f"cache_write_tokens: {written:,}",
        flush=True,
    )
    print(
        f"  Msh-Usage-Cache-Write-Tokens-5m: {write_5m:,}  "
        f"Msh-Usage-Cache-Write-Tokens-1h: {write_1h:,}\n",
        flush=True,
    )


def wait_until(t0, seconds):
    time.sleep(max(0.0, t0 + seconds - time.monotonic()))


def main():
    count, source_files = pack()
    body = build_request(source_files, QUESTION)
    print(f"files packed: {count}  chars: {len(source_files):,}\n", flush=True)
    t0 = time.monotonic()
    send_call("Call 1", body, t0)
    wait_until(t0, 210)
    send_call("Call 2", body, t0)
    wait_until(t0, 420)
    send_call("Call 3", body, t0)


if __name__ == "__main__":
    main()
