# Checking K3 license rules

## What this demo shows

You'll check a commercial product against Moonshot AI's Kimi K3 License in Terminal to see whether a separate agreement or a visible credit applies. You'll also run Python to compare illustrative user and revenue figures against the license's credit limits and finish a short review note for legal.

## What you need

- Python 3.9 or later (`python3`)
- Terminal on macOS with `zsh`, `sed`, `tee`, and `cat` (included with macOS)

Everything runs on your own computer, so there's no account to create, no API key, and nothing to pay for.

## Set up

1. Copy `files/k3-license` to a place you can edit. Your `k3-license` folder holds `files/k3-license/LICENSE`, Moonshot AI's Kimi K3 License pinned to commit `f831ab66814297da540d832a5235f8e904f29d06` in `moonshotai/Kimi-K3` on Hugging Face.
2. Confirm your copied `k3-license` folder holds only `LICENSE` and no `review-note.md` yet.
3. Open Terminal in your copied `k3-license` folder.

In the example scenario, Globomantics runs a customer-facing coding assistant in a developer portal for software development kit questions, and legal asks what the Kimi K3 License requires if Globomantics self-hosts Kimi K3.

## Steps

1. Display Section 4 of `LICENSE` to check for exemptions:

   ```zsh
   sed -n '38,42p' LICENSE
   ```

   You should see five lines of Section 4, waiving Sections 2 and 3 for internal use or for access through Moonshot AI's official products or certified inference partners.

2. Start `review-note.md` and record that neither Section 4 exemption applies to a customer-facing, self-hosted assistant:

   ```zsh
   printf '%s\n' '# K3 License Review' '' '## Exemptions (Section 4)' '- Customer-facing self-hosted K3 (not official/certified): neither applies.' | tee review-note.md
   ```

   Terminal creates `review-note.md` and prints `# K3 License Review`, a blank line, `## Exemptions (Section 4)`, and `- Customer-facing self-hosted K3 (not official/certified): neither applies.`.

3. Display Section 2 of `LICENSE` to check the separate-agreement rule:

   ```zsh
   sed -n '19,30p' LICENSE
   ```

   You should see 12 lines of Section 2, defining `"Model as a Service"` and stating the separate-agreement rule when a Licensee or affiliate operates a Model as a Service business and combined revenue exceeds 20 million US dollars over any 12 consecutive months.

4. Append the Section 2 check and both recheck conditions to `review-note.md`:

   ```zsh
   printf '%s\n' '' '## Separate Agreement (Section 2)' '- Customers only ask SDK questions and read code inside the assistant.' '- Assumed: neither Globomantics nor an affiliate runs Model as a Service.' '- Result: no separate agreement needed under these facts.' '- Recheck if changed before approval (applies if both hold):' '  1. Globomantics/affiliate: outsiders run/fine-tune (Model as a Service).' '  2. Combined revenue (all lines) > US$20M, any 12 consecutive months.' | tee -a review-note.md
   ```

   Terminal appends and prints `## Separate Agreement (Section 2)`, the customer-use and no-Model-as-a-Service assumptions, the no-agreement result, and both numbered recheck conditions.

5. Display Section 3 of `LICENSE` to check the user interface credit limits:

   ```zsh
   sed -n '32,36p' LICENSE
   ```

   You should see five lines of Section 3, requiring a prominent `"Kimi K3"` credit on the user interface for commercial products or services above 100 million monthly active users or 20 million US dollars in monthly revenue.

6. Append the illustrative assistant-only figures (3 million monthly active users and US$6 million in monthly revenue) and the no-credit result to `review-note.md`:

   ```zsh
   printf '%s\n' '' '## Credit Thresholds (Section 3)' '- Illustrative assistant-only: 3M monthly active users, US$6M revenue/mo.' '- Result: neither triggers a prominent "Kimi K3" credit.' | tee -a review-note.md
   ```

   Terminal appends and prints `## Credit Thresholds (Section 3)` and both bullet lines.

7. Run Python to calculate each illustrative figure's share of the matching credit limit:

   ```zsh
   python3 -c 'print(f"Users: {3_000_000/100_000_000:.0%}\nRevenue: {6_000_000/20_000_000:.0%}")'
   ```

   You should see:

   ```text
   Users: 3%
   Revenue: 30%
   ```

8. Append the percentages, the monthly revenue monitoring flag, and three details that Moonshot AI's Kimi K3 License doesn't define (whether to count the assistant alone or the whole developer portal, what counts as an active user, and which monthly window applies):

   ```zsh
   printf '%s\n' '' '## Credit Limit to Watch' '- Users: 3% of 100M monthly active users; Revenue: 30% of US$20M.' '- Flag: monitor monthly revenue (30% is closer to a credit than 3%).' '' '## Open Questions for Legal' '- Count the assistant alone or the whole portal?' '- What counts as an active user?' '- Which monthly window should be measured?' | tee -a review-note.md
   ```

   Terminal appends and prints `## Credit Limit to Watch`, `## Open Questions for Legal`, and the bullet lines under each heading.

9. Display the finished `review-note.md` file:

   ```zsh
   cat review-note.md
   ```

   You should see all 25 lines of `review-note.md`, from `# K3 License Review` through `- Which monthly window should be measured?`, ready to hand to legal.
