# Checking K3’s log quotes

## What this demo shows

You'll give Kimi K3 a build dashboard screenshot beside a question that leaves out the build number and test name, then follow K3's `read_log` tool call to the build log. Next, you'll match K3's quoted lines against the dashboard screenshot and the log, and compare the timestamps.

## What you need

- Visual Studio Code 1.151.0 or later
- Terminal on macOS (on Linux or Windows, use a bash terminal or Windows Subsystem for Linux)
- Git 2.28.0 or later (run `git --version` to check)
- Python 3.9 or later (run `python3 --version` to check; `triage.py` uses only Python's standard library, so there are no extra packages to install)
- A [Kimi API Platform](https://platform.kimi.ai) account and an API key

Kimi K3 isn't free. Moonshot AI requires at least a $1 recharge on your Kimi API Platform account to start using the API, then charges for token usage: $3 per million input tokens and $15 per million output tokens as of December 2026 (automatic 5-minute context caching bills repeated request prefixes at $3 per million tokens to write and $0.30 per million cached input tokens). Check the [pricing page](https://platform.kimi.ai/docs/pricing/chat) for current prices. Each run of `triage.py` makes two or more API requests.

## Set up

The project files live under `files/`:

- `files/build-triage/triage.py`: the updated triage agent that sends `dashboard.png` as base64 beside the question
- `files/build-triage/dashboard.png`: the build 482 dashboard screenshot
- `files/build-triage/logs/482.log`: the 18-line log for build 482
- `files/build-triage-initial/triage.py`: the original text-only triage agent, used only for the initial Git commit

1. Open a terminal in the folder you downloaded and create a working copy named `build-triage` on Git branch `main`. The commands commit the original text-only `triage.py` alongside `dashboard.png` and `logs/482.log`, then restore the updated `triage.py` as an unstaged change (the `-f` flag makes sure `logs/482.log` is tracked even if your global Git ignore rules skip `*.log` files):

   ```bash
   cp -R files/build-triage build-triage
   cd build-triage
   cp ../files/build-triage-initial/triage.py triage.py
   git init -b main
   git add -f dashboard.png logs/482.log triage.py
   git commit -m "Add text-only build triage agent"
   cp ../files/build-triage/triage.py triage.py
   ```

   If Git asks for an author name and email before committing, run `git config user.name "<your name>"` and `git config user.email "<your email>"` inside `build-triage`, then run the `git commit` and final `cp` lines again.

2. Add at least $1 in credit on the [recharge page](https://platform.kimi.ai/console/recharge) if you haven't already, then create a key on the [API keys page](https://platform.kimi.ai/console/api-keys).

3. In the same terminal inside `build-triage`, set your API key for the session:

   ```bash
   export KIMI_API_KEY="<your key>"
   ```

4. Open the `build-triage` folder in Visual Studio Code, and open `dashboard.png`, `logs/482.log`, and `triage.py` as tabs in that order, leaving `triage.py` active and scrolled to the top. If Visual Studio Code opens diffs side by side, choose **Inline View** from the diff editor's `...` menu (or set `diffEditor.renderSideBySide` to `false` in Settings) so removed lines appear directly above added lines. Leave the terminal window open behind Visual Studio Code.

## Steps

1. In Visual Studio Code, click the **Open Changes** icon at the top right of the tab bar.

   The `triage.py (Working Tree)` inline diff opens. You should see the removed text-only `return` statement inside `user_message()` in red directly above the added two-part `user_message()` body in green. The updated function opens `dashboard.png` in binary mode (`"rb"`), encodes the PNG bytes with `base64.b64encode(f.read()).decode()`, and returns a `content` list with two parts: an `image_url` part using the `data:image/png;base64,` prefix, and a `text` part holding `"Was the disk-space error recorded before or after the failed test in the attached screenshot? Quote the log lines you used."` Neither the build number nor the test name appears in the question. Moonshot AI's Kimi API Platform accepts PNG and JPEG images as base64 and rejects public image links and SVG.

2. Click the `dashboard.png` tab in Visual Studio Code.

   You should see the full dashboard screenshot: `Nightly build #482` failed, the Integration tests stage in red with `38 tests · 37 passed · 1 failed`, and `Failing test: checkout flow (stage stopped after 5m 02s)`. The screenshot doesn't show the disk-space error.

3. Switch to your terminal (on macOS, press Command-Tab) and run the triage agent:

   ```bash
   python3 triage.py
   ```

   You should see `Sending to K3: image_url + text`, the question, `finish_reason: tool_calls`, K3's reasoning naming `Nightly build #482` and `checkout flow`, one `tool call: read_log {"build": 482}` line with a call ID, and `Press Return to run read_log and send the log back`. Leave the agent paused at the prompt.

4. Switch back to Visual Studio Code (on macOS, press Command-Tab), click the `triage.py` tab, and scroll down to `TOOLS` (lines 14 to 27) and `def read_log(build):` (lines 29 to 31).

   You should see `TOOLS` declaring `read_log` with one required integer (`build`) and all three lines of `def read_log(build):`, opening `logs/{build}.log` and returning the file's contents. Follow build `482` from K3's tool call to `logs/482.log`.

5. Scroll down to `def main():` at the bottom of `triage.py` (lines 54 to 78).

   You should see `question = user_message()`, `messages = [{"role": "system", "content": SYSTEM}, question]`, the `input(...)` pause prompt on line 67, `messages.append(message)` keeping K3's full first reply, the `read_log` call, a `tool` message holding `tool_call_id`, `name`, and `content`, and `reply = ask(messages)`. The screenshot and question stay inside `messages` when `triage.py` sends the log back to K3.

6. Switch back to your terminal (on macOS, press Command-Tab) and press Return.

   `read_log` opens `logs/482.log` and prints the log lines, followed by `finish_reason: stop` and K3's answer. K3 words each answer differently, and `triage.py` wraps lines at 100 characters, so long lines break across two lines. An example answer looks like:

   ```text
   The screenshot shows nightly build #482 with the failing test "checkout flow" (test_checkout). The
   disk-space error was recorded AFTER the failed test.

   Log lines:
   02:11:00 [integration-tests] ERROR: test_checkout failed: timed out after 240s waiting for order
   confirmation
   02:11:02 [cleanup] ERROR: could not remove /tmp/build-482: No space left on device

   The test failure came first (02:11:00); the cleanup disk-space error followed two seconds later
   (02:11:02).
   ```

   Check that K3's answer names `checkout flow` (`test_checkout`), states the disk-space error came after the failed test, quotes both complete log lines, and reports two seconds if K3 mentions the elapsed time between `02:11:00` and `02:11:02`. K3 sometimes gets the elapsed time wrong (such as saying one second) or claims whether the disk error caused the test failure; timestamps alone don't show cause.

7. Switch back to Visual Studio Code (on macOS, press Command-Tab) and click the `482.log` tab.

   You should see all 18 lines of `logs/482.log` together. Match three lines against K3's answer and `dashboard.png`:

   - `02:11:00 [integration-tests] ERROR: test_checkout failed: timed out after 240s waiting for order confirmation`: compare word for word with K3's quoted test failure line, ignoring the line wrap in the terminal output.
   - `02:11:00 [integration-tests] 37 passed, 1 failed in 5m 02s`: matches the Integration tests stage on `dashboard.png`, which names `checkout flow` as the one failure.
   - `02:11:02 [cleanup] ERROR: could not remove /tmp/build-482: No space left on device`: compare word for word with K3's quoted cleanup line, then compare the timestamps. `02:11:02` is two seconds after `02:11:00`, so cleanup logged the disk-space error after the test failed.

   The timestamps show only which error came first, so you can report the order of the two errors and check separately when the disk filled up and why checkout timed out.
