# Scorecard cold review, round 1 (13 Dec 2026): first run of the new scorecard

Overall 76 (pass is 85), fact integrity FAIL on the review's reading. Fresh reviewer agent, cold_review_prompt.md.

| # | Criterion | Score |
|---|---|---|
| 1 | Hook and promise | 80 |
| 2 | Story engine | 72 |
| 3 | Ear fit | 60 |
| 4 | AI-pattern load | 75 |
| 5 | Specificity | 90 |
| 6 | Ending | 78 |
| 7 | Fact integrity | FAIL -> resolved |

Fact finding #1 ($10,000) re-checked against the sources: Buffett bought 350 GEICO shares in 1951 for $10,282, sold in
1952 for $15,259, and the stake was about 65% of his net worth. The script line is right; the old Sources note was wrong
and is now corrected (flaw N12 added). Fact integrity is PASS once the remaining dating fixes below are made.

To fix in v5 (round 2):
- **Ordering:** "Then, in 1976" follows the 1986 paragraph.
- **The 79-82 seam:** "not just a formula", then "if it's that simple".
- **"Those companies"** has nothing to point back to, and "pricing insurance well for 50 years" contradicts "about half of 38 years".
- **An unsupported causal link:** "the third quarter's drop ... fits that warning".
- **Undated** "since January" / "late February".
- **Four self-answered questions:** keep one.
- **Rhythm:** 20 sentences over 25 words; 42% distinct first words; a flat run of 7 in the hook.
- **"As always"** in the channel's first video.
- **Safe-but-noted:** "cost them nothing" (true of 2025, not always); "one-off" drifts from the source wording; name who found the
  two patterns (from the paper only); add the missing Sources (BNSF $26B, reinsurer 50 years, the lesson, the exact paper
  wording, McKinsey); cards still saying 65/35 and "never shrank"; header word count.

Tools fixed from this review: fact_diff.py now diffs the Sources section; ai_tells.py now catches self-answered questions with long answers.
