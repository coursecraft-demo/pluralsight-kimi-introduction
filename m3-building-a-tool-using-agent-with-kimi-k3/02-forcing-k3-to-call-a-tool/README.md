# Forcing K3 to call a tool

## What this demo shows

You'll give Kimi K3, Moonshot AI's model, a tool that fetches a build log, and watch it answer a question from that log.
Then you'll see when to require the tool, so K3 has to read the log first and still finishes with an answer.

## What you need

- A Bash or Zsh terminal. Terminal on macOS works as it is, and so does a Linux terminal. On Windows, use Windows
  Subsystem for Linux (WSL).
- Python 3.9 or later. Run `python3 --version` to check yours. The script needs no extra packages.
- A Kimi API Platform account. Add at least $1 to unlock Kimi K3. [Kimi K3 access requirements](https://platform.kimi.ai/docs/guide/kimi-k3-quickstart#access-requirements)

Moonshot AI charges your credit for the tokens K3 reads and writes. The cost depends on how many tokens each request uses. [Kimi API pricing](https://platform.kimi.ai/docs/pricing/chat)

## Set up

1. Copy the `files/build-triage` folder to a place you can edit. It holds:

   - `triage.py`: the agent, which asks K3 why nightly build 482 failed
   - `logs/482.log`: the log of that failed build
   - `logs/481.log`: the log of the build before it, which passed

2. Add credit on the [recharge page](https://platform.kimi.ai/console/recharge), if you haven't already. Then create a
   key on the [API Keys page](https://platform.kimi.ai/console/api-keys) and copy it.
3. Open a terminal in your `build-triage` folder and run this block to enter your key.

   ```bash
   {
     printf 'Kimi API key: '
     IFS= read -rs KIMI_API_KEY
     printf '\n'
     export KIMI_API_KEY
   }
   ```

   At the prompt, paste `<your key>` and press Return. Your key stays hidden while you enter it. Keep using the same terminal window.

## Steps

K3 words its answers differently each time, so yours won't match the video word for word.

1. Print the part of the script that describes the tool:

   ```bash
   sed -n '1,21p' triage.py
   ```

   You should see the tool's name, `read_log`, a one-line description, and a JSON Schema that asks for one whole number,
   `build`. Below them is the Python function that opens that build's log. The first line shows that the script takes two
   settings: the tool choice for the question, and the tool choice for the follow-up that carries the log back.

2. Ask the question, and leave both choices to K3:

   ```bash
   python3 triage.py auto auto
   ```

   You should see `finish_reason: tool_calls` and `answer: (empty)`. K3 hasn't answered yet. It's asking your agent to
   run `read_log` for build 482, and that request has its own ID.

3. Press Return to run `read_log` and send the log back.

   You should see the whole log, then `sending the log back` with the same ID as K3's request. This time K3 ends with
   `finish_reason: stop`, and its answer names the test that timed out, `test_checkout`.

4. Ask again, and require a tool call on both the question and the follow-up:

   ```bash
   python3 triage.py required required
   ```

   K3 asks for the log of build 482 again. With `auto` that was K3's choice, and with `required` it has to call a tool.

5. Press Return to send the log back.

   K3 has the log now, and you should see an answer about `test_checkout`. But the finish reason is still `tool_calls`,
   and there's another `read_log` request under the answer. The follow-up requires a tool call too, so the agent keeps
   going instead of stopping.

6. Press Control-C to stop the agent.

   You should see `Stopped.` Don't press Return here, or the agent sends another log and you pay for another request.

7. Require a tool call on the question only:

   ```bash
   python3 triage.py required auto
   ```

   You should see the same request for the log of build 482.

8. Press Return to send the log back.

   You should see `finish_reason: stop` and a finished answer about the `test_checkout` timeout. K3 had to read the log
   first, and then it was free to stop.

`required` means K3 has to call a tool, but it doesn't say which one. This agent has only `read_log`, so that's the tool
K3 calls.

## Clean up

The requests leave nothing running at Moonshot AI. If you made the API key only for this demo, delete it on the
[API Keys page](https://platform.kimi.ai/console/api-keys).
