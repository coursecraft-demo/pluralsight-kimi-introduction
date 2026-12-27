# Sourcing a K3 model brief

## What this demo shows

You'll write a short Kimi K3 architecture brief and cite the exact configuration and model card that support your figures.

## What you need

- Visual Studio Code 1.151 or later.
- A Bash or Zsh terminal with `ls` and curl 7.19.0 or later.
- Internet access to Hugging Face. The two source files are public and free to download without an account.

## Set up

1. Copy `files/k3-brief` to a place you can edit. It contains one file, the draft `k3-brief.md`.
2. In Visual Studio Code, choose **File > Open Folder** and open the copied folder. Leave the draft closed for now.
3. Open the Command Palette (Command-Shift-P on macOS, Ctrl+Shift+P on Windows or Linux) and run **Terminal: Create New Terminal in Editor Area**. The terminal opens in the `k3-brief` folder.

## Steps

1. Download the configuration and model card from the same commit, so the links in your brief will open the exact files you used.

   ```bash
   curl -fsSL --remote-name-all 'https://huggingface.co/moonshotai/Kimi-K3/raw/f831ab66814297da540d832a5235f8e904f29d06/{config.json,README.md}'
   ```

   The prompt returns when the downloads finish. Check the folder.

   ```bash
   ls -l
   ```

   Look for `config.json` (7006 bytes) and `README.md` (45261 bytes) beside `k3-brief.md`.

2. Open `config.json` with Quick Open (Command-P or Ctrl+P). Use Find (Command-F or Ctrl+F) and search for `expert`. Look for 896 routed experts, 16 picked for each token, and two shared experts. Search for `dense` and then `moe_layer_freq`. The two settings both read 1, so of the 93 text layers, the first is dense and the other 92 use experts.
3. Search for `full_attn_layers`, `kda_layers`, and then `num_heads`. The full-attention entries run from lines 68 to 91, for 24 layers. The linear-attention entries run from lines 96 to 164, for 69.
4. Search for `position`, `image`, and then `vt_num_hidden_layers`. Look for the configured limit of 1,048,576 tokens, the image placeholder, and the separate 27-layer vision encoder.
5. Open the downloaded `README.md` with Quick Open and search for `parameters`. In the Model Summary table, look for 2.8T total and 104B active for one token.
6. Open `k3-brief.md`. Leave a blank line after the opening sentence, then add the figures and links. Check each figure against the files you opened.

   ```markdown
   - 896 routed experts per expert layer, with 16 used for each token and 2 shared experts for every token (config.json: num_experts, num_experts_per_token, num_shared_experts).
   - 93 text layers, with a dense first layer and experts in the other 92 (config.json: num_hidden_layers, first_k_dense_replace, moe_layer_freq).
   - 24 full-attention layers and 69 linear-attention layers (config.json: full_attn_layers, kda_layers).
   - Configured limit: 1,048,576 tokens (config.json: max_position_embeddings).
   - An image marker and a separate 27-layer vision encoder (config.json: image_placeholder, vision_config.vt_num_hidden_layers).
   - 2.8 trillion total parameters and 104 billion active per token across K3 (README.md).

   Sources
   https://huggingface.co/moonshotai/Kimi-K3/raw/f831ab66814297da540d832a5235f8e904f29d06/config.json
   https://huggingface.co/moonshotai/Kimi-K3/raw/f831ab66814297da540d832a5235f8e904f29d06/README.md
   ```

   Save the brief (Command-S or Ctrl+S). Each figure should have a source beside it, and both links should use the commit from step 1.
