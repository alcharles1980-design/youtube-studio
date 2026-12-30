# Handoff: source-researcher to scriptwriter (30 Dec 2026, for script draft 7; what may be said)

1. **Done:** five facts read in the saved sources. New rows c338 to c343 follow in `claims.yaml`; use these ids in your picture notes.

| Line | What may be said or shown | Row |
|---|---|---|
| 49, cash warning | Page 170. Card: "ANTHROPIC EXPECTS TO USE SIGNIFICANT CASH ON OPERATIONS AND INVESTMENT FOR THE FORESEEABLE FUTURE". Speech: "But it expects to use up a lot of cash for the foreseeable future, as it builds and buys more computers." The filing's words: "significant net cash used in operating and investing activities for the foreseeable future". It is an expectation about both together, not "it is losing cash now" | c338 |
| 49, unpaid bills | **NO to "about 4.4 billion of the 6.6 billion is bills not yet paid".** See below | c317, c343 |
| 57, California | The court ruled that the government's actions were "retaliatory acts meant to punish us for speech" (page 77; "us" is Anthropic, the company's own account of the ruling). Card: CALIFORNIA: THE ACTIONS WERE RETALIATION FOR SPEECH; GOVERNMENT HAS APPEALED | c339, c160 |
| 57, Washington | The appeals court rejected that claim, 2 to 1: "we can discern no causal connection between the two" (opinion, page 41). It found Claude was removed because Anthropic refused a contract term. Card: WASHINGTON: NO, IT WAS OVER A CONTRACT TERM; REHEARING ASKED | c340, c161 |
| 48, JPMorgan | "One of the banks selling the shares": yes. J.P. Morgan Securities LLC, 98,000,000 of 980,000,000 shares in the underwriter table | c341 |
| 40, "In 2026, those decisions turned into contracts" | Holds. Cite c206 with c210 (leases 50 to 451 billion in nine months), c88 (Google, deal signed March 2026) and c89 (Amazon, signed April 2026). c87 (Microsoft) was first signed in NOVEMBER 2025 and changed in 2026: cite it only as "enlarged or amended", never as a new 2026 contract | c87, c88, c89, c206 |
| 25, "he explained in March 2022" | Holds. Our saved excerpt named no speaker; the publisher's transcript, fetched today, puts these words under "Dario Amodei:". The label is now in the saved file | c08, c09 |

**Why not the 4.4 billion line.** The row holds a real figure, but not that sentence.
- The 4.4 billion is the rise in payables, accrued costs AND other liabilities together, legal costs and taxes among them. It is not only bills.
- It is one of several timing items. Money customers still owed went the other way, by 7.1 billion. All five items together added only about 0.4 billion (c343, our sum).
- So taking 4.4 out of 6.6 on its own makes the company look worse than its accounts do. If timing is wanted: "Bills and other costs not yet paid added about 4.4 billion, and money customers still owed took away about 7.1." Otherwise use the page 170 warning alone, which is the better balance.

**The other findings of the fact review**
- Line 39: "In February 2026 he put it this way." Yes (c29). Never "blunter".
- Line 62: "The part we can read doesn't deal with investors' money coming back as spending on computers." Yes (c333).
- Line 69: NOT PUBLISHED BY ANTHROPIC. Yes (c216, c290).
- Line 24, "far more than Anthropic would sell in that whole year": cite c15 and c43.

2. **Checks run:** each passage read in the saved file; row checks follow with the says.
3. **Open doubts:** the California opinion itself is not saved, only the prospectus's account of it. Put "THE PROSPECTUS SAYS" in the source line.
4. **For the next stage:** put your changed phrases in `drafts/says_proposed_draft7.yaml`; no new row is needed from you.
5. **Definition of done met:** for these facts, yes.
6. **Suggestion:** NEW. A line taking one timing item out of the cash figure should need the sum of all of them (c343).

**Draft 7 (added after its commit 874d930d):** all three `says` applied (c29, c246, c333), none refused; each read against its row. The cards on lines 48, 49, 57 and 69 agree with c338 to c342. `contract_check.py --stage script` on the real folder: 0 FAIL, 41 WARN. The fact-checker re-opens c29, c246, c333 and c338 to c343.
