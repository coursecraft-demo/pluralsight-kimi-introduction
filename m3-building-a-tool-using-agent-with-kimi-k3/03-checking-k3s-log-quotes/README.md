# Checking K3’s log quotes

## What this demo shows

You'll send a build dashboard screenshot with a question to a Kimi K3 agent. Then you'll check the lines K3 quotes from the build log to see which error was recorded first.

## What you need

- Visual Studio Code 1.151.0 or later
- Git 2.28.0 or later and Python 3.9 or later
- Terminal on macOS or a terminal running Bash or Zsh
- A Kimi API Platform account and an API key

Moonshot AI requires a $1 minimum top-up to use Kimi K3. The API charges for input and output tokens, with separate rates for cached input and cache writes. [Kimi K3 access requirements](https://platform.kimi.ai/docs/guide/kimi-k3-quickstart#access-requirements) · [API pricing](https://platform.kimi.ai/docs/pricing/chat)

## Set up

1. In the folder you downloaded, use `files/build-triage/triage.py`, `files/build-triage/dashboard.png`, and `files/build-triage/logs/482.log` to make a working copy. Use `files/build-triage-initial/triage.py` for the first commit, then put the screenshot version back as an uncommitted change. Replace the Git author placeholders with your own details.

   ```bash
   cp -R files/build-triage build-triage
   cd build-triage
   cp ../files/build-triage-initial/triage.py triage.py
   git init -b main
   git add -f dashboard.png logs/482.log triage.py
   git -c user.name="<your name>" -c user.email="<your email>" commit -m "Add text-only build triage agent"
   cp ../files/build-triage/triage.py triage.py
   ```

2. Add credit if needed and create an API key. In the same terminal, run the command, paste `<your key>` at the blank input, and press Return. The terminal hides what you paste. [Top up](https://platform.kimi.ai/console/recharge) · [API Keys](https://platform.kimi.ai/console/api-keys)

   ```bash
   IFS= read -rs KIMI_API_KEY && export KIMI_API_KEY
   ```

3. Open `build-triage` in Visual Studio Code. Open `dashboard.png`, `logs/482.log`, and `triage.py`, leaving `triage.py` active at the top. Turn off `diffEditor.renderSideBySide` in Settings for an inline diff.

## Steps

1. Click **Open Changes** on the `triage.py` tab bar. In `user_message()`, the old message sends only the question. The new message sends the PNG as a base64 `image_url` part alongside a `text` part with the same question. The question leaves out the build number and the test name.

   > Was the disk-space error recorded before or after the failed test in the attached screenshot? Quote the log lines you used.

2. Open `dashboard.png`. Nightly build 482 shows 37 passed and one failed under Integration tests. The failing test is **checkout flow**.
3. Switch to the terminal in `build-triage` and run the agent.

   ```bash
   python3 triage.py
   ```

   Look for `Sending to K3: image_url + text` and `finish_reason: tool_calls`. K3 should name build 482 and checkout flow in its reasoning and print `tool call: read_log {"build": 482}` with a call ID. Leave the script paused at `Press Return to run read_log and send the log back`.
4. In Visual Studio Code, return to `triage.py`. Find `read_log(build)` and follow build 482 to `logs/482.log`. Scroll to `main()`. The script keeps the screenshot and question in `messages`, adds K3's full reply, then adds the log in a tool message with the matching call ID.
5. Back in the terminal, press Return. The script prints build 482's log, sends the log back, and prints `finish_reason: stop` followed by K3's answer. Look for both complete quotes, even if the terminal wraps them.

   ```text
   02:11:00 [integration-tests] ERROR: test_checkout failed: timed out after 240s waiting for order confirmation
   02:11:02 [cleanup] ERROR: could not remove /tmp/build-482: No space left on device
   ```

6. Open `logs/482.log` in Visual Studio Code. Match K3's test quote to the `[integration-tests]` line. The log and screenshot each show one failure in that stage, so `test_checkout` matches checkout flow. Match K3's disk-space quote to the `[cleanup]` line. Then compare `02:11:00` and `02:11:02`. Cleanup logged the disk-space error two seconds after the test failure. The cause of the failure needs its own investigation.

## Clean up

If you created a key for this demo, delete that key from [API Keys](https://platform.kimi.ai/console/api-keys). Close the terminal session to clear the key from its environment.
