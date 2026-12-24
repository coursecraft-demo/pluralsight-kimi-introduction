# Sourcing a K3 model brief

## What this demo shows

You'll write a short brief on how Kimi K3, Moonshot AI's open-weight model, is built, and name the file each
figure in it comes from. Every file is one Moonshot AI published with the model. You can do the same for any model whose
maker publishes its files.

## What you need

- Visual Studio Code 1.151 or later. Any text editor works for the brief, but the steps below use Visual Studio Code
  and its built-in terminal.
- A Bash or Zsh shell. Visual Studio Code's terminal starts one on macOS and Linux. On Windows, install Windows
  Subsystem for Linux (WSL) and Visual Studio Code's WSL extension, then keep the folder in WSL and open it from a WSL
  window, so the terminal runs Bash.
- curl 7.19 or later. Run `curl --version` to check yours.
- [jq](https://jqlang.org/download/) 1.7 or later, which reads JSON files in the terminal. Run `jq --version` to check
  yours.

The files are public, so there's no account to create and nothing to pay for.

## Set up

1. Copy the `files/k3-brief` folder to a place you can edit. It holds one file, `k3-brief.md`, a draft that names
   Moonshot AI as K3's maker and has no figures yet.
2. In Visual Studio Code, choose **File > Open Folder** and open your `k3-brief` folder, then open `k3-brief.md`.
3. Open a terminal beside the draft: open the Command Palette (Command-Shift-P on macOS, Ctrl+Shift+P on Windows and
   Linux) and run **Terminal: Create New Terminal in Editor Area to the Side**. It starts in the `k3-brief` folder.

## Steps

1. Download K3's configuration file and its model card from Hugging Face:

   ```bash
   curl -sSL --remote-name-all 'https://huggingface.co/moonshotai/Kimi-K3/raw/f831ab66814297da540d832a5235f8e904f29d06/{config.json,README.md}'
   ```

   curl prints nothing when both downloads work. The long code in the address is one commit, a fixed snapshot of K3's
   repository, so you get the same files as the video even if Moonshot AI changes them later.

2. Check that both files arrived:

   ```bash
   ls -l
   ```

   You should see `config.json` at 7006 bytes and `README.md` at 45261 bytes, beside `k3-brief.md`. This `README.md` is
   K3's model card, not the page you're reading now.

3. Print the layer and expert counts:

   ```bash
   jq '.text_config | {num_hidden_layers, first_k_dense_replace, num_experts, num_experts_per_token, num_shared_experts}' config.json
   ```

   You should see 93 layers, 1 dense layer at the start, 896 experts, 16 experts picked for each token, and 2 shared
   experts. That leaves 92 layers that use experts.

4. Count the two kinds of attention layers:

   ```bash
   jq -c '.text_config.linear_attn_config | {kda_layers: (.kda_layers | length), full_attn_layers: (.full_attn_layers | length), full_attn_at: .full_attn_layers}' config.json
   ```

   You should see 69 linear-attention layers (`kda_layers`) and 24 full-attention layers. The list at the end shows where
   the full-attention layers sit: every fourth layer from 4 to 92, plus layer 93.

5. Print the context window, the most tokens K3 can take in one request:

   ```bash
   jq .text_config.max_position_embeddings config.json
   ```

   You should see `1048576`, or about 1 million tokens.

6. Print the fields that show K3 reads images:

   ```bash
   jq '{image_placeholder, vt_num_hidden_layers: .vision_config.vt_num_hidden_layers}' config.json
   ```

   You should see `<|kimi_image_placeholder|>`, the token that marks where an image goes, and 27, the number of layers in
   the vision encoder. Those 27 are separate from the 93 layers in step 3.

7. Find the two parameter counts in the model card:

   ```bash
   grep -A 1 -E 'Total Parameters|Activated Parameters' README.md
   ```

   You should see two table rows with their HTML tags still around them: Total Parameters at 2.8T, and Activated
   Parameters at 104B.

8. Click in `k3-brief.md` on the empty line below the one that names K3's maker, and type these lines there. Check
   each figure against the output in your terminal as you go:

   ```markdown
   - 93 layers (config.json: num_hidden_layers): the first is dense (config.json: first_k_dense_replace), the other 92 are expert layers
   - 896 experts in each expert layer (config.json: num_experts), 16 picked for each token (config.json: num_experts_per_token), plus 2 shared experts on every token (config.json: num_shared_experts)
   - 69 linear-attention layers (config.json: kda_layers) and 24 full-attention layers (config.json: full_attn_layers)
   - 1,048,576-token context window (config.json: max_position_embeddings)
   - Reads images: a 27-layer vision encoder (config.json: vt_num_hidden_layers) and an image placeholder token (config.json: image_placeholder)
   - 2.8 trillion total parameters (README.md), 104 billion active for any single token (README.md)
   ```

9. Save the file (Command-S on macOS, Ctrl+S on Windows and Linux). The brief is nine lines long, and every figure in
   it has its source beside it.
