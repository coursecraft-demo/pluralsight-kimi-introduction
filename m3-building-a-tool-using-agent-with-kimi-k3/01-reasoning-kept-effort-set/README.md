# Reasoning kept, effort set

## What this demo shows

You'll ask Kimi K3, Moonshot AI's model, why a nightly build failed, then pass its reasoning back with your follow-up
question. You'll also set how hard K3 thinks, low for a quick lookup and max for a harder question.

## What you need

- A Bash or Zsh terminal. Terminal on macOS works as it is, and so does a Linux terminal. On Windows, use Windows
  Subsystem for Linux (WSL).
- Python 3.9 or later. Run `python3 --version` to check yours. The script needs no extra packages.
- A [Kimi API Platform](https://platform.kimi.ai/) account. Add at least $10 of credit in total. Moonshot AI lets you
  start with $1, but until you've added $10 your account is limited to three requests a minute. Most runs of this script
  send three requests and the two follow-up runs send six, so on that limit they can stop with `HTTP Error 429`.

Moonshot AI charges your credit for the tokens K3 reads and writes, and its reasoning counts as writing. Running all the
steps once costs about five cents. The [pricing page](https://platform.kimi.ai/docs/pricing/chat) has the current prices,
and the [limits page](https://platform.kimi.ai/docs/pricing/limits) has the request limits.

## Set up

1. Copy the `files/k3-triage` folder to a place you can edit. It holds:

   - `triage.py`: the agent, which sends a build log and a question to K3
   - `build-log.txt`: the log of last night's failed storefront build
   - `three-builds.txt`: log lines from three other failed builds, and one line from the change log

2. Add credit on the [recharge page](https://platform.kimi.ai/console/recharge), if you haven't already. Then create a
   key on the [API Keys page](https://platform.kimi.ai/console/api-keys) and copy it.
3. Open a terminal in your `k3-triage` folder and save the key for this window:

   ```bash
   export KIMI_API_KEY="<your key>"
   ```

   Keep using the same window. A new one starts without the key.

4. Print the script, so you can see what it sends:

   ```bash
   cat triage.py
   ```

   The first word you give the script picks the question. A second word, when there is one, sets `reasoning_effort`, which
   is how hard K3 thinks.

## Steps

K3 words its reasoning and answers differently each time, so your text and token counts won't match the video.

1. Ask why the build failed:

   ```bash
   python3 triage.py why
   ```

   You should see K3's reasoning under `REASONING`, then a one-sentence answer under `ANSWER` that names the full disk,
   `/var/build`. The last line shows how many tokens the reasoning took. The script saves K3's whole reply in
   `first-reply.json` for the next two steps.

2. Ask "Did any test fail as well?" and send back only K3's answer:

   ```bash
   python3 triage.py answer-only
   ```

   K3 should name `test_checkout`, which timed out. Now compare the last two lines. `prompt_tokens` is the size of what K3
   received, and it matches the count at the end of the line below, for a prompt without the first reply's reasoning. So
   that reasoning never reached K3.

3. Ask the same follow-up, and send back K3's whole reply, reasoning included:

   ```bash
   python3 triage.py whole-reply
   ```

   This time `prompt_tokens` is higher than the count below it, by the number of reasoning tokens in the first reply. The
   reasoning reached K3. The answer says much the same as before, because the log in your first question already covers
   it. Send the whole reply back anyway. Moonshot AI requires it on every turn with K3.

4. Ask which runner the build used, without setting how hard K3 thinks:

   ```bash
   python3 triage.py runner
   ```

   K3 should answer `runner-3`. With no level set, K3 thinks at its highest one, `max`. Note the `reasoning_tokens`.

5. Ask the same question with thinking effort at `low`:

   ```bash
   python3 triage.py runner low
   ```

   You should see `runner-3` again, usually with fewer `reasoning_tokens` than in step 4. Now and then K3 thinks about as
   long at `low`, so run steps 4 and 5 again if your two counts are close.

6. Give K3 a harder question, with thinking effort at `max`. It gets the log lines from three failed builds, and has to
   find the one cause they share and quote four lines that prove it:

   ```bash
   python3 triage.py three max
   ```

   This one takes longer, and the reasoning may fill more than your window. The answer should name the old `deps-v7`
   cache, which still holds libpay 1.4.0 after `requirements.txt` moved to 1.6.2. `reasoning_tokens` should be far higher
   than in step 4. Both ran at `max`, and K3 thought far longer about the harder question.

## Clean up

The requests leave nothing running at Moonshot AI. If you made the API key only for this demo, delete it on the
[API Keys page](https://platform.kimi.ai/console/api-keys).
