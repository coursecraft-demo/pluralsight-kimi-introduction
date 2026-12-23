"""Send K3 one prompt through a Microsoft Foundry deployment."""
import json
import os
import urllib.request

endpoint = os.environ["FOUNDRY_ENDPOINT"].rstrip("/")
key = os.environ["FOUNDRY_API_KEY"]
deployment = os.environ["FOUNDRY_DEPLOYMENT"]
prompt = "In one short sentence, say hello."

body = {"model": deployment,
        "messages": [{"role": "user", "content": prompt}]}
request = urllib.request.Request(
    endpoint + "/openai/v1/chat/completions",
    data=json.dumps(body).encode(),
    headers={"Authorization": "Bearer " + key,
             "Content-Type": "application/json"})
with urllib.request.urlopen(request, timeout=60) as response:
    reply = json.load(response)

print(reply["model"])
print(reply["choices"][0]["message"]["content"])
