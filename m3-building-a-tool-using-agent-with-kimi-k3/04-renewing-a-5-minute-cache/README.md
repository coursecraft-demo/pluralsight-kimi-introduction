# Renewing a 5-minute cache

## What this demo shows

You'll send three identical requests to Kimi K3 on the Kimi API Platform with no cache lifetime option set. Reading the send times, token counts, and write header after each request shows a prompt written under the default five-minute cache lifetime, reused on a second request, and renewed past the first five-minute mark on a third request.

## What you need

- A Bash or Zsh terminal. Terminal on macOS works as is, and so does a Linux terminal. On Windows, use Windows Subsystem for Linux (WSL).
- Python 3.9 or later. Run `python3 --version` to check your version. `check_cache.py` uses only the Python standard library, so there are no extra packages to install.
- A [Kimi API Platform](https://platform.kimi.ai/) account with credit. Moonshot AI requires at least $1 in credit before you can call the API.

Moonshot AI charges your credit for the input, cache-write, cache-read, and output tokens Kimi K3 processes. Running `check_cache.py` once sends three requests of about 17,988 prompt tokens each (with `max_tokens` set to `300`) and costs about $0.07 to $0.08. As of December 2026, these are Kimi K3's prices per million tokens, and the [pricing page](https://platform.kimi.ai/docs/pricing/chat) lists current rates:

| What you pay for | Price |
|---|---|
| Normal input (cache miss) | $3.00 |
| Cache write (`5m`) | $3.00 |
| Cached input (cache hit) | $0.30 |
| Output | $15.00 |

## Set up

1. Copy the `files/cache-renewal` folder to a place you can edit. The folder holds:

   - `requests`: version 2.32.3 of [Requests](https://github.com/psf/requests/tree/v2.32.3), an open-source Python library. The four test private keys and two URL-encoded test passwords under `requests/tests` are replaced with placeholders, and two directory symlinks under `requests/tests/certs` are omitted. None of those test files are read by `check_cache.py`.
   - `check_cache.py`: a Python script that packs the first 11 sorted `.py` files under `requests/src` (80,540 characters behind a unique UTC opening line generated once per run) and sends three byte-identical requests to model `kimi-k3` at `https://api.moonshot.ai/v1/chat/completions`.

2. Sign in to the Kimi API Platform, add credit on the [recharge page](https://platform.kimi.ai/console/recharge) if your account has none, and create a key on the [API Keys page](https://platform.kimi.ai/console/api-keys). Copy the key.

3. Open a terminal in your `cache-renewal` folder and save the key in memory for your terminal window:

   ```bash
   export KIMI_API_KEY="<your key>"
   ```

   Keep using the same terminal window. A new window starts without `KIMI_API_KEY`.

## Steps

1. Print lines 1 through 12 of `check_cache.py` to check the question and request body:

   ```bash
   head -n 12 check_cache.py
   ```

   You should see `QUESTION = "Name one function defined in these files."` and `build_request(source_files, question)` with `"model": "kimi-k3"`, `source_files` in the `system` message, `question` in the `user` message, `"reasoning_effort": "low"`, and `"max_tokens": 300`. No `prompt_cache_options` field appears, so the Kimi API Platform applies the default five-minute cache lifetime.

2. Print lines 89 through 98 of `check_cache.py` to check the request schedule in `main()`:

   ```bash
   sed -n '89,98p' check_cache.py
   ```

   You should see `pack()` and `build_request()` called once to build `body`, `files packed` printed before `t0 = time.monotonic()`, and then `send_call("Call 1", body, t0)`, `wait_until(t0, 210)`, `send_call("Call 2", body, t0)`, `wait_until(t0, 420)`, and `send_call("Call 3", body, t0)`.

3. Run `check_cache.py` and leave the terminal window open for about seven minutes while all three timed requests complete:

   ```bash
   python3 check_cache.py
   ```

   First, `files packed: 11  chars: 80,540` prints. Three timed requests then run in order:

   - Call 1 prints a UTC send time and `elapsed 0.0s (0:00)`. After the reply returns, you should see `prompt_tokens: 17,988  cached_tokens: 0  cache_write_tokens: 17,920` and `Msh-Usage-Cache-Write-Tokens-5m: 17,920  Msh-Usage-Cache-Write-Tokens-1h: 0`. The five-minute write header confirms the platform applied the default five-minute lifetime.
   - Call 2 prints a UTC send time and `elapsed 210.0s (3:30)`. After the reply returns, you should see `prompt_tokens: 17,988  cached_tokens: 17,920  cache_write_tokens: 0` and `Msh-Usage-Cache-Write-Tokens-5m: 0  Msh-Usage-Cache-Write-Tokens-1h: 0`. Zero tokens written and a `cached_tokens` count matching Call 1's `cache_write_tokens` confirm a first cache hit.
   - Call 3 prints a UTC send time and `elapsed 420.0s (7:00)`. After the reply returns, you should see `prompt_tokens: 17,988  cached_tokens: 17,920  cache_write_tokens: 0` and `Msh-Usage-Cache-Write-Tokens-5m: 0  Msh-Usage-Cache-Write-Tokens-1h: 0`. Because Call 3 arrives past Call 1's five-minute mark and about three and a half minutes after Call 2, the second cache hit confirms Call 2 renewed the five-minute lifetime.

   UTC send times change on every run, and elapsed times stay close to `0.0s`, `210.0s`, and `420.0s`. A different timestamp line can shift `prompt_tokens` or `cache_write_tokens` slightly, while Call 1 still writes to `Msh-Usage-Cache-Write-Tokens-5m` and Call 2 and Call 3 still report `0` writes with `cached_tokens` matching Call 1's write. Because `check_cache.py` generates a fresh UTC opening line once at startup, running `python3 check_cache.py` again starts uncached without waiting five minutes first.

## Clean up

Run `unset KIMI_API_KEY` in the terminal. If you created the API key only for this demo, delete the key on the [API Keys page](https://platform.kimi.ai/console/api-keys). The cached prompt expires on the Kimi API Platform after five minutes of inactivity.
