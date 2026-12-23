# Running K3 only in the US

## What this demo shows

You'll send Kimi K3 a request that Together AI processes only in the United States. You'll also see that Together AI
refuses a model its US endpoint doesn't run, instead of processing your prompt somewhere else.

## What you need

- A Bash or Zsh terminal. Terminal on macOS works as it is, and so does a Linux terminal. On Windows, use Windows
  Subsystem for Linux (WSL).
- curl 7.34 or later. It comes with macOS. Run `curl --version` to check yours.
- A [Together AI](https://api.together.ai/) account with credits. A new account can't create an API key or run a model
  until you buy at least $15 in credits.

Together AI charges your credits for the tokens K3 reads and writes, and the US endpoint costs 1.25 times the standard
price. The one K3 request in this demo costs less than a cent. The refused request doesn't run a model.

## Set up

This demo has no files to copy. It starts in an empty folder, with your API key saved in the terminal.

1. Buy your credits in Together AI's
   [billing settings](https://api.together.ai/settings/organization/~current/billing), if you haven't already.
2. Open the [API keys page](https://api.together.ai/settings/projects/~current/api-keys), select **Create key**, name
   the key, and copy it. Together AI shows it only once.
3. Open your terminal, then make the folder and go into it:

   ```bash
   mkdir ticket-summarizer
   cd ticket-summarizer
   ```

4. Save your key for this terminal window:

   ```bash
   export TOGETHER_API_KEY="<your key>"
   ```

   Keep using the same window. A new one starts without the key.

## Steps

1. Send K3 a prompt at the US endpoint. The address starts with `us-api`. Together AI's standard address starts with
   `api`, and it doesn't promise where your prompt is processed.

   ```bash
   curl https://us-api.together.ai/v1/chat/completions -H "Authorization: Bearer $TOGETHER_API_KEY" -H "Content-Type: application/json" -d '{"model": "moonshotai/Kimi-K3", "messages": [{"role": "user", "content": "In one short sentence, say hello."}]}'
   ```

   You should see one block of JSON. Look for `"model":"moonshotai/Kimi-K3"`, which names the model that answered, and
   for K3's hello in `content`. Your greeting may be worded differently from the one in the video.

2. Send the same prompt to the same address, but ask for Ternary Bonsai 27B, a model Together AI doesn't run at the US
   endpoint:

   ```bash
   curl https://us-api.together.ai/v1/chat/completions -H "Authorization: Bearer $TOGETHER_API_KEY" -H "Content-Type: application/json" -d '{"model": "Prism-ML/Ternary-Bonsai-27B", "messages": [{"role": "user", "content": "In one short sentence, say hello."}]}'
   ```

   You should see an error and no answer from any model:

   ```json
   {"error":{"message":"Model not available in the requested region.","type":"region_unavailable","param":null}}
   ```

   The US endpoint's models can change. If this one answers, use a model that isn't on Together AI's
   [list for the US endpoint](https://docs.together.ai/docs/serverless/geo-specific-inference).

The US endpoint covers where Together AI processes your prompt. It doesn't cover where data is stored, where logs are
written, or how the request travels over the network.

## Clean up

The two requests leave nothing running at Together AI. If you made the API key only for this demo, open the
[API keys page](https://api.together.ai/settings/projects/~current/api-keys), open the three-dot menu on the key's row,
and select **Revoke key**. Unused credits stay in your account and don't expire.
