# Cut repeat-question cost

## What this demo shows

You'll ask Kimi K3, Moonshot AI's model, about a whole repository, and pay a tenth of the normal input price for the
repository each time you ask another question. You'll also see how one changing line at the start of a prompt loses that
saving.

## What you need

- A Bash or Zsh terminal. Terminal on macOS works as it is, and so does a Linux terminal. On Windows, use Windows
  Subsystem for Linux (WSL).
- Python 3.9 or later. Run `python3 --version` to check yours. The script needs no extra packages.
- A [Kimi API Platform](https://platform.kimi.ai/) account with at least $2 of credit.

Moonshot AI charges your credit for the tokens K3 reads and writes. Running all the steps once costs about $1.65, and
nearly all of that pays for storing the repository in the cache twice. These are K3's prices per million tokens as of
December 2026, and the [pricing page](https://platform.kimi.ai/docs/pricing/chat) has the current ones:

| What you pay for | Price |
|---|---|
| Normal input | $3.00 |
| Writing to the one-hour cache | $6.00 |
| Reading from the cache | $0.30 |
| Output | $15.00 |

## Set up

1. Copy the `files/requests-cache` folder to a place you can edit. It holds:

   - `requests`: version 2.32.3 of [Requests](https://github.com/psf/requests/tree/v2.32.3), an open-source Python
     library. The private keys and two made-up passwords in its tests are replaced with placeholders, which doesn't
     affect this demo.
   - `ask.py`: packs the repository's source, tests, and documentation into one prompt, puts your question last, and
     sends it to K3

2. Add credit on the [recharge page](https://platform.kimi.ai/console/recharge), if you haven't already. Then create a
   key on the [API Keys page](https://platform.kimi.ai/console/api-keys) and copy it.
3. Open a terminal in your `requests-cache` folder and save the key for this window:

   ```bash
   export KIMI_API_KEY="<your key>"
   ```

   Keep using the same window. A new one starts without the key.

## Steps

If you've added less than $10 to your account in total, wait a minute before each question in steps 3 to 5. Your account
has a lower limit on tokens per minute, and going over it stops the script with `HTTP Error 429`.

1. Count the tokens in the prompt, without asking K3 anything:

   ```bash
   python3 ask.py --count "Where in this repository is a request's timeout passed down to the connection? Name the file and function."
   ```

   You should see `files packed: 78` and a `total_tokens` of about 133,400. That's far below K3's context window of
   1,048,576 tokens, so the whole repository fits.

2. Change the cache setting from five minutes to one hour, and print the part of the script that builds the request. On
   macOS:

   ```bash
   sed -i '' 's/"5m"/"1h"/' ask.py && head -n 10 ask.py
   ```

   On Linux or WSL:

   ```bash
   sed -i 's/"5m"/"1h"/' ask.py && head -n 10 ask.py
   ```

   You should see the repository in the first message, the question in the last one, and `"ttl": "1h"` below them.

3. Ask the first question:

   ```bash
   python3 ask.py "Where in this repository is a request's timeout passed down to the connection? Name the file and function."
   ```

   K3 words its answer differently each time, but it should name `HTTPAdapter.send` in `src/requests/adapters.py`. Under
   the answer, `cached_tokens` is 0 and `cache_write_tokens` is about 133,400. The last line shows the same number, which
   means the repository went into the one-hour cache. You pay twice the normal input price for that write.

4. Ask a second question within the hour:

   ```bash
   python3 ask.py "Which test files in this repository exercise timeouts? List their paths."
   ```

   K3 should list `tests/test_requests.py` and `tests/test_testserver.py`, and it may add another file. This time
   `cached_tokens` is about 133,400 and `cache_write_tokens` is 0. K3 read the repository from the cache, at a tenth of
   the normal input price.

5. Ask the same question with the current time ahead of the repository:

   ```bash
   python3 ask.py --time-first "Which test files in this repository exercise timeouts? List their paths."
   ```

   You should see the time line, then K3's answer. `cached_tokens` is back to 0, and `cache_write_tokens` is about
   133,400 again. The cache only matches a prompt from its first character, so a new line at the start means you pay to
   store the whole repository again.

Each read keeps the cache for another hour, and you can't clear it yourself. To see the first write again, wait until an
hour after your last question, then start from step 3.

## Clean up

If you made the API key only for this demo, delete it on the
[API Keys page](https://platform.kimi.ai/console/api-keys). The cache expires by itself.
