# Handoff: scriptwriter to source-researcher, art-director and reviewers (30 Dec 2026, script draft 8)

1. **Done:** `script.md` = `drafts/script_draft8.md`: eight spoken sentences (three asked for, five from the period sweep) and three cards. Same 52 paragraphs and line numbers as draft 7.
2. **Checks run:** `audits/2026-12-30_script_draft8_checks.txt`, 0 FAIL on a copy with `drafts/says_proposed_draft8.yaml` applied; fix_quotes on the real folder.
3. **Open doubts:** "pays" rests on Google, Microsoft and Broadcom only (note 24 of the source-researcher; c88, c87, c94, c96, c212). Nothing read shows direct payments to NVIDIA, AMD, Micron or TSMC, so the line says "some of the new money". Chapter 3's "about a third" has its period, but the "may be lower now" caveat (c242) stays on the card: not a period fault, so not changed; the showrunner may want it spoken.
4. **For the next stage:** source-researcher: apply `drafts/says_proposed_draft8.yaml` (no new row). Until then contract_check fails on this folder for the changed phrases. Art-director: re-match `f:` and `on:` for the changed lines, and take over the cards.

**Spoken words changed**

| Line | New words | Row | Why |
|---|---|---|---|
| 39 | But the computers typically have to be bought a year or more ahead. | c298 | asked |
| 42 | Google is promised at least about 121 billion by July 2033. | c88 | sweep: the row's period was not said; Amazon's was |
| 45 | The company said in November 2026 that its cash, its sales and its credit line together were enough for at least the next 12 months. | c241 | sweep: the 12 months run "from the date of this prospectus" |
| 49 | So even at the listing, some of the new money came from companies that Anthropic pays. | c115, c212, c88, c96 | asked; "at the listing", not "on listing day": the private sale closed on 20 November, a day after trading began |
| 49 | Its prospectus showed a loss of 104 billion in the first nine months of 2026, but... | c284 | sweep: which nine months was not said |
| 59 | The five biggest customers brought in about a quarter of all sales in the first nine months of 2026. | c52, c289 | asked |
| 59 | By the company's own estimate, 5 to 7 percent of sales in those nine months came from customers who were breaking its rules, ... | c54 | sweep: no period |
| 68 | For every dollar of sales in the first nine months of 2026, the biggest cost was computers, and most of that computing wasn't for serving customers. | c71, c46, c69, c256 | sweep: present tense, no period |

**Cards changed (picture notes)**

| Line | Card |
|---|---|
| 39 | IT TYPICALLY BUYS 12 TO 18 MONTHS AHEAD |
| 45 | IT SAID ON 18 NOVEMBER 2026 (was IT SAYS) |
| 68 | COMPUTERS 58c, JULY TO SEPTEMBER 2026; MOST OF THEM NOT SERVING CUSTOMERS, JANUARY TO SEPTEMBER 2026 |

**The sweep: every spoken figure read against its row**

| Part | Figures whose period or date is said, or set by the sentence before |
|---|---|
| Hook | 17 billion; more than 2023 to 2025; most of the computer bill; three share sales; the trillion and 800 billion (a supposed case) |
| Chapter 1 | 8.1 and 1.5 billion; second-quarter profit, third-quarter loss, half the bill, 2 billion; 103, 58, 14, 10 and 21 cents; no more than a quarter; two clouds to June 2026; 41 million |
| Chapter 2 | 300 million; 580 million |
| Chapter 3 | Amazon's 18 and 239 billion, 13 times; 110 billion over ten years, 6 times; about a third, double the year before |
| Chapter 4 | 50 and 451 billion, 9 times; half after 2030; 71 billion; 68 billion |
| Chapter 5 | 119.5 and 26 billion; nine tenths; 6.6 billion; over a million each; almost 2 billion; 80 percent; 132 billion against what investors paid in |
| Chapter 6 | three days, two days, 180 days; 4.7 to 11.6 billion; suppliers as customers to June 2026 |
| Payoff, close | 300 million; SpaceX's 120 billion into 2029; end of March 2027, 90 days |

**Read and left, with the reason**
- 900 billion, half of the receipt, a fifth that can be ended: standing totals in the prospectus of 18 November 2026, not amounts for a period.
- Google's 121 billion in the payoff: the period is said in chapter 4.
- "A bit over a quarter of what's been promised": "even counting the listing money" sets the time; the card has the date.
- Seven million copies, 25 years, more than double, the 2 to 1 ruling: finished events with no date in the voice. Later dates cannot make them wrong. The two rulings' dates are on the card.
- Just over half the votes: a standing right.

5. **Definition of done met:** yes, except the says.
6. **Suggestion:** NEW: contract_check should warn when a row's quote names a period and the spoken sentence has none.
