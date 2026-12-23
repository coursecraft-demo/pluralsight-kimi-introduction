# Keep or replace your model

## What this demo shows

You'll run the same four customer requests on Kimi K3 and on GPT-5.4 mini, the model a team's coding assistant uses
today. Then you'll compare passes, waits, and costs, and let the team's rule decide whether K3 replaces it.

## What you need

- A Bash or Zsh terminal. Terminal on macOS works as it is, and so does a Linux terminal. On Windows, use Windows
  Subsystem for Linux (WSL).
- Python 3.9 or later. Run `python3 --version` to check yours. The scripts need no extra packages.
- [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) 2.60 or later. Run `az version` to check yours.
- A [Kimi API Platform](https://platform.kimi.ai/) account with credit. Moonshot AI asks you to add at least $1 before
  you can use the API.
- An Azure subscription where you can create resources. You'll run GPT-5.4 mini there, in Microsoft Foundry.

Both services charge for the tokens each model reads and writes. Running all the steps once costs about three cents on
the Kimi API Platform and about one cent in Azure.

## Set up

1. Copy the `files/k3-eval` folder to a place you can edit, and open your terminal in that copy. It holds:

   - `tasks.jsonl`: three logged requests, each with the check its answer must pass
   - `new-task.json`: a fourth request that isn't in the set yet
   - `opening.txt`: the assistant's instructions, sent with every request
   - `evaluate.py`: runs the requests on a model, scores the answers, and compares the two models
   - `price.py`: works out one task's cost, charge by charge

   `evaluate.py` runs the Python code each model writes, on your computer, to check it. Use a computer where you're
   comfortable with that.

2. Create a key on the Kimi API Platform's [API Keys page](https://platform.kimi.ai/console/api-keys), then save it for
   this terminal window:

   ```bash
   export MOONSHOT_API_KEY="<your key>"
   ```

3. Sign in to Azure, and pick a name for your Foundry resource. The name becomes part of a web address, so nobody else
   can be using it. Use lowercase letters and numbers, such as `k3eval` followed by a few digits.

   ```bash
   az login
   export FOUNDRY_NAME="<your resource name>"
   ```

4. Create a resource group, the Foundry resource, and the GPT-5.4 mini deployment:

   ```bash
   az group create --name k3-eval-demo --location eastus
   az cognitiveservices account create --name $FOUNDRY_NAME --resource-group k3-eval-demo --location eastus --kind AIServices --sku S0 --custom-domain $FOUNDRY_NAME --yes
   az cognitiveservices account deployment create --name $FOUNDRY_NAME --resource-group k3-eval-demo --deployment-name gpt-5.4-mini --model-name gpt-5.4-mini --model-version 2026-03-17 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 10
   ```

   Each command prints a block of JSON with `"provisioningState": "Succeeded"`. Keep the deployment name as it is,
   because `evaluate.py` looks for it.

5. Save the deployment's address and key for this terminal window:

   ```bash
   export AZURE_OPENAI_ENDPOINT=$(az cognitiveservices account show --name $FOUNDRY_NAME --resource-group k3-eval-demo --query properties.endpoint --output tsv)
   export AZURE_OPENAI_API_KEY=$(az cognitiveservices account keys list --name $FOUNDRY_NAME --resource-group k3-eval-demo --query key1 --output tsv)
   ```

   Nothing prints. Keep using the same window. A new one starts without these values.

## Steps

Your waits, token counts, and costs will differ from the video's, and they change from run to run.

1. Add the fourth request to the set, and print it:

   ```bash
   cat new-task.json >> tasks.jsonl && tail -n 1 tasks.jsonl
   ```

   You should see the `backoff` request. It asks for retry delays that start at 0.5 seconds, double each time, and never
   go above 8. Its check tries zero, one, and six attempts. Run this command only once, or the set gets the request
   twice.

2. Run all four requests on Kimi K3 at high effort:

   ```bash
   python3 evaluate.py kimi-k3 high
   ```

   You should see one row for each task, with `pass` or `FAIL`, the wait for the first answer text, the wait for the
   complete answer, and the cost. Both waits start when the script sends the request. The last line gives the passes, the
   median wait for first answer text, and the average cost per task.

3. Work out the first task's cost, charge by charge:

   ```bash
   python3 price.py kimi-k3 1
   ```

   You should see uncached input, cached input, cache writes, and output, each multiplied by its price per million
   tokens. The `by hand` total matches the `script` total.

4. Run the same four requests on GPT-5.4 mini at medium effort:

   ```bash
   python3 evaluate.py gpt-5.4-mini medium
   ```

   You should see the same columns and the same kind of last line.

5. Compare the two models:

   ```bash
   python3 evaluate.py compare
   ```

   You should see both models' results, then the team's rule. K3 has to tie or beat GPT-5.4 mini's passes, match or
   shorten its median wait, and lower its average cost. Each measure says `meets the rule` or `misses the rule`. The last
   line is the decision for this run. In the video it's `keep gpt-5.4-mini`, and yours follows your own numbers.

The prices in `evaluate.py` are the ones both companies listed when the demo was made. Before you use the result for a
real decision, check them against the current price lists.

To score the models again, first give `opening.txt` a new run ID, then start from step 2:

```bash
python3 -c "import uuid; t = open('opening.txt').read().split('\n', 1)[1]; open('opening.txt', 'w').write('Run ID: ' + str(uuid.uuid4()) + '\n' + t)"
```

Without a new ID, a model can reuse instructions it saved on your last run, which makes its first task look cheaper.

## Clean up

1. Delete the resource group, which also deletes the Foundry resource and the GPT-5.4 mini deployment. Then remove the
   deleted resource for good, so its name is free again:

   ```bash
   az group delete --name k3-eval-demo --yes
   az cognitiveservices account purge --name $FOUNDRY_NAME --resource-group k3-eval-demo --location eastus
   ```

   The first command takes a minute or two.

2. If you made the Kimi API Platform key only for this demo, delete it on the
   [API Keys page](https://platform.kimi.ai/console/api-keys).
