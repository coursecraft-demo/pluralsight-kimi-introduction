# Caching whole-repo prompts

## What this demo shows

Put the selected files from a repository before each question so Kimi K3 can reuse the opening of the prompt. Check the token count and use the cache counts to see what happens when you put a timestamp first.

## What you need

- Python 3.9 or later. `ask.py` uses the standard library.
- A terminal running Bash 3.2 or later or Zsh 5.0 or later.
- A Kimi API Platform account with credit. Answer requests incur charges for fresh input, cache writes, cached reads, and output. Check [Kimi K3 pricing](https://platform.kimi.ai/docs/pricing/chat#k3-series-models) before you run the demo.

## Set up

1. Copy `files/requests-cache` from the download and open a terminal in the copy. It contains `ask.py` and `requests`, a copy of Requests 2.32.3. Test key fixtures and sample passwords use placeholders.
2. Copy your key from [API Keys](https://platform.kimi.ai/console/api-keys), or create one there if needed. Run the block below, paste your key when prompted, and press Enter. Keep using the same terminal.

   ```bash
   printf 'Kimi API key: '
   read -rs KIMI_API_KEY
   export KIMI_API_KEY
   printf '\n'
   ```

## Steps

Run steps 2 through 4 back to back. The default cache expires after five minutes without a hit.

1. Count the input tokens for the selected files and the question before asking K3 for an answer.

   ```bash
   python3 ask.py --repo requests --count "Where in this repository is a request's timeout passed down to the connection? Name the file and function."
   ```

   Look for 78 files and about 133,436 input tokens. With 2,000 tokens set aside for thinking and answering, the prompt fits inside K3's 1,048,576-token window.

2. Ask where Requests passes along the timeout.

   ```bash
   python3 ask.py --repo requests "Where in this repository is a request's timeout passed down to the connection? Name the file and function."
   ```

   Look for `HTTPAdapter.send` in `src/requests/adapters.py`. Below the answer, look for `cached_tokens: 0` and about 133,376 tokens written to the cache. If Kimi reads cached tokens, wait for the existing entry to expire before repeating step 2.

3. Keep the repository first and change the question.

   ```bash
   python3 ask.py --repo requests "Which test files in this repository exercise timeouts? List their paths."
   ```

   Look for `tests/test_requests.py` and about 133,376 cached tokens read. Kimi bills those reused tokens at the cached-input rate.

4. Put the time first and repeat the question.

   ```bash
   python3 ask.py --repo requests --time-first "Which test files in this repository exercise timeouts? List their paths."
   ```

   Look for the timestamp, zero cached tokens read, and a new cache write. The first line changed, so Kimi could no longer reuse the opening.

## Clean up

If you created a key just for the demo, delete it on the [API Keys page](https://platform.kimi.ai/console/api-keys).
