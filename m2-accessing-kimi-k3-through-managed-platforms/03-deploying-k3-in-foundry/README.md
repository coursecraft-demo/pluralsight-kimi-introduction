# Deploying K3 in Foundry

## What this demo shows

You'll deploy Kimi K3 in Microsoft Foundry so that your prompts are processed only in the United States. Then you'll send
your new deployment its first request from a short Python script.

## What you need

- A Bash or Zsh terminal. Terminal on macOS works as it is, and so does a Linux terminal. On Windows, use Windows
  Subsystem for Linux (WSL).
- [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli) 2.80 or later. Run `az version` to check yours.
- Python 3.9 or later. Run `python3 --version` to check yours.
- Visual Studio Code, to read the Python script.
- A web browser, such as Google Chrome.
- An Azure subscription where you have the Owner or Contributor role. Azure asks for multifactor authentication (MFA)
  before it lets you create anything, so set that up for your account first.

Azure charges your subscription for the tokens K3 reads and writes. The one short request in this demo costs less than a
cent.

## Set up

You'll copy one Python script, turn on Fireworks in your subscription, and make a Foundry project with nothing deployed
in it. Fireworks AI is a company that runs K3 on its own GPUs, and it's one way to get K3 in Foundry. If your company
already has a Foundry project you can use, make this one anyway. It gets its own resource group, so you can delete
everything at the end without touching your team's work.

1. Copy the `files/foundry-k3` folder to a place you can edit, then open your terminal in that folder.

2. Sign in to Azure and choose the subscription to use:

   ```bash
   az login
   az account set --subscription "<your subscription name>"
   ```

3. Turn on Fireworks for the subscription:

   1. In the [Azure portal](https://portal.azure.com), search for **Subscriptions** and open yours.
   2. Under **Settings**, select **Preview features**.
   3. Find **Fireworks.EnableDeploy**, select it, and read the terms. If you agree to them, select **Register**, then
      **OK**.

   This can take up to 30 minutes. Check on it with this command, and go on when it prints `Registered`:

   ```bash
   az feature show --namespace Microsoft.CognitiveServices --name Fireworks.EnableDeploy --query properties.state --output tsv
   ```

4. Choose a name for your Foundry resource and save it for this terminal window. The name becomes part of a web address,
   so nobody else can be using it. Lowercase letters, numbers, and hyphens work.

   ```bash
   export RESOURCE_NAME="<your resource name>"
   ```

   Keep using the same window until you've cleaned up. A new one starts without the values you save here.

5. Make the resource group, the Foundry resource, and a project named `kimi-k3`. They go in West US 3, one of the US
   regions where you can keep K3's processing in the United States.

   ```bash
   az group create --name foundry-k3-demo --location westus3
   ```

   ```bash
   az cognitiveservices account create --name "$RESOURCE_NAME" --resource-group foundry-k3-demo --kind AIServices --sku S0 --location westus3 --custom-domain "$RESOURCE_NAME" --assign-identity --allow-project-management true
   ```

   ```bash
   az cognitiveservices account project create --name "$RESOURCE_NAME" --resource-group foundry-k3-demo --project-name kimi-k3 --location westus3
   ```

   If the second command fails with `CustomDomainInUse`, somebody already has that name. Repeat step 4 with another one.

6. Save the three values the Python script reads: the resource's address, its key, and the name you'll give the
   deployment. The second command gets the key from Azure without showing it on the screen.

   ```bash
   export FOUNDRY_ENDPOINT="https://$RESOURCE_NAME.services.ai.azure.com"
   export FOUNDRY_API_KEY="$(az cognitiveservices account keys list --name "$RESOURCE_NAME" --resource-group foundry-k3-demo --query key1 --output tsv)"
   export FOUNDRY_DEPLOYMENT="fw-kimi-k3"
   ```

## Steps

1. Open the [Foundry portal](https://ai.azure.com), sign in, and select your `kimi-k3` project. Open the model catalog
   and search for `Kimi K3`.

   You should see `FW-Kimi-K3`, with Fireworks as its publisher.

2. Open `FW-Kimi-K3`.

   You should see Fireworks selected as the publisher, and the model's version number. The next command needs both. If
   the version isn't `1`, use the number you see.

3. In your terminal, deploy K3:

   ```bash
   az cognitiveservices account deployment create --name "$RESOURCE_NAME" --resource-group foundry-k3-demo --deployment-name fw-kimi-k3 --model-name FW-Kimi-K3 --model-version 1 --model-format Fireworks --sku-name DataZoneStandard --sku-capacity 10 --output table
   ```

   You should see a small table with `fw-kimi-k3` under `Name`. `DataZoneStandard` is the part that keeps K3's processing
   in the United States. With `GlobalStandard`, Azure could process your prompt in other regions.

   If Azure says you don't have access, ask an administrator to give you the Foundry Owner role on the project, then run
   the command again.

4. Back in the Foundry portal, open your project's **Models** page, where your deployments are listed.

   You should see `fw-kimi-k3` with the status **Succeeded**. The list can take a few minutes to catch up and doesn't
   update by itself, so reload the page if it's empty.

5. Select `fw-kimi-k3`, then select **Details**.

   You should see the endpoint, which is the address your code calls, a key that stays masked, and `DataZoneStandard` as
   the deployment type.

6. Open the `foundry-k3` folder in Visual Studio Code, then open `foundry_request.py` to read the full 22-line script.

   You should see `foundry_request.py` read `FOUNDRY_ENDPOINT`, `FOUNDRY_API_KEY`, and `FOUNDRY_DEPLOYMENT` from the
   environment variables you saved, so the key stays out of the code. The script adds `/openai/v1/chat/completions` to the
   endpoint, sends K3 the prompt "In one short sentence, say hello.", and prints the reply's model name and text.

7. Switch back to your terminal in the `foundry-k3` folder and run the script:

   ```bash
   python3 foundry_request.py
   ```

   You should see `FW-Kimi-K3`, then a short hello from K3. K3 words the greeting differently each time. If Python can't
   find the address, wait a few minutes and try again, because a new resource's address can take a while to start working.

## Clean up

These commands permanently delete what you made for this demo.

1. Delete the deployment, the project, and the Foundry resource, in that order:

   ```bash
   az cognitiveservices account deployment delete --name "$RESOURCE_NAME" --resource-group foundry-k3-demo --deployment-name fw-kimi-k3
   ```

   ```bash
   az cognitiveservices account project delete --name "$RESOURCE_NAME" --resource-group foundry-k3-demo --project-name kimi-k3
   ```

   ```bash
   az cognitiveservices account delete --name "$RESOURCE_NAME" --resource-group foundry-k3-demo
   ```

2. Azure keeps a deleted Foundry resource for 48 hours in case you want it back. Remove it for good:

   ```bash
   az cognitiveservices account purge --name "$RESOURCE_NAME" --resource-group foundry-k3-demo --location westus3
   ```

3. Delete the resource group. Azure asks you to confirm:

   ```bash
   az group delete --name foundry-k3-demo
   ```

4. If nobody else uses Fireworks in this subscription, you can turn it off. Go back to **Preview features** in the Azure
   portal, select **Fireworks.EnableDeploy**, then select **Unregister**.
