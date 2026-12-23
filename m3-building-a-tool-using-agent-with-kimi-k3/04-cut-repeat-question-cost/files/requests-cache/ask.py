def build_request(repository, question):
    return {
        "model": "kimi-k3",
        "messages": [
            {"role": "system", "content": repository},
            {"role": "user", "content": question},
        ],
        "prompt_cache_options": {"mode": "implicit", "ttl": "5m"},
    }


import json, os, sys, time, urllib.request
from pathlib import Path

API = "https://api.moonshot.ai/v1"
WINDOW = 1048576
REPO = Path(__file__).resolve().parent / "requests"
KINDS = (".py", ".md", ".rst", ".toml", ".cfg", ".txt", ".ini", ".yml", ".yaml")
INTRO = ("You are a build-triage assistant. The whole repository follows, "
         "one file per section, each under its path.\n\n")


def pack():
    files = sorted((p.relative_to(REPO).as_posix(), p) for p in REPO.rglob("*")
                   if p.is_file() and not p.is_symlink() and p.name.endswith(KINDS))
    parts = [f"=== {name} ===\n" + p.read_bytes().decode("utf-8", "replace") for name, p in files]
    return len(files), INTRO + "\n\n".join(parts)


def post(path, body):
    call = urllib.request.Request(API + path, data=json.dumps(body).encode(), headers={
        "Authorization": "Bearer " + os.environ["KIMI_API_KEY"], "Content-Type": "application/json"})
    with urllib.request.urlopen(call, timeout=600) as reply:
        return json.load(reply), reply.headers


args = sys.argv[1:]
question = args[-1]
count, repository = pack()
if "--time-first" in args:
    line = "Current time: " + time.strftime("%Y-%m-%d %H:%M:%S")
    repository = line + "\n" + repository
    print(f"\nline ahead of the repository: {line}")
request = build_request(repository, question)
request["reasoning_effort"] = "low"

if "--count" in args:
    reply, _ = post("/tokenizers/estimate-token-count",
                    {"model": request["model"], "messages": request["messages"]})
    total = reply["data"]["total_tokens"]
    print(f"\nfiles packed: {count}")
    print(f"total_tokens: {total:,}")
    print(f"K3's context window: {WINDOW:,}\n")
else:
    reply, headers = post("/chat/completions", request)
    usage = reply["usage"]
    details = usage.get("prompt_tokens_details") or {}
    print("\n" + reply["choices"][0]["message"]["content"].strip() + "\n")
    print(f"prompt_tokens: {usage['prompt_tokens']:,}")
    print(f"completion_tokens: {usage['completion_tokens']:,}")
    print(f"cached_tokens: {details.get('cached_tokens') or 0:,}")
    print(f"cache_write_tokens: {details.get('cache_write_tokens') or 0:,}")
    print(f"Msh-Usage-Cache-Write-Tokens-1h: {int(headers.get('Msh-Usage-Cache-Write-Tokens-1h') or 0):,}\n")
