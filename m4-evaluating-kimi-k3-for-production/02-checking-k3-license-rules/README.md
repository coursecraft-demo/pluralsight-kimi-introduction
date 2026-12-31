# Checking K3 license rules

## What this demo shows

You'll check a commercial product against Moonshot AI's Kimi K3 License to see whether the product needs a separate agreement or a visible credit. You'll also calculate which credit limit the product is closer to, and finish a short review note for legal.

## What you need

- macOS with Terminal (includes `zsh`)
- Python 3.9 or later (`python3`)
- Visual Studio Code 1.151 or later

Everything runs on your own computer, so there's no account to create and nothing to pay for.

## Set up

1. Copy the `files/k3-license` folder to a place you can edit. The `k3-license` folder holds two files:
   - `LICENSE` is the Kimi K3 License from Moonshot AI's `moonshotai/Kimi-K3` repository on Hugging Face, at commit `f831ab66814297da540d832a5235f8e904f29d06`.
   - `review-note.md` is empty. You'll write your review note in `review-note.md`.
2. Open Terminal in your copy of the `k3-license` folder.
3. Open Visual Studio Code, choose **File > Open Folder**, pick your copy of the `k3-license` folder, and open `review-note.md` and `LICENSE` as tabs, with `LICENSE` active at the top of the file.

In the example, Globomantics runs a customer-facing coding assistant in a developer portal for software development kit questions. Legal asks what the Kimi K3 License requires if Globomantics hosts Kimi K3 itself. The user and revenue figures are illustrative, counting the assistant alone.

## Steps

Read `LICENSE` in Visual Studio Code, edit `review-note.md` in Visual Studio Code, and run Python 3 in Terminal only for the percentage calculation. If Visual Studio Code indents a new line or continues a numbered list for you, adjust the spacing so each line matches.

1. In the `LICENSE` tab, scroll down to Section 4 (lines 38 to 42).

   You should see that Sections 2 and 3 don't apply to internal use (keeping the Software, its outputs, and its underlying capabilities away from third parties), or to Kimi K3 accessed through Moonshot AI's official products or certified inference partners.

2. Switch to the `review-note.md` tab and type these four lines:

   ```markdown
   # K3 License Review

   ## Exemptions (Section 4)
   - Neither applies: customers use a K3 we host ourselves.
   ```

   Lines 1 to 4 show the title and the exemptions finding, and the `review-note.md` tab shows the unsaved dot.

3. Switch back to the `LICENSE` tab and scroll up to Section 2 (lines 19 to 30).

   You should see how Section 2 defines `"Model as a Service"` (giving a third party access to language model inference or fine-tuning with meaningful control over inputs, parameters, or training data, leaving out products whose model capabilities are solely embedded within specific features or harnesses, or mere relaying of requests to models hosted by others). Section 2's second paragraph requires a separate agreement with Moonshot AI when the Licensee or any affiliate operates a Model as a Service business and their aggregate revenue exceeds 20 million US dollars over any consecutive 12 months.

4. Switch to the `review-note.md` tab, press Return twice at the end of line 4 to leave a blank line, and type these lines:

   ```markdown
   ## Separate Agreement (Section 2)
   - Assumed: customers only ask questions and read code.
   - Assumed: neither we nor an affiliate runs Model as a Service.
   - Result: no agreement needed under these facts.
   - Recheck before approval. An agreement applies if both hold:
     1. We or an affiliate runs Model as a Service.
     2. Combined revenue tops US$20M in any 12 consecutive months.
   ```

   Your review note now ends at line 12 with the assumptions, the result, and both conditions to recheck.

5. Switch back to the `LICENSE` tab and check Section 3 (lines 32 to 36).

   You should see that a commercial product or service with more than 100 million monthly active users, or more than 20 million US dollars in monthly revenue, must prominently display `"Kimi K3"` on its user interface.

6. Switch to the `review-note.md` tab, press Return twice at the end of line 12 to leave a blank line, and type these lines:

   ```markdown
   ## Credit (Section 3)
   - Illustrative: 3M monthly active users, US$6M monthly revenue.
   - Counting the assistant alone, no "Kimi K3" credit needed.
   ```

   Your review note now ends at line 16 with the illustrative figures and the credit result.

7. Switch to Terminal and calculate each figure's percentage of its Section 3 limit:

   ```zsh
   python3 -c 'print(f"Users: {3_000_000/100_000_000:.0%}\nRevenue: {6_000_000/20_000_000:.0%}")'
   ```

   You should see:

   ```text
   Users: 3%
   Revenue: 30%
   ```

8. Switch back to Visual Studio Code and the `review-note.md` tab, press Return once at the end of line 16, and type these lines:

   ```markdown
   - Users are at 3% of the limit, revenue at 30%.
   - Watch monthly revenue. It's closer to a credit.

   ## Questions for Legal
   - Count the assistant alone or the whole portal?
   - What counts as an active user?
   - Which monthly window do we measure?
   ```

   Your finished review note has 23 lines.

9. Press Command-S to save `review-note.md`.

   The unsaved dot on the `review-note.md` tab clears, and the finished review note is ready to hand to legal.
