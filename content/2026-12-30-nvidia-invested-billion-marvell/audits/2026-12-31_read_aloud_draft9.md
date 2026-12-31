# Read aloud and flaw sweep, script draft 9 (scriptwriter, 31 Dec 2026)

Script sha: aedd354b33e3 (`script.md`, draft 9, frozen). No word of it was changed.

**Result: 25 of the 73 entries in SCRIPT_FLAWS A, B and C are not met. None of them would mislead a viewer about a fact.** The new one that matters most: "one unnamed customer" is heard as "one a named customer", which says the opposite. That is a voice risk, and the voice can cover it.

## How the read was done, and its limits
- **For sense:** draft 9 read once in order, first spoken word to last, as text, without the picture notes.
- **Aloud:** the whole script was then spoken in order by a throwaway computer voice (Piper, British male, prepared by `prep_lines.py`), and speech recognition (faster-whisper small.en) wrote down what it heard. It is not the film's voice, and nothing from it goes into the film. The audio is not kept.
- **Not a human ear:** I cannot listen. "Heard as" below means heard by the recogniser. `channel/AGENT_STANDARDS.md` section 4 counts measured proxies as listening; Albert's ear is still the ear test. Each sentence was generated on its own, so this read cannot judge how sentences join in the voice (V13). F12 and V13 are judged from the text.
- **Not independent:** I had read the round 6 scorecard before writing this, so agreeing with it is not a second opinion.
- **Length:** 18 min 10 s at 164 words a minute, with 0.35 s between sentences and 0.7 s between paragraphs. The outline plans 16:04, and our pages give 11 to 17 minutes. The real voice sets the true length.
- **Breath:** 12 of 182 sentences run over 10 s; 12 have 30 or more spoken words. Longest with no pause: line 54 (13.5 s), line 36 (11.4 s), line 41 (9.8 s), line 67 (9.6 s), line 49 (9.5 s).
- Times below are from this scratch read, not the film.

## A. Spoken style (30 entries, 12 not met)
| ID | Result | Where, the words, how a listener would notice |
|---|---|---|
| F1 | met | No sentence without a verb |
| F2 | met | No announcer cue |
| F3 | met | "actually" and "fairly" are inside quotations |
| F4 | NOT MET | Line 48 (9:42): "Those chips aren't Google's own AI chip, the TPU. Broadcom says it has a long-term agreement to develop and supply future versions of that." One thought in two sentences; the listener has to work out why Broadcom has appeared |
| F5 | NOT MET | "dollars' worth" seven times: lines 8, 14, 27, 49 (twice), 55, and "dollars' worth of chips" in 27. In lines 8, 14 and 55 nothing says worth of what. "Marvell" is said 66 times |
| F6 | met | No list after a colon |
| F7 | met | Line 48's "Nvidia had paid for its stake. Google was offered a right..." is close, but the lengths differ |
| F8 | met | "a part-owner, a partner and a competitor" (line 71) is three true facts, used once |
| F9 | NOT MET | Line 71 (17:58): the education-only sentence falls between "all at once" and "In Taipei, Murphy said". The last thought is cut in two |
| F10 | NOT MET | Line 54 (12:25): two full dates and a side clause before anything happens. Line 36 (6:00): the five loss years. Line 49 (10:26): warrant, share count, percentage and price in one breath. The start is forgotten by the end |
| F11 | met | "we" is always the channel; "you" is the viewer |
| F12 | NOT MET | Line 48 (9:42 to 10:25): nine sentences, most of them separate facts. Line 43 (8:33 to 8:44): three unlinked facts. Line 40: "Marvell bet on custom, which means chips designed around..." is a trade word with its gloss. It sounds like notes |
| F13 | NOT MET | Line 67 (17:02): "So whichever reading is right, we think his bet is what gave Nvidia something to buy into, and that to keep it going he's handed over one piece of Marvell after another." Our main judgement is two claims chained by "and" |
| F14 | NOT MET | Different first words 0.38 (flag under 0.6): 18 sentences open "In", 17 "The", 11 "So". One flat run of 5. Length variation 0.45 is fine |
| F15 | NOT MET | Two self-answered questions where one is allowed: line 23 to 26 ("So who would want to run the company next?" / "Matt Murphy said yes.") and line 65. Lines 10, 23, 37 and 65 all use a "So why/who would" question |
| F16 | met | |
| F17 | met | 1 paragraph of 43 ends on a very short line |
| F18 | met | Three, all plain |
| F19 | NOT MET | Line 36 (5:55): "The accounts tell a slower story." Same shape as the listed "The data tells us". Mild |
| F20 | met | Sources and unnamed parties are said as such |
| F21 | met | "in many ways" is Murphy's phrase; the two moments to watch are concrete |
| F22 | NOT MET | "no reason for the cash" in line 10 and again in line 43. It sounds like a loop. "We work with everybody" returns on purpose |
| F23 | met | 0 per 1,000 words |
| F24 | NOT MET | Lines that mean nothing to someone who drifted: 48 "Some run AI, and others handle storage and memory", 50 "That's a ceiling", 56 "It's only two or three percent at each company" |
| F25 | met | |
| F26 | met | Lists of three or more are joined |
| F27 | NOT MET | Chapters 2 and 3: "he says", "by his count", "Murphy puts that at", "He's called it", "Murphy puts the price at", "Murphy later said". They are needed for the unconfirmed podcast rows, but the pattern is audible |
| F28 | met | 120 billion and 34.7 million are both spoken |
| F29 | met | No period said two ways; `ai_tells` list empty. "In November 2016, four months in" (line 30) gives a date and a time in the job, which are two facts |
| F30 | met | Sales are said as sold, never as received |

## B. Meaning (23 entries, 11 not met)
| ID | Result | Where, the words, how a listener would notice |
|---|---|---|
| M1 | met | |
| M2 | NOT MET | Line 54: "The whole market had been down, he said" is the analyst, with Murphy named two sentences before. Line 55: "It also came with a promise" and line 56: "That gives Nvidia a vote" follow a different subject. The listener guesses who or what |
| M3 | met | |
| M4 | met | |
| M5 | met | |
| M6 | NOT MET | Line 55 (13:20): "...into Lumentum, on that same list of networking competitors". The list seems to belong to the payment |
| M6b | met | |
| M7 | met | Line 50 turns twice ("That's a ceiling", "Even so") but holds together |
| M8 | met | The loyalty card is hedged ("a bit like") and fits |
| M9 | NOT MET | Lines 36 and 37: 2.68 billion lost, then 2.67 billion earned, about half a minute apart. Lines 57 to 61: 22 million shares, over 22 billion dollars, 22 percent, all within a minute. It sounds like a repeat or a slip |
| M10 | NOT MET | No control: said in lines 42, 56 and 57. The reveal ends on something already known |
| M11 | met | |
| M12 | NOT MET | Line 55: "that same list" points back over 12 minutes, to the hook. Line 53: "a far bigger piece" does not say of what |
| M13 | NOT MET | Line 43: "But the announcement gives no reason" turns against a sentence about Murphy. Line 48 opens on Google's right to shares, leaves it, and line 49 starts it again as news |
| M14 | NOT MET | Line 22 to 23: 2019, then "Back on 1 April 2016" (marked, but it deflates the founders' exit). Line 48 to 49: "By December 2026", then "In August 2026" with nothing marking the step back |
| M15 | NOT MET | Line 61 (15:17): "one unnamed customer" and "one unnamed distributor" are both heard as "a named", the opposite. Line 42 (8:03): "It isn't a loan" is heard as "It isn't alone". Line 57 (14:38): "That'd be" is heard as "That had be" |
| M16 | NOT MET | Line 57: "the joined company", then "more of Marvell" in the next sentence, for one company. Mild |
| M17 | NOT MET | Line 53: "AI is moving to light to connect its computers". AI has no computers; companies do. Mild |
| M18 | met | |
| M19 | met | Every chapter opens with a link |
| M20 | met | The setbacks have a cause or an attempt, or the voice says no cause is given |
| M21 | NOT MET | Chapter 5 only (lines 48 to 50, about two minutes): Marvell and Google act, and Murphy has one reported line. Met elsewhere |
| M22 | met | |

## C. Facts and numbers (20 entries, 2 not met)
The fact entries rest on `2026-12-31_fact_review_draft9.md` (PASS, 0 REAL). I read the words against them and did not re-check the sources.

| ID | Result | Note |
|---|---|---|
| N1 | met | "No reason" is said of the announcement only; Huang's answer is separate |
| N2 to N9 | met | One by one: wording not overstated (N2); periods right (N3); numbers sourced (N4); quotations sourced (N5); notes and script agree (N6); no hook overclaim (N7); reasons given to whoever gave them (N8); money flows named rightly (N9) |
| N10 | NOT MET | "its last full year" (lines 8, 49 and 60) has no year in the voice, and goes stale when the year to January 2027 is reported. Line 68's "are due to vote" goes stale after 9 February 2027. Nothing is wrong today |
| N11, N12 | met | `fact_diff` draft 8 to 9: 0 facts gone, 0 new, no Sources line changed |
| N13, N14 | met | The link between light and the timing (line 66) is offered as a reading; forecasts and "if" conditions are spoken |
| N15 | NOT MET | In the Sources list, not heard: two thin sources (enterprise value; no date for the next results), and the Amazon vesting wording is not quoted (scorecard, Facts) |
| N16 | met | KNOWN-WRONG empty |
| N17 | met | "Just buy something from us" is said not to be about the investment |
| N18 | met | "we think his bet is what gave Nvidia something to buy into" is called ours |
| N19, N20 | met | No widened filing words or unsupported "record" found by the fact review |

## Would a viewer be misled?
No. The nearest is "unnamed" (line 61). The written words are right, the next lines and the card NEITHER NAMED correct the ear, and the voice can prevent it.

## Would fix if the script were open (most noticeable first)
1. Line 48: rebuild the paragraph as one joined thought, start from the order for chips, and give Murphy something to do (F4, F12, M13, M21).
2. Lines 56 and 57: say "no control" once, and speak fewer share counts (M10).
3. Line 30: give the bet its own moment. "Murphy also chose where the company would go next, the data centre" tells the film's central decision as an afterthought (no A, B or C entry).
4. Line 8: "about a quarter of the 8.2 billion dollars' worth Marvell sold" is hard to follow in the second sentence of the film (F5).
5. Line 54: "That put Lumentum's price at about 52 billion dollars" never says that the price moves with Marvell's shares (R16). Split the date sentence before it (F10).
6. Line 43: join the last three sentences and drop the repeated "no reason" (F12, M13, F22).
7. Line 55: say that Lumentum is on Nvidia's list, and what Nvidia promised to buy (M6, M12).
8. Line 61: "a customer it doesn't name" and "a distributor it doesn't name" (M15).
9. Line 71: move the education-only sentence out of the last thought (F9).
10. Lines 36, 37, 57, 60 and 61: separate the 2.68 and 2.67, and the three 22s (M9).
11. The rest, small: F13, F14, F15, F19, F24, F27, M2, M14, M16, M17, N10.

## Can be covered without a script change
On-screen items go into the scene plan, not into script.md's picture notes, which stay frozen. Any new on-screen words need a ledger row and the usual checks.

**For the voice-producer**
| Line | Do |
|---|---|
| 61 | Stress the first syllable, "UN-named", both times. Refuse a take heard as "a named" |
| 42 | A clear "a LOAN", with a small gap before it |
| 57 | A full, clear "That'd be"; small pauses round 4.5, 12.9 million and 34.7 million |
| 54 | Breathe after "began" and after "20 November 2026"; a longer pause after "51 percent" |
| 36 | Breathe after "in a row" and before "about 2.68 billion" |
| 30 | A full pause before "Murphy also chose", then slower: this is the turning point |
| 43 to 44 | A pause before "But the announcement", and lift on "Huang" |
| 48 | Voice from "Those chips" to "storage and memory" as one passage, with weight on "aren't" and "alongside" |
| 71 | A pause and a lower, plainer tone for the education-only sentence, then a pause before "In Taipei" |
| Names | Test lines for Sehat, Sutardja, Weili, Pantas, Seagate, Cavium, Inphi, Avera, Hurlston and Lumentum: the recogniser misheard all of them |

**For the art-director**
| Line | Do |
|---|---|
| 8 | Hold the to-scale $8.19B card with SALES and the year on it through the whole sentence (also N10; same tag at 49 and 60) |
| 30 | Give the bet its own picture before the quote, not the tail of the job-cuts scene |
| 36 and 37 | Red for the five-year loss and green for the one-year profit, both labelled, on screen together |
| 48 | Keep one diagram on screen: TPU in the middle with BROADCOM on it, MARVELL's chips round it |
| 54 | Show the swap, 1 LUMENTUM SHARE = 4.5 MARVELL SHARES, beside the falling price as "52 billion" is said |
| 55 | Mark Lumentum on the competitor list as it is named; have the purchase promise say ADVANCED LASER COMPONENTS (c39) |
| 56 and 57 | Leave the control point to the MEANS lines; keep each share count up long enough to read |
| 61 | NEITHER NAMED on screen from the first "unnamed" |

## Against the round 6 scorecard's 7 REAL findings
| Scorecard | Mine |
|---|---|
| 1 Google paragraph | Same: F4, F12, M13, M21 |
| 2 No control, twice, among share counts | Same: M10 |
| 3 The bet as an afterthought | Same, from the read; no A, B or C entry covers it |
| 4 "dollars' worth" | Same: F5 |
| 5 The list, and the promise to buy | Same: M6, M12 |
| 6 The bare 52 billion | Same, from the read; it is R16, outside A, B and C |
| 7 Three unlinked facts, "no reason" again | Same: F12, M13, F22 |

All seven are confirmed. Not in the scorecard: "unnamed", "a loan" and "That'd be" as heard (M15); the three 22s (M9); the second self-answered question (F15), where the scorecard counted one; F19, F13, M2, M16, M17 and N10; the unmarked step back at lines 48 to 49 (M14); and the 18:10 length. The scorecard's Lumentum rebuttal (its finding 15) stays on screen only, as it says.

Suggestion: NEW. A cheap spoken pass of the whole script, heard back by speech recognition, before the first cold review. It took about ten minutes, and it caught "unnamed", which six review rounds on the page did not report.
