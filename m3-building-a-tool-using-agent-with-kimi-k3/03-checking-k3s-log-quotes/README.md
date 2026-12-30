# Checking K3’s log quotes

## What this demo shows

You'll send Kimi K3 a build dashboard screenshot beside a question that leaves out the build number and test name, then let K3 call `read_log` for that build. Next, you'll match K3's quoted lines against the screenshot and the log, and compare the timestamps.

## What you need

- A macOS or Linux terminal. On Windows, use Windows Subsystem for Linux.
- Python 3.9 or later. Run `python3 --version` to check your version. The `triage.py` script uses only Python's standard library, so there are no extra packages to install.
- A [Kimi API Platform](https://platform.kimi.ai) account and an API key.

Kimi K3 isn't free. Moonshot AI unlocks Kimi K3 after you add at least $1 to your Kimi API Platform account, then charges for the tokens each request sends and gets back: $3 per million input tokens and $15 per million output tokens as of December 2026. Check the [pricing page](https://platform.kimi.ai/docs/pricing/chat) for current prices. Each run of `triage.py` makes two or more API requests.

## Set up

1. Copy the `files/build-triage` folder to a place you can edit. Inside `build-triage` are three files:
   - `triage.py`: the Python triage agent that sends the screenshot and question to Kimi K3
   - `dashboard.png`: the build 482 dashboard screenshot
   - `logs/482.log`: the build log for build 482
2. Add at least $1 in credit on the [recharge page](https://platform.kimi.ai/console/recharge) if you haven't already, then create a key on the [API keys page](https://platform.kimi.ai/console/api-keys).
3. Open a terminal in your `build-triage` folder and set the key for your terminal session:

   ```bash
   export KIMI_API_KEY="<your key>"
   ```

## Steps

1. Compare the original text-only user message with `user_message()` in `triage.py`:

   ```bash
   printf '%s\n' 'Before: {"role": "user", "content": question}' 'After:'; sed -n '3,12p' triage.py
   ```

   You should see `Before: {"role": "user", "content": question}` above `After:` and the ten lines of `user_message()`. The function opens `dashboard.png` in binary mode (`"rb"`), encodes the PNG bytes with `base64.b64encode(f.read()).decode()`, and returns a `content` list holding two parts: an `image_url` part with the `data:image/png;base64,` prefix, and a `text` part holding `"Was the disk-space error recorded before or after the failed test in the attached screenshot? Quote the log lines you used."` Neither the build number nor the test name appears in the question. Moonshot's API accepts PNG and JPEG images as base64 and rejects public image links and SVG.

2. Open the dashboard screenshot:

   ```bash
   open dashboard.png
   ```

   `open` is a macOS command. On Linux or Windows, open `dashboard.png` in your image viewer. You should see `Nightly build #482` failed, the Integration tests stage in red with `38 tests · 37 passed · 1 failed`, and `Failing test: checkout flow (stage stopped after 5m 02s)`. The screenshot doesn't show the disk-space error.

3. Hide the image viewer (on macOS, press Command-H) or switch back to your terminal. Print the `read_log` tool and the code that sends the log back to K3:

   ```bash
   sed -n '29,31p;55,56p;67,75p' triage.py
   ```

   You should see `read_log(build)` opening `logs/{build}.log`, `question = user_message()`, `messages` with the system prompt and `question`, the `input(...)` pause prompt, `messages.append(message)` keeping K3's full first reply, the `read_log` call, a `tool` message holding `tool_call_id`, `name`, and the returned log text, and `reply = ask(messages)`. The original screenshot and question stay inside `messages` when `triage.py` calls K3 again.

4. Run the triage agent:

   ```bash
   python3 triage.py
   ```

   You should see `Sending to K3: image_url + text` and the question, then `finish_reason: tool_calls`, K3's reasoning naming nightly build #482 and `checkout flow`, one `read_log` tool call for `{"build": 482}` with a call ID, and `Press Return to run read_log and send the log back`. Follow build 482 from the dashboard screenshot, into the `read_log` call, and to `logs/{build}.log` (`logs/482.log`) in `read_log` before pressing Return.

5. Press Return to run `read_log` and send the log back to K3.

   You should see the 18 lines of `logs/482.log`, then `finish_reason: stop` and K3's answer. K3 words each answer differently, and an example answer looks like the output below. `triage.py` wraps K3's answer at 100 characters, so the long failure line continues on a second line:

   ```text
   Build #482, failing test: test_checkout (the "checkout flow" integration test). The test failure was
   recorded first; the disk-space error came after, during cleanup.

   Failure line:
   02:11:00 [integration-tests] ERROR: test_checkout failed: timed out after 240s waiting for order
   confirmation

   Disk-space line:
   02:11:02 [cleanup] ERROR: could not remove /tmp/build-482: No space left on device

   So the failed test was logged at 02:11:00, two seconds before the no-space-left error at 02:11:02.
   ```

   Check that K3's answer names `checkout flow` (`test_checkout`), states the disk-space error was recorded after the failed test, quotes both complete log lines, and reports two seconds if the answer mentions the time between `02:11:00` and `02:11:02`.

6. Search `logs/482.log` for the failure line, the integration-tests summary, and the cleanup disk-space error:

   ```bash
   grep -E 'test_checkout|37 passed|No space left on device' logs/482.log
   ```

   You should see three lines:

   ```text
   02:11:00 [integration-tests] ERROR: test_checkout failed: timed out after 240s waiting for order confirmation
   02:11:00 [integration-tests] 37 passed, 1 failed in 5m 02s
   02:11:02 [cleanup] ERROR: could not remove /tmp/build-482: No space left on device
   ```

   First, match K3's quoted `test_checkout` line and cleanup line word for word against the `grep` output, ignoring the line break `triage.py` adds. The `[integration-tests]` label and the `37 passed, 1 failed` summary match the dashboard's Integration tests stage, which names `checkout flow` as the one failure. Next, compare the timestamps: `02:11:02` is two seconds after `02:11:00`, so the disk-space error happened during cleanup after the test had already failed. You can follow up on disk space separately, and the cause of the checkout timeout still needs separate evidence.
