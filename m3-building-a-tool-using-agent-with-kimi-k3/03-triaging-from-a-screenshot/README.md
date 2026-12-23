# Triaging from a screenshot

## What this demo shows

You'll send Kimi K3 a screenshot of a failed build with your question, and let K3 use the picture to pick which build log
to read. Then you'll check K3's answer against both the screenshot and the log.

## What you need

- A macOS or Linux terminal. On Windows, use Windows Subsystem for Linux.
- Python 3.9 or later. The script uses only Python's standard library, so there are no packages to install.
- A [Kimi API Platform](https://platform.kimi.ai) account and an API key.

Kimi K3 isn't free. Moonshot AI unlocks it after you add at least $1 to your account, then charges for the tokens you
send and get back: $3 per million input tokens and $15 per million output tokens as of December 2026. The
[pricing page](https://platform.kimi.ai/docs/pricing/chat) has the current prices. Each run of the script makes two or
more requests.

## Set up

1. Copy the `files/build-triage` folder to a place you can edit. It holds the agent (`triage.py`), the screenshot
   (`dashboard.png`), and the build's log (`logs/482.log`).
2. Create a key on the [API keys page](https://platform.kimi.ai/console/api-keys).
3. Open a terminal in your `build-triage` folder and set the key for this session:

   ```bash
   export KIMI_API_KEY="<your key>"
   ```

## Steps

1. Print the part of the script that builds the message:

   ```bash
   sed -n '1,27p' triage.py
   ```

   You should see `dashboard.png` turned into base64 text in an `image_url` part, with the question in a `text` part
   after it. The question doesn't name a build. Below them is the agent's one tool, `read_log`.

2. Open the screenshot:

   ```bash
   open dashboard.png
   ```

   `open` is a macOS command. On Linux or Windows, open the file in your image viewer. You should see nightly build 482
   with the Integration tests stage in red, 37 tests passed, 1 failed, and checkout flow as the failing test.

3. Go back to the terminal and run the agent:

   ```bash
   python3 triage.py
   ```

   You should see `Sending to K3: image_url + text` and the question. After a short wait, you'll see K3's reasoning and a
   `read_log` call for build 482. K3 got that number from the screenshot.

4. Press Return to run `read_log` and send the log back to K3.

   You should see the whole log, then K3's answer. K3 words it differently on every run, but it should quote this line:

   ```text
   ERROR: test_checkout failed: timed out after 240s waiting for order confirmation
   ```

5. Look at the screenshot again and compare it with the log and the answer.

   The screenshot and the log both count 37 passed and 1 failed, and the screenshot names checkout flow as the one
   failure. So the line K3 quoted belongs to the failing test.

6. List every error in the log:

   ```bash
   grep ERROR logs/482.log
   ```

   You should see four lines, and only the timeout line names `test_checkout`. K3 may suggest that the payment sandbox
   error, the full disk, or the `test_cart_totals` failure caused the timeout. Nothing in the log ties any of them to
   the checkout test, so treat them as leads to look into.
