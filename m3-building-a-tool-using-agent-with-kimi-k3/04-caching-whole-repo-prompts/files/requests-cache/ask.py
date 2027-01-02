def build_request(repository, question):
    return {
        "model": "kimi-k3",
        "messages": [
            {"role": "system", "content": repository},
            {"role": "user", "content": question},
        ],
    }


import json, os, sys, textwrap, time, urllib.request
from pathlib import Path

API = "https://api.moonshot.ai/v1"
WINDOW = 1048576
REPLY_ESTIMATE = 2000
KINDS = (".py", ".md", ".rst", ".toml", ".cfg", ".txt", ".ini", ".yml", ".yaml")
INTRO = ("You are a build-triage assistant. Answer in at most three plain lines "
         "with no code blocks. The whole repository follows, "
         "one file per section, each under its path.\n\n")


def pack(repo):
    files = sorted((p.relative_to(repo).as_posix(), p) for p in repo.rglob("*")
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
count, repository = pack(Path(args[args.index("--repo") + 1]))
if "--time-first" in args:
    line = "Current time: " + time.strftime("%Y-%m-%d %H:%M:%S")
    repository = line + "\n" + repository
    print(f"line ahead of the repository: {line}\n")
request = build_request(repository, question)
request["reasoning_effort"] = "low"

if "--count" in args:
    reply, _ = post("/tokenizers/estimate-token-count",
                    {"model": request["model"], "messages": request["messages"]})
    total = reply["data"]["total_tokens"]
    print(f"files packed: {count}")
    print(f"total_tokens: {total:,}")
    print(f"with {REPLY_ESTIMATE:,} for thinking and an answer: {total + REPLY_ESTIMATE:,}")
    print(f"K3's context window: {WINDOW:,}")
else:
    reply, _ = post("/chat/completions", request)
    usage = reply["usage"]
    details = usage.get("prompt_tokens_details") or {}
    for text in reply["choices"][0]["message"]["content"].strip().splitlines():
        print(textwrap.fill(text, 94, break_long_words=False, break_on_hyphens=False))
    print(f"\nprompt_tokens: {usage['prompt_tokens']:,}   "
          f"completion_tokens: {usage['completion_tokens']:,} (thinking + answer)")
    print(f"cached_tokens: {details.get('cached_tokens') or 0:,}   "
          f"cache_write_tokens: {details.get('cache_write_tokens') or 0:,}")