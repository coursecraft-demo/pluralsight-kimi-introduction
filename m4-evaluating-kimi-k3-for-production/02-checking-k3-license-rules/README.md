# Checking K3 license rules

## What this demo shows

You'll check a commercial product against Moonshot AI's Kimi K3 License to see whether the product needs a separate agreement or a visible credit. You'll also work out which credit limit the product is closer to, and finish a short review note for legal.

## What you need

- macOS with Terminal, which includes `zsh` and `sed`
- Python 3.9 or later (`python3`)
- Visual Studio Code 1.151 or later

Everything runs on your own computer, so there's no account to create and nothing to pay for.

## Set up

1. Copy the `files/k3-license` folder to a place you can edit. The folder holds two files:
   - `LICENSE` is the Kimi K3 License from Moonshot AI's `moonshotai/Kimi-K3` repository on Hugging Face, at commit `f831ab66814297da540d832a5235f8e904f29d06`.
   - `review-note.md` is empty. You'll write your review note in it.
2. Open Terminal in your copy of the `k3-license` folder.
3. In Visual Studio Code, choose **File > Open Folder**, pick the same `k3-license` folder, and open `review-note.md`.

In the example, Globomantics runs a coding assistant for customers in its developer portal. Legal asks what the Kimi K3 License requires if Globomantics hosts Kimi K3 itself. The user and revenue figures are made up for the example.

## Steps

Run each command in Terminal, and write each part of the note in `review-note.md` in Visual Studio Code. If the editor indents a new line for you, delete the extra spaces before you add the next part.

1. Print Section 4 of the license, the exemptions:

   ```zsh
   sed -n '38,42p' LICENSE
   ```

   You should see that Sections 2 and 3 don't apply to internal use, or to Kimi K3 used through Moonshot AI's official products or certified inference partners.

2. Start the note in `review-note.md` with the exemptions finding:

   ```markdown
   # K3 License Review

   ## Exemptions (Section 4)
   - Neither applies: customers use a K3 we host ourselves.
   ```

   The note now has lines 1 to 4.

3. Print Section 2, the rule for a separate agreement:

   ```zsh
   sed -n '19,30p' LICENSE
   ```

   You should see what "Model as a Service" means, then the rule: a separate agreement with Moonshot AI is required when the company or an affiliate runs a Model as a Service business and their combined revenue passes 20 million US dollars over any 12 consecutive months.

4. Press Return twice at the end of line 4 to leave a blank line, then add your assumptions, the result, and both conditions to recheck:

   ```markdown
   ## Separate Agreement (Section 2)
   - Assumed: customers only ask questions and read code.
   - Assumed: neither we nor an affiliate runs Model as a Service.
   - Result: no agreement needed under these facts.
   - Recheck before approval. An agreement applies if both hold:
     1. We or an affiliate runs Model as a Service.
     2. Combined revenue tops US$20M in any 12 consecutive months.
   ```

   The note now ends at line 12.

5. Print Section 3, the rule for a visible credit:

   ```zsh
   sed -n '32,36p' LICENSE
   ```

   You should see that a commercial product must prominently display "Kimi K3" on its user interface when the product has more than 100 million monthly active users, or more than 20 million US dollars in monthly revenue.

6. Press Return twice at the end of line 12, then add the example figures and the credit result:

   ```markdown
   ## Credit (Section 3)
   - Illustrative: 3M monthly active users, US$6M monthly revenue.
   - Counting the assistant alone, no "Kimi K3" credit needed.
   ```

   The note now ends at line 16.

7. Work out how far along each figure is toward its limit:

   ```zsh
   python3 -c 'print(f"Users: {3_000_000/100_000_000:.0%}\nRevenue: {6_000_000/20_000_000:.0%}")'
   ```

   You should see:

   ```text
   Users: 3%
   Revenue: 30%
   ```

8. Press Return once at the end of line 16, then add the percentages, the limit to watch, and three questions the license leaves open:

   ```markdown
   - Users are at 3% of the limit, revenue at 30%.
   - Watch monthly revenue. It's closer to a credit.

   ## Questions for Legal
   - Count the assistant alone or the whole portal?
   - What counts as an active user?
   - Which monthly window do we measure?
   ```

   The finished note has 23 lines.

9. Press Command-S to save the note.

   The unsaved dot on the `review-note.md` tab clears, and the note is ready to hand to legal.
