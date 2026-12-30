import base64, json, os, textwrap, urllib.request

def user_message():
    with open("dashboard.png", "rb") as f:
        png = base64.b64encode(f.read()).decode()
    return {"role": "user", "content": [
        {"type": "image_url",
         "image_url": {"url": "data:image/png;base64," + png}},
        {"type": "text",
         "text": "Was the disk-space error recorded before or after the failed test in the "
                 "attached screenshot? Quote the log lines you used."},
    ]}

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

SYSTEM = ("You are Globomantics' build triage agent. First work out which build and "
          "which failing test the screenshot shows. Then use the read_log tool to "
          "read that build's log. Name the failing test and quote the complete test "
          "failure and cleanup disk-space lines, including timestamps. State which "
          "was recorded first and keep the answer under 120 words in plain text.")

def ask(messages):
    body = {"model": "kimi-k3", "messages": messages, "tools": TOOLS}
    req = urllib.request.Request(
        "https://api.moonshot.ai/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + os.environ["KIMI_API_KEY"],
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=400) as r:
        return json.load(r)["choices"][0]

def show(label, text):
    print(label)
    for line in (text or "(empty)").strip().splitlines():
        print(textwrap.fill(line, 100))

def main():
    question = user_message()
    messages = [{"role": "system", "content": SYSTEM}, question]
    print("Sending to K3:", " + ".join(p["type"] for p in question["content"]))
    print(question["content"][1]["text"])
    reply = ask(messages)
    message = reply["message"]
    while message.get("tool_calls"):
        print("\nfinish_reason:", reply["finish_reason"])
        show("reasoning:", message.get("reasoning_content"))
        for call in message["tool_calls"]:
            print("tool call:", call["function"]["name"],
                  call["function"]["arguments"], "id=" + call["id"])
        input("\nPress Return to run read_log and send the log back ")
        messages.append(message)
        for call in message["tool_calls"]:
            log = read_log(**json.loads(call["function"]["arguments"]))
            print("\nread_log returned:")
            print(log)
            messages.append({"role": "tool", "tool_call_id": call["id"],
                             "name": call["function"]["name"], "content": log})
        reply = ask(messages)
        message = reply["message"]
    print("\nfinish_reason:", reply["finish_reason"])
    show("answer:", message.get("content"))

if __name__ == "__main__":
    main()
