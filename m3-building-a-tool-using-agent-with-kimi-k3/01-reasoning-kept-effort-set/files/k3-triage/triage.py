"""Ask K3 about a build log or follow up on the last saved exchange."""
import argparse
import json
import os
from pathlib import Path
import urllib.request as web


def call(path, **body):
    headers = {"Authorization": "Bearer " + os.environ["KIMI_API_KEY"]}
    data = json.dumps({"model": "kimi-k3", **body}).encode()
    request = web.Request("https://api.moonshot.ai/v1/" + path, data, headers)
    with web.urlopen(request) as response:
        return json.load(response)


def count(*messages):
    result = call("tokenizers/estimate-token-count", messages=messages)
    return result["data"]["total_tokens"]


def answer_only(reply):
    return {"role": "assistant", "content": reply["content"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", help="Question to send to K3")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--log", type=Path, help="Log to read (default: build-log.txt)")
    source.add_argument("--reply", choices=["answer-only", "whole"],
                        help="Follow up on the same saved exchange")
    parser.add_argument("--effort", choices=["low", "high", "max"])
    args = parser.parse_args()
    if not args.question.strip():
        parser.error("Enter a question.")
    if not os.environ.get("KIMI_API_KEY"):
        parser.error("Set KIMI_API_KEY in this terminal first.")

    saved = Path("first-reply.json")
    if args.reply:
        if not saved.is_file():
            parser.error("Ask a question without --reply first.")
        original, first = json.loads(saved.read_text(encoding="utf-8"))
        short = answer_only(first)
        follow_up = {"role": "user", "content": args.question}
        messages = [original, first if args.reply == "whole" else short, follow_up]
    else:
        log = (args.log or Path("build-log.txt")).read_text(encoding="utf-8")
        messages = [{"role": "user", "content": log.rstrip() + "\n" + args.question}]

    options = {"reasoning_effort": args.effort} if args.effort else {}
    response = call("chat/completions", messages=messages, **options)
    reply = response["choices"][0]["message"]
    if not args.reply:
        saved.write_text(json.dumps([messages[0], reply]), encoding="utf-8")

    reasoning = count(reply) - count(answer_only(reply))
    print("REASONING", reply["reasoning_content"].strip(), sep="\n")
    print("\nANSWER", reply["content"], sep="\n")
    print(f"\nprompt_tokens: {response['usage']['prompt_tokens']}    reasoning_tokens: {reasoning}")
    if args.reply:
        print(f"Prompt tokens without the first reply's reasoning: {count(original, short, follow_up)}")


if __name__ == "__main__":
    main()
