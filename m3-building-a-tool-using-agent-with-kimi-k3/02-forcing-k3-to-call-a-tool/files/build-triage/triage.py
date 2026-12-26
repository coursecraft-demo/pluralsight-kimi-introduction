# Usage: triage.py <first tool_choice> <follow-up tool_choice>
import json, os, sys, urllib.request

TOOLS = [{
    "type": "function",
    "function": {
        "name": "read_log",
        "description": ("Read the log of a Globomantics nightly build "
                        "by its build number and return the log text."),
        "parameters": {
            "type": "object",
            "properties": {"build": {"type": "integer",
                           "description": "Nightly build number"}},
            "required": ["build"],
        },
    },
}]

def read_log(build):
    with open(f"logs/{build}.log") as f:
        return f.read()

def ask(messages, choice):
    body = {"model": "kimi-k3", "messages": messages, "tools": TOOLS}
    if choice != "auto":
        body["tool_choice"] = choice
    req = urllib.request.Request(
        "https://api.moonshot.ai/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + os.environ["KIMI_API_KEY"],
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=400) as r:
        return json.load(r)["choices"][0]

def show(label, choice, reply):
    message = reply["message"]
    print(f"\n{label}: tool_choice={choice}")
    print("finish_reason:", reply["finish_reason"])
    print("answer:", message.get("content") or "(empty)")
    for call in message.get("tool_calls") or []:
        print("tool call:", call["function"]["name"],
              call["function"]["arguments"], "id=" + call["id"])
    return message

def main():
    first, followup = sys.argv[1:3]
    messages = [
        {"role": "system", "content": "You are Globomantics' build triage agent. Use the read_log tool to read a build's log. Answer from the evidence, quote the log line you rely on, and keep the answer under 60 words."},
        {"role": "user", "content": "Why did nightly build 482 fail?"},
    ]
    print("Why did nightly build 482 fail?")
    reply = ask(messages, first)
    message = show("first request", first, reply)
    while message.get("tool_calls"):
        input("\nPress Return to run read_log and send the log back ")
        messages.append(message)
        for call in message["tool_calls"]:
            log = read_log(**json.loads(call["function"]["arguments"]))
            print("\nread_log returned:")
            print(log)
            result = {"role": "tool", "tool_call_id": call["id"],
                      "name": call["function"]["name"], "content": log}
            messages.append(result)
            print("\nsending the log back: tool_call_id=" + result["tool_call_id"])
        reply = ask(messages, followup)
        message = show("follow-up", followup, reply)

try:
    main()
except KeyboardInterrupt:
    print("\nStopped.")