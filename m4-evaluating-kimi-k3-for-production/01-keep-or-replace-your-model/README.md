# Keep or replace your model

## What this demo shows

You'll run the same four customer requests on Kimi K3 and on GPT-5.4 mini, the model a coding assistant runs on today. Then you'll compare passes, answer-text waits, and costs, and apply a preset rule to decide whether Kimi K3 replaces GPT-5.4 mini.

## What you need

- A Bash or Zsh terminal. Terminal on macOS and a Linux terminal both work directly. On Windows, use Windows Subsystem for Linux (WSL).
- Python 3.9 or later. Run `python3 --version` to check your installed version. The scripts use only the Python standard library, so no extra packages are needed.
- [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) 2.60 or later. Run `az version` to check your installed version.
- A [Kimi API Platform](https://platform.kimi.ai/) account with credit. Moonshot AI requires at least $1 in credit before you can call the API.
- An Azure subscription where you can create resources, so you can run GPT-5.4 mini in Microsoft Foundry.

Both providers bill for uncached input, cached input, and output tokens (reasoning tokens count inside output). The Kimi API Platform also bills separately for cache writes (five-minute lifetime by default, or one-hour if requested), whereas Microsoft Foundry charges no separate cache-write fee. Running all five steps once costs about two to three cents on the Kimi API Platform and under a cent in Azure, depending on answer length.

## Set up

1. Copy the `files/k3-eval` folder to a place you can edit, and open your terminal inside your copy of `k3-eval`. The folder holds five files:

   - `tasks.jsonl`: three logged Python SDK requests, each paired with the check its answer must pass
   - `new-task.json`: a fourth retry-delay request not yet in `tasks.jsonl`
   - `opening.txt`: a sample `Run ID:` line, the coding assistant's answer rules, and the Globomantics Python SDK 4.2 reference
   - `evaluate.py`: adds the fourth request, scores both models, saves the JSON result files, and compares both models
   - `price.py`: breaks one scored task's cost down line by line

   `evaluate.py` executes the Python code each model returns on your computer to run the checks, using an isolated Python subprocess with a 20-second timeout. Use a computer where you're comfortable running generated code.

2. Create a key on the Kimi API Platform's [API Keys page](https://platform.kimi.ai/console/api-keys), and export the key in your terminal window:

   ```bash
   export MOONSHOT_API_KEY="<your key>"
   ```

3. Sign in to Azure, and choose a globally unique lowercase name (letters and numbers, such as `k3eval` followed by a few digits) for your Foundry resource:

   ```bash
   az login
   export FOUNDRY_NAME="<your resource name>"
   ```

4. Create a resource group, a Foundry AIServices resource in East US, and the `gpt-5.4-mini` deployment:

   ```bash
   az group create --name k3-eval-demo --location eastus
   az cognitiveservices account create --name $FOUNDRY_NAME --resource-group k3-eval-demo --location eastus --kind AIServices --sku S0 --custom-domain $FOUNDRY_NAME --yes
   az cognitiveservices account deployment create --name $FOUNDRY_NAME --resource-group k3-eval-demo --deployment-name gpt-5.4-mini --model-name gpt-5.4-mini --model-version 2026-03-17 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 10
   ```

   Each command prints JSON ending with `"provisioningState": "Succeeded"`. Keep the deployment name `gpt-5.4-mini`, because `evaluate.py` calls the deployment by name.

5. Export the Foundry endpoint and key into the same terminal window:

   ```bash
   export AZURE_OPENAI_ENDPOINT=$(az cognitiveservices account show --name $FOUNDRY_NAME --resource-group k3-eval-demo --query properties.endpoint --output tsv)
   export AZURE_OPENAI_API_KEY=$(az cognitiveservices account keys list --name $FOUNDRY_NAME --resource-group k3-eval-demo --query key1 --output tsv)
   ```

   Neither command prints output. Stay in the same terminal window, because a new window starts without the three environment variables.

## Steps

Your waits, token counts, and costs will differ from the demo's numbers, and they vary from run to run.

1. List the three prepared requests, add the fourth request to `tasks.jsonl`, and inspect the new check:

   ```bash
   python3 evaluate.py add
   ```

   You should see short labels for `retry-after`, `webhook-signature`, and `paginate`, followed by `Added fourth request: Known failure: start at 0.5 s, double, cap at 8 s` and three assertions: zero attempts return `[]`, one attempt returns `[0.5]`, and six attempts return `[0.5, 1, 2, 4, 8, 8]`. Running `python3 evaluate.py add` a second time stops with `Retry-delay request is already in the set`.

2. Score all four requests on Kimi K3 at high effort:

   ```bash
   python3 evaluate.py kimi-k3 high
   ```

   Above the table, your terminal prints `kimi-k3 at high effort on Kimi API Platform, 4 tasks`, the `Run ID:` line, `Shared opening: one Python block + Globomantics Python SDK reference v4.2`, and the 12-character `Opening text fingerprint:` hash. Each task row prints `pass` or `FAIL`, `first text` and `last text` (elapsed seconds from send to the first and last readable answer text, thinking time included, or `no answer` if no readable text arrived), reported `cache read` and `cache write` token counts (`n/r` means the provider omitted the counter, kept distinct from a reported `0`), and `cost`. The script saves `results-kimi-k3.json` in `k3-eval`, including stream-close times as a cross-check. In the demo's run, Kimi K3 printed `4/4 passed, 4/4 timed, median first text 3.5 s, avg cost $0.005160`, with `retry-after` starting at `4.1 s` and finishing at `8.0 s`, cache reads `n/r`, `1536`, `1536`, `1536`, and cache writes `1536`, `0`, `0`, `0`.

3. Check the first Kimi K3 task's bill charge by charge:

   ```bash
   python3 price.py kimi-k3 1
   ```

   You should see all five published rates per million tokens (`uncached input`, `cached input`, `5-minute cache writes`, `1-hour cache writes`, and `output`), followed by each charge for task 1 (`retry-after`). Kimi API Platform defaults to five-minute writes (`$3.000` per million), not one-hour writes (`$6.000` per million). The output also notes when the cache-read count is unreported (carrying no read charge) and shows how many reasoning tokens are already inside `output` (billed once). `By hand` and `Script` match (`$0.009492` in the demo's run, with `1536` five-minute write tokens, `0` one-hour write tokens, and `32` reasoning tokens inside `output`).

4. Score the same four requests on GPT-5.4 mini at medium effort:

   ```bash
   python3 evaluate.py gpt-5.4-mini medium
   ```

   Above the table, your terminal prints `gpt-5.4-mini at medium effort on Microsoft Foundry, 4 tasks` with the same `Run ID:`, `Shared opening:`, and `Opening text fingerprint:` lines seen in step 2. The script saves `results-gpt-5.4-mini.json` in `k3-eval`. In the demo's run, GPT-5.4 mini printed `4/4 passed, 4/4 timed, median first text 0.9 s, avg cost $0.002071`, with cache reads `0`, `1280`, `1280`, `1280` and cache writes `n/r`, `n/r`, `n/r`, `n/r` because Foundry reports no separate cache-write count.

5. Compare both models against the team's rule:

   ```bash
   python3 evaluate.py compare
   ```

   You should see a table of `passes`, `timed`, `median first text`, and `avg cost/task`, followed by three rule checks marked `meets the rule` or `misses the rule`. The rule chooses Kimi K3 only if Kimi K3 ties or beats GPT-5.4 mini on passes, ties or shortens median first-text wait (with every task timed on both models), and lowers average cost per task. In the demo's run, the final line reads `Decision for this run: keep gpt-5.4-mini`.

`evaluate.py` stores the rates both providers published when the demo was made (Kimi API Platform and East US Global Standard in Microsoft Foundry). Check current published price lists before relying on a run for a real decision.

To score both models again on the same four requests, replace the `Run ID:` line in `opening.txt` first, then start from step 2:

```bash
python3 -c "import uuid; t = open('opening.txt').read().split('\n', 1)[1]; open('opening.txt', 'w').write('Run ID: ' + str(uuid.uuid4()) + '\n' + t)"
```

Without a fresh run ID, a provider can reuse cached opening instructions from your earlier run, making the first task look cheaper.

## Clean up

1. Delete the resource group (along with the Foundry resource and GPT-5.4 mini deployment), then purge the deleted Foundry resource so the resource name is free again:

   ```bash
   az group delete --name k3-eval-demo --yes
   az cognitiveservices account purge --name $FOUNDRY_NAME --resource-group k3-eval-demo --location eastus
   ```

   Deleting the resource group takes a minute or two.

2. If you created the Kimi API Platform key only for this demo, delete the key on the [API Keys page](https://platform.kimi.ai/console/api-keys).
