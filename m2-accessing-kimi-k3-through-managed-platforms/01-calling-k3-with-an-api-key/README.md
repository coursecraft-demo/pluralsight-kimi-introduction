# Calling K3 with an API key

## What this demo shows

You'll send Kimi K3 a request through Moonshot's API with your own Kimi API Platform key. Then you'll run Kimi Code,
Moonshot's coding agent for the terminal, on K3 with that same key.

## What you need

- A Bash or Zsh terminal. Terminal on macOS works as it is, and so does a Linux terminal. On Windows, use Windows
  Subsystem for Linux (WSL).
- curl 7.34 or later, and any version of grep. Both come with macOS. Run `curl --version` to check yours.
- Kimi Code 2.7.3 or later. You'll install it during setup.
- A [Kimi API Platform](https://platform.kimi.ai/) account with credit. Moonshot asks you to add at least $1 before you
  can use the API.

Moonshot charges your credit for the tokens K3 reads and writes. Running all the steps once costs about five cents, and
most of that is Kimi Code, which sends K3 its own instructions along with your prompt. You don't need a Kimi Code
subscription.

## Set up

This demo has no files to copy. It starts in an empty folder, with your API key saved in the terminal.

1. Sign in to the Kimi API Platform and add credit on the [recharge page](https://platform.kimi.ai/console/recharge), if
   you haven't already.
2. Open the [API Keys page](https://platform.kimi.ai/console/api-keys), create a key, and copy it.
3. Install Kimi Code:

   ```bash
   curl -fsSL https://code.kimi.ai/kimi-code/install.sh | bash
   ```

4. Open a new terminal window, so it can find the `kimi` command, and check the version:

   ```bash
   kimi --version
   ```

   You should see `2.7.3` or a later version. Don't sign in to Kimi Code. This demo uses your API key instead.

5. Make an empty folder and go into it:

   ```bash
   mkdir k3-key-check
   cd k3-key-check
   ```

6. Save your key for this terminal window:

   ```bash
   export MOONSHOT_API_KEY="<your key>"
   ```

   Keep using the same window. A new one starts without the key.

## Steps

1. Ask Moonshot's API which models it has, without sending a key:

   ```bash
   curl -i https://api.moonshot.ai/v1/models
   ```

   The API refuses. The first line shows `401`, and the last line says `Incorrect API key provided`. You get that message
   even though you sent no key at all.

2. Ask again with your key. The `grep` part keeps only the names of the Kimi models:

   ```bash
   curl -s https://api.moonshot.ai/v1/models -H "Authorization: Bearer $MOONSHOT_API_KEY" | grep -o '"id":"kimi[^"]*"'
   ```

   You should see one model on each line, and one of them is `"id":"kimi-k3"`. The other models and their order can
   change. If nothing prints, check that you saved your key in this window.

3. Send K3 a prompt:

   ```bash
   curl https://api.moonshot.ai/v1/chat/completions -H "Authorization: Bearer $MOONSHOT_API_KEY" -H "Content-Type: application/json" -d '{"model": "kimi-k3", "messages": [{"role": "user", "content": "In one short sentence, say which model is answering this request."}]}'
   ```

   You should see one block of JSON. Look for `"model":"kimi-k3"`, which names the model that answered, and for K3's
   sentence in `content`. K3 words its answer differently each time and may call itself only Kimi, so go by the `model`
   field.

4. Give Kimi Code the model name, Moonshot's API address, and the same key:

   ```bash
   export KIMI_MODEL_NAME=kimi-k3 KIMI_MODEL_BASE_URL=https://api.moonshot.ai/v1 KIMI_MODEL_API_KEY=$MOONSHOT_API_KEY
   ```

   Nothing prints. These settings last until you close this terminal window.

5. Run Kimi Code with the same prompt:

   ```bash
   kimi -p "In one short sentence, say which model is answering this request."
   ```

   You should see the Kimi Code version, K3's reasoning, and a one-sentence answer. The last line is a command for
   picking this session up again, which you don't need here. Kimi Code doesn't ask you to sign in. The answer may name
   Kimi or Kimi Code instead of K3. The `KIMI_MODEL_NAME` setting is what picks the model.

## Clean up

The requests leave nothing running at Moonshot. If you made the API key only for this demo, delete it on the
[API Keys page](https://platform.kimi.ai/console/api-keys).
