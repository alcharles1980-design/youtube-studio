Script sha: d8d6ae71e31a
Claims sha: c18f97d18d6b
Revision: d73946e
Claims blob: d27a8cf63fb1a1ea1555eec583be1e99bcb3a32b
Spoken sha: 9a1b118c44a8
Screen sha: 4ab36934f413
Scope: full

# Cold review: 2026-12-17-spacex-filings-story, draft 3f, round 5 (18 Dec 2026)

Score: 85/100
Fact integrity: PASS

Inputs read: the frozen `script.md` (spoken text first; Sources for the fact line), `audits/2026-12-18_ai_tells_cold_draft3f_round5.txt`, `audits/2026-12-18_fact_diff_cold_draft3f_round5.txt`, `pipeline/qa/cold_review_prompt.md`, `channel/SCRIPT_FLAWS.md` A-C and "How to review a script", `channel/RULES.md` R2, R10, R11, R13, `learning/agents/cold-reviewer.md`. No earlier scorecard, outline, draft or handoff note was opened. Two things were checked in the frozen local sources only (no web): the FAA 2Q 2007 report (the order is "climbed to approximately 300 kilometers. However, about five minutes into the flight the second stage ... roll", which matches line 23) and the 424B4 text for c16 and c34. Note (i087): script.md still carries its "## Changes" section, which names earlier reviews' findings. It was unavoidably read as part of the file. Only the spoken text was scored.

Tool evidence: 133 sentences, mean 16.1 words, CV 0.38 (just above the 0.35 flag), 7 spoken sentences over 25 words, distinct first words 0.60 (exactly at the flag), longest flat run 4, AI-word density 0.0, 4 participial tails, 1 self-answered question (the Payoff's callback, which is allowed). SAME FACT TWICE, KNOWN-WRONG, TIME RUNS BACKWARDS, FRAGMENTS and FILLER are all empty. fact_diff shows 0 spoken fact mentions gone or new, and the Sources edits match the stated draft 3f change (the c42 card scope). Its two WARN lines sit in the Changes history, not in Sources.

## Findings

**Part 1 sweep (every instance, class by class)**
- A (style). F4/F12 stacked lines: line 65 (backlog, finding 7). F5 near repeats: "private" (line 17), "A rocket that..." (lines 33, 36), "group/whole" (lines 48-49), "come ... come" (lines 81, 86), all in finding 8. F22: "quarter on its own" (lines 59, 71; finding 13). "ahead of the cash" (59, 80) and "who has paid for" (9, 80) are deliberate callbacks, fine. F7 same-length runs: lines 19-20, 22, 52-55, which read joined by ear and are fine. F8 triplets: all are real lists (Musk's three titles, two vehicles, the use-of-proceeds order), fine. F15: one, allowed. F16, F17, F19-F21, F23, F25: none. F26: line 77's three-item list joins cleanly. F27: attributions vary ("according to the FAA", "SpaceX says", "by our arithmetic" twice, "on our reading" once), fine. F29: none.
- B (meaning). M12: line 21 "the rest" and "the total" (finding 1), line 55 "Later that month" and "that money" (finding 6). M2: line 59 "its" (finding 3). M5: line 48 "every figure ... whole group" (finding 5). M7: line 64 (finding 15). M14: line 32 "Before that" is a marked jump back (finding 16). M19: every chapter has a bridge line. Ch 7 opens on good news under a "what could go wrong" title, but its second sentence turns it, so that is fine. M16-M18: none found. N17-like quote framing: line 22 (finding 14).
- C (facts). N6: Sources "said" phrases that no longer match the voice (finding 2). N9: line 80 (finding 10). N10: line 81 (finding 12). N13: line 42 states two facts with no link, and the 424B4 does make that link ("including the impact of funding $3,004 million"), so it is safe either way. N20: the AI "first time" (line 71) rests on the fact review's level-by-level check. Nothing in the voice differs from its Sources row in value.

**Ranked findings**

1. "NASA later added more to the deal, but SpaceX still had to find the rest. Eventually SpaceX itself put in over half of the total." (line 21). The listener never hears that the programme cost more than NASA's money, so "the rest" and "the total" point at a sum that was never named. This is the key funding fact of the spine. M12. **REAL.** Rewrite: "NASA later added more to the deal, but the programme cost more than NASA was paying, and SpaceX had to find the rest. In the end, SpaceX itself put in over half of all the money spent on it." (c11, c124; no new figure.)
2. Sources lines whose quoted "said" wording is not what the voice says. The Sources header promises '"said" = the words as spoken'. Instances: Ch 3 "In 2025 it spent it spent 3 billion dollars" (doubled words); Ch 4 "It named AI computing first, then launch and satellites, but gave no amount for any of them" (voice, line 52: "AI computing came first in its list, then launch and satellites."); Ch 5 "Running the business made a small profit" (not in the voice); Ch 6 "Over the first three quarters of 2026, its sales almost doubled" (voice: "they almost doubled"), "jobs SpaceX has been paid or promised for but has not yet done" (voice, line 65 differs), "In the same three months in which the cash pile shrank, it made its first orbital flight" (voice, line 66 differs) and "Further out, the plan reaches all the way to orbit" (cut from the voice); Payoff "The first is SpaceX's next quarterly results, whose date it has not yet announced" (voice, line 81 differs). Ch 1's "Raising that money was hard" has no Sources entry of its own. No value differs, so fact integrity stays PASS, but the record a fact-checker re-reads no longer matches the script. N6 / N15. **REAL** (Sources only, no voice change). Fix: rewrite each quoted phrase to the spoken words, drop the cut ones, and add "Raising that money was hard" with c08 (Shotwell's "biggest challenge as seeking investors").
3. "Building was a different matter, and the third quarter on its own shows how different. By our arithmetic, its spending on building ran about 10 billion dollars ahead..." (line 59). The nearest antecedent of "its" is "the third quarter". M2. cosmetic. Rewrite: "...By our arithmetic, SpaceX's spending on building ran about 10 billion dollars ahead of the cash its operations produced that quarter."
4. "By 2017, according to its prospectus, SpaceX was routinely recovering and reusing..." (line 33). "Prospectus" is first heard here but explained only in chapter 4 (line 46). NEW. cosmetic. Rewrite: "By 2017, according to SpaceX's own filings, it was routinely recovering and reusing the first stage of its Falcon 9."
5. "From here on, every figure we give is for the whole group." (line 48). Starlink, rocket and AI figures for single businesses follow in chapters 5-7. M5. cosmetic. Rewrite: "From here on, every total we give is for the whole group."
6. "So SpaceX went into the summer with that cash in hand. Later that month, it also sold bonds. SpaceX used that money..." (line 55). "That month" points across "the summer" to a June heard two lines and a chapter break earlier, and "that money" could be the share-sale cash. M12. cosmetic. Rewrite: "So SpaceX went into the summer with that cash in hand. Later in June, it also sold bonds, and it used the money from them to pay off in full a bridge loan taken out earlier that year..."
7. "SpaceX calls this its backlog. This backlog grew from 28.4 billion dollars..." (line 65). Four short stacked statements; "SpaceX" and "This" open each other's lines. F4 / F12. cosmetic. Rewrite: "SpaceX's filings also show work lined up ahead, which SpaceX calls its backlog: work customers have signed up for, some of it already paid for, that SpaceX has not yet done. It grew from 28.4 billion dollars at the end of 2025 to 63 billion nine months later."
8. Near repeats: "private money. ... a private share sale" (line 17); "A rocket that lands..." / "A rocket that can fly that often..." (lines 33, 36); "Three things come next. ... results come first" (line 81); "comes from ... come from" (line 86). F5. cosmetic. Rewrites: "...there was money from private investors"; "A rocket flown that often still needs something to carry"; "SpaceX's next quarterly results are first"; "and most of them are SpaceX's own filings".
9. "...which raises another question: which of the three pays for the others?" (line 13). The Promise plants this question, but no line answers it in words. Line 58 answers it only by implication. NEW (story engine). cosmetic. Fix: after line 58 add "For now, on our reading, Starlink is paying for the other two." (c66, our reading, nine months.)
10. "With building now running ahead of the cash the business itself produces, it is the share sale's cash that is being spent." (line 80). This is an inference (cash is fungible, and the pile also held bond money) said as a fact. N9. safe-but-noted. Rewrite: "..., on our reading, it is the share sale's cash that is being spent."
11. "...SpaceX reported 1.7 gigawatts of nameplate computing capacity." (line 68). Jargon with no scale a viewer can feel. safe-but-noted (kept for the filing's scope word, N19). Optional: put a sourced comparison on screen.
12. "...though it has not yet announced their date." (line 81). This goes stale on the day the date is announced. N10. safe-but-noted (Sources already says to re-check before upload).
13. "the third quarter on its own" (line 59) and "in that quarter on its own" (line 71). The same 4-word phrase is used twice. F22. cosmetic. Rewrite line 71: "And in the third quarter alone, the AI business made..."
14. "Her answer was finding investors, and persuading customers... In her words, 'I was focused on keeping the company alive...'" (line 22). "In her words" suggests the quote restates the answer, but it says something else. Close enough, and the quote is exact. N17-like. safe-but-noted. Optional: "As she put it, ..."
15. "The spending was racing ahead, but so were sales. ... Spending on building, though, grew much faster than that." (line 64). It turns one way and then straight back. M7. cosmetic. Rewrite: "Sales were racing ahead too. Over the first three quarters of 2026, they almost doubled ... Spending on building grew much faster still."
16. "Later, Dragon carried people as well. / Before that, though, came a different kind of success." (lines 31-32). A marked jump back from a "later" with no year. It works, but a listener cannot place it. M14. safe-but-noted.
17. "...to look at combining with Tesla." (line 75) and "under common control" (line 48). Neither says that Musk is the link between the companies, so a viewer who does not know he runs Tesla misses why the talks matter. safe-but-noted (a gloss needs a row).

Findings: 17

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 86 | "In the three months to September 2026, SpaceX spent 19.6 billion dollars on building things, more than the 14.6 billion it took in from customers." Concrete in line 1, with the failed-rocket twist and the question said by line 4. Line 8 leans towards a roadmap. |
| 2 | Story engine | 82 | "By 2025, on our reading of the figures, it had become a satellite-internet business that builds its own rockets." A real flip, with Starship's "not yet flown a single paying mission" paid off in chapter 6. Chapter 7 reads as a list, and the Promise's question is never answered aloud. |
| 3 | Ear fit | 80 | "By our arithmetic, its spending on building ran about 10 billion dollars ahead..." (pointer slip). CV 0.38, 7 sentences over 25 words, openers at 0.60. |
| 4 | AI-pattern load | 88 | No fake suspense or false agency, AI-word density 0.0, one allowed self-answered callback ("So who has paid for SpaceX?"). |
| 5 | Specificity | 90 | "For every dollar of AI sales that quarter, SpaceX spent about 2 dollars and 18 cents building for the AI business." Named people, dated filings, arithmetic said aloud. |
| 6 | Ending | 84 | "NASA's own history describes the 2006 deal as money 'to be paid in increments upon successful milestone completion'." A planted callback to chapter 1's "The money came in steps", diluted by the three calendar lines before it. |
| 7 | Fact integrity | PASS | No spoken number, date, name or quote differs from its Sources row; fact_diff shows 0 spoken changes. Finding 2 is a record mismatch, not a wrong fact. |

Overall = (86 + 82 + 80 + 88 + 90 + 84) / 6 = 85.0.

Verdict: draft 3f reads as one joined-up storyteller and reaches the 85 pass mark with fact integrity PASS. It still carries 2 REAL findings, so it goes back for a line edit: finding 1 (the unnamed "total" in the funding spine, line 21) and finding 2 (Sources "said" phrases that no longer match the voice).

Send back: line edit (scriptwriter) for findings 1 and 2. Findings 3-9, 13 and 15 are optional cosmetic edits in the same pass. Nothing goes to the outline or the draft stage. This is round 5 of 5: if any REAL finding is still open after this round, it goes to Albert.

**Handoff note**
1. Done: cold review of draft 3f, round 5. Score 85/100, fact integrity PASS, 17 findings (2 REAL, 10 cosmetic, 5 safe-but-noted). Report: content/2026-12-17-spacex-filings-story/audits/2026-12-18_scorecard_draft3f.md.
2. Checks run: none run by me (the launcher's ai_tells and fact_diff for round 5 were read: SAME FACT TWICE and KNOWN-WRONG empty, CV 0.38, 0 spoken fact changes). Line 23 was checked against the local FAA 2Q 2007 text, and c16 and c34 against the local 424B4 text.
3. Open doubts: the score sits exactly at 85, so a small difference in judgement could put it at 84. Finding 2 is notes-only; whether a Sources mismatch counts as REAL is my reading of N6 and of the header's '"said" = the words as spoken'.
4. For the next stage: fix findings 1 and 2 (smallest edits; finding 1 needs no new figure), then fact_diff. Round 5 is the last scored round allowed without Albert (max_fix_rounds 5).
5. Definition of done met: yes (scorecard filled, score given, every REAL finding has a fix). Next agent: scriptwriter (REAL findings open).
Suggestion: NEW. fact_diff's "SOURCES QUOTES NOT IN THE SCRIPT" warns only on notes introduced with "said as / now / spoken". It should check every double-quoted phrase in the Sources section against the spoken text, because Sources declares '"said" = the words as spoken' and at least 7 such phrases in draft 3f no longer match (finding 2). Also apply i087: strip "## Changes" from the frozen script given to the cold reviewer.
