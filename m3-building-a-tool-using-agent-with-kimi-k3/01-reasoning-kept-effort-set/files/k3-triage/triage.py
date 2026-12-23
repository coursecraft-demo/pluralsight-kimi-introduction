import json, os, sys, urllib.request as web
def call(path, **body):
    key = {"Authorization": "Bearer " + os.environ["KIMI_API_KEY"]}
    data = json.dumps({"model": "kimi-k3", **body}).encode()
    return json.load(web.urlopen(web.Request("https://api.moonshot.ai/v1/" + path, data, key)))
def count(*messages):  # Moonshot's own token counter
    return call("tokenizers/estimate-token-count", messages=messages)["data"]["total_tokens"]
def user(text): return {"role": "user", "content": text}
def answer_only(reply): return {"role": "assistant", "content": reply["content"]}
def reasoning(reply): return count(reply) - count(answer_only(reply))
def ask(*messages):
    response = call("chat/completions", messages=messages, **effort)
    reply, sent = response["choices"][0]["message"], response["usage"]["prompt_tokens"]
    print(f"REASONING\n{reply['reasoning_content'].strip()}\n\nANSWER\n{reply['content']}\n")
    print(f"prompt_tokens: {sent}   reasoning_tokens: {reasoning(reply)}")
    return reply
mode, effort = sys.argv[1], {"reasoning_effort": sys.argv[2]} if len(sys.argv) > 2 else {}
log = open("three-builds.txt" if mode == "three" else "build-log.txt").read()
q1, q2 = user(log + "Why did the build fail? One sentence."), user("Did any test fail as well?")
if mode == "why": json.dump(ask(q1), open("first-reply.json", "w"))
elif mode in ("answer-only", "whole-reply"):
    r1 = json.load(open("first-reply.json")); short = answer_only(r1)
    ask(q1, r1 if mode == "whole-reply" else short, q2)
    print(f"prompt without reply 1's {reasoning(r1)} reasoning tokens: {count(q1, short, q2)}")
elif mode == "runner": ask(user(log + "Which runner did this build run on?"))
else: ask(user(log + "What one cause do all 3 share? One sentence, then 4 log lines of proof."))
