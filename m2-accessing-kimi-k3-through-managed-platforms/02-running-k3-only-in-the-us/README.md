# Running K3 only in the US

## What this demo shows

You'll send a harmless prompt to DeepSeek V4.1 Flash 1017 Fast (a chat model left off Together AI's US-only list) at Together AI's standard address, switch only the hostname to `us-api.together.ai` to watch Together AI refuse the request, and then switch only the model to Kimi K3. Seeing Together AI refuse the unsupported model confirms `us-api.together.ai` rejects an unsupported model instead of routing the request outside the United States, and seeing Kimi K3 reply confirms Kimi K3 answers from the US address.

## What you need

- A Bash or Zsh terminal. Terminal on macOS works as shipped, and a Linux terminal works too. On Windows, use Windows Subsystem for Linux (WSL).
- curl 7.34 or later. macOS includes curl. Run `curl --version` to check your version.
- A [Together AI](https://api.together.ai/) account with credits. A new organization can't create an API key or run a model until you buy at least $15 in credits.

Together AI charges your credits for the tokens DeepSeek V4.1 Flash 1017 Fast and Kimi K3 read and write. The US endpoint costs 1.25 times the standard serverless rate for input, cached input, and output tokens. The two answered requests in this demo together cost less than a cent, and the refused request runs no model.

## Set up

This demo has no files to copy. You start in an empty folder with your API key stored in the terminal's environment.

1. Buy credits in Together AI's
   [billing settings](https://api.together.ai/settings/organization/~current/billing), if you haven't already.
2. Open the [API keys page](https://api.together.ai/settings/projects/~current/api-keys), select **Create key**, name
   the key, and copy the key value. Together AI shows a new key only once.
3. Open your terminal, make an empty folder named `ticket-summarizer`, and go into `ticket-summarizer`:

   ```bash
   mkdir ticket-summarizer
   cd ticket-summarizer
   ```

4. Store your key as `TOGETHER_API_KEY` for the open terminal window:

   ```bash
   export TOGETHER_API_KEY="<your key>"
   ```

   Stay in the same terminal window for the steps below. A new terminal window starts without `TOGETHER_API_KEY`.

## Steps

1. Send `"In one short sentence, say hello."` to `deepseek-ai/DeepSeek-V4.1-Flash-1017-fast` at Together AI's standard address, `api.together.ai`. Requests to `api.together.ai` don't guarantee US processing.

   ```bash
   curl https://api.together.ai/v1/chat/completions -H "Authorization: Bearer $TOGETHER_API_KEY" -H "Content-Type: application/json" -d '{"model": "deepseek-ai/DeepSeek-V4.1-Flash-1017-fast", "messages": [{"role": "user", "content": "In one short sentence, say hello."}]}'
   ```

   You should see one JSON response containing `"model":"deepseek-ai/DeepSeek-V4.1-Flash-1017-fast"` and a short greeting in `content`. The greeting wording and `reasoning_content` (`null` or reasoning text) vary across calls. Seeing a reply confirms your API key works.

2. Send the same request again, changing only the hostname from `api.together.ai` to `us-api.together.ai`:

   ```bash
   curl https://us-api.together.ai/v1/chat/completions -H "Authorization: Bearer $TOGETHER_API_KEY" -H "Content-Type: application/json" -d '{"model": "deepseek-ai/DeepSeek-V4.1-Flash-1017-fast", "messages": [{"role": "user", "content": "In one short sentence, say hello."}]}'
   ```

   You should see an error and no answer from any model:

   ```json
   {"error":{"message":"Model not available in the requested region.","type":"region_unavailable","param":null}}
   ```

   Together AI's US endpoint refuses unsupported models instead of falling back to another region. The US endpoint's model list can change, so if `deepseek-ai/DeepSeek-V4.1-Flash-1017-fast` answers instead of returning `region_unavailable`, run steps 1 and 2 again with a model left off Together AI's [US-only model list](https://docs.together.ai/docs/serverless/geo-specific-inference).

3. Keep `us-api.together.ai` and the same prompt from step 2, and change only the model to `moonshotai/Kimi-K3`:

   ```bash
   curl https://us-api.together.ai/v1/chat/completions -H "Authorization: Bearer $TOGETHER_API_KEY" -H "Content-Type: application/json" -d '{"model": "moonshotai/Kimi-K3", "messages": [{"role": "user", "content": "In one short sentence, say hello."}]}'
   ```

   You should see one JSON response containing `"model":"moonshotai/Kimi-K3"` and a one-sentence greeting in `content`. The greeting wording and `reasoning_content` vary across calls, and the `model` field confirms Kimi K3 answered from the US endpoint.

Requests to `us-api.together.ai` guarantee US inference processing only. The guarantee doesn't cover where data is stored, where logs are written, or how network traffic is routed.

## Clean up

The three requests leave nothing running at Together AI. If you created the API key only for this demo, open the [API keys page](https://api.together.ai/settings/projects/~current/api-keys), open the three-dot menu on the key's row, and select **Revoke key**. Unused credits stay in your account and don't expire.
