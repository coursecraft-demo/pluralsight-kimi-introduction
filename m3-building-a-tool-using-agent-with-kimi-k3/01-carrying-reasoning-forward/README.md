# Carrying reasoning forward

## What this demo shows

You'll ask Kimi K3, Moonshot AI's model, why a nightly build failed, then pass K3's reasoning back with a follow-up
question. You'll also set how hard K3 thinks: low for a quick lookup and max for a harder investigation.

## What you need

- A Bash or Zsh terminal. Terminal on macOS works with no extra setup, and so does a Linux terminal. On Windows, use Windows
  Subsystem for Linux (WSL).
- Python 3.9 or later. Run `python3 --version` to check yours. `triage.py` uses only the Python standard library, so there
  are no extra packages to install.
- A [Kimi API Platform](https://platform.kimi.ai/) account with credit. Moonshot AI lets you unlock Kimi K3 with $1, but
  accounts under $10 in total top-ups stay on the starter tier of three requests a minute (check your current tier in
  the API console). Each new question makes three API requests, and each follow-up makes four, so staying under $10 in
  total top-ups can trigger `HTTP Error 429`.

Moonshot AI charges for input and output tokens, including reasoning tokens. Check the
[pricing page](https://platform.kimi.ai/docs/pricing/chat) for current rates.

## Set up

1. Copy the `files/k3-triage` folder to a place you can edit. The folder holds:

   - `triage.py`: a Python script that sends a build log and a question to K3
   - `build-log.txt`: the log of last night's failed storefront build
   - `three-builds.txt`: log lines from three other failed builds, plus one change-log line

2. Add credit on the [recharge page](https://platform.kimi.ai/console/recharge), if you haven't already. Then create an
   API key on the [API Keys page](https://platform.kimi.ai/console/api-keys) and copy the key.
3. Open a terminal in your `k3-triage` folder and save the key for this terminal window:

   ```bash
   export KIMI_API_KEY="<your key>"
   ```

   Keep using the same terminal window. A new terminal window starts without `KIMI_API_KEY`.

Put each question in quotes. Without `--log`, `triage.py` sends `build-log.txt`. Each new question saves the log, the
question, and K3's full reply locally in `first-reply.json`. Steps 3 and 4 reuse that saved exchange, so run steps 3
and 4 before asking a new question.

## Steps

K3's reasoning and answers vary on every run, so your text and token counts won't match the video.

1. Print the storefront build log so you can read what K3 will see:

   ```bash
   cat build-log.txt
   ```

   You should see the header naming the storefront build on `runner-3`, `test_inventory` passing, `test_checkout` timing
   out after 600s, and `/var/build` at 100% with exit code 137.

2. Ask why the build failed:

   ```bash
   python3 triage.py 'Why did the build fail?'
   ```

   You should see K3's reasoning under `REASONING`, an answer under `ANSWER` naming the full disk (`/var/build`), and a
   final line showing `prompt_tokens` and `reasoning_tokens` (972 estimated reasoning tokens in the video). The `prompt_tokens` value comes from the API, while
   `reasoning_tokens` is an estimate `triage.py` calculates by subtracting the token estimate for the answer-only message
   from the estimate for the whole reply. The reply may scroll past the top of the window, so scroll up to read
   `REASONING` and back down to read `ANSWER`. The script saves the question, log, and whole reply in `first-reply.json`.

3. Ask "Did any test fail as well?" and send back only K3's answer:

   ```bash
   python3 triage.py 'Did any test fail as well?' --reply answer-only
   ```

   K3 should name `test_checkout`, which timed out. Compare the last two lines: the API's `prompt_tokens` matches the
   estimate printed on the line below for a prompt without the first reply's reasoning (494 in the video). K3 never received the first
   reply's reasoning.

4. Ask the same follow-up, and send back K3's whole first reply, reasoning included:

   ```bash
   python3 triage.py 'Did any test fail as well?' --reply whole
   ```

   K3 should name `test_checkout` again. Compare the last two lines: the API's `prompt_tokens` should be higher than the
   estimate on the line below by step 2's `reasoning_tokens` estimate (1,466 versus 494 in the video, up 972), showing that the reasoning reached K3. Both
   follow-ups name the same test because the storefront log in the first question already mentions `test_checkout`.
   Send the whole reply
   back anyway: Moonshot AI requires the complete assistant message, reasoning included, on every multi-turn call with
   K3.

5. Ask which runner the build used, leaving out `--effort`:

   ```bash
   python3 triage.py 'Which runner did this build run on?'
   ```

   This command sends a fresh request with `build-log.txt`, no conversation history, and no `reasoning_effort` field.
   According to the [Kimi K3 guide](https://platform.kimi.ai/docs/guide/kimi-k3-quickstart#reasoning-effort), the Kimi API
   defaults `reasoning_effort` to `max` when `reasoning_effort` is omitted. K3 should answer `runner-3`. Note the
   `reasoning_tokens` estimate (79 in the video).

6. Ask the same question with `reasoning_effort` set to `low`:

   ```bash
   python3 triage.py 'Which runner did this build run on?' --effort low
   ```

   You should see `runner-3` again, usually with a lower `reasoning_tokens` estimate than in step 5 (3 in the video).
   Live counts vary, so if the two estimates happen to be close, run steps 5 and 6 again.

7. Ask K3 to find a shared cause across three failed builds with `reasoning_effort` set to `max` and quote the evidence:

   ```bash
   python3 triage.py 'What caused all three failures? Quote the log lines that prove it.' --log three-builds.txt --effort max
   ```

   This request sends `three-builds.txt` instead of `build-log.txt` and may take longer than the runner lookup, with
   reasoning that may scroll past the top of the window. K3 should trace the failures to the reused `deps-v7` cache still
   holding `libpay` 1.4.0 after `requirements.txt` moved to 1.6.2, and quote supporting lines from `three-builds.txt` (in
   the video, K3 quotes the reports build restoring `deps-v7` and `test_refund_report` timing out on `libpay` 1.4.0). You
   should see a much higher `reasoning_tokens` estimate (845 in the video) than for the `runner-3` lookup in step 5, where
   `triage.py` omitted `reasoning_effort`.

## Clean up

Remove the generated `first-reply.json` file and run `unset KIMI_API_KEY` in the terminal. If you created an API key
only for this demo, delete the key on the [API Keys page](https://platform.kimi.ai/console/api-keys).
