# Story outline: SpaceX, told from its own filings (working title; title A is still Albert's to pick)   (gate 1b: story-editor, 18 Dec 2026, revision 2: a revenue-growth thread added for Albert's 00:57 ET note "Have we included revenue numbers and growth 7 chapters is fine too"; revision 3, 18 Dec 2026: the outline cold read's REAL findings F1-F3 fixed, 7 chapters kept as Albert approved, see "Revision 3" at the end; still BEFORE any script sentence)

Built only from `claims.yaml` (c01-c97; x01-x03 are never used), with a row id beside every number. Albert's direction
(17 Dec 2026 23:06 ET, chat): "SpaceX, told as a company story from its own filings to present day lets also include its
expansion plans and business growth etc etc". His standing direction: a documentary that starts with how it all began, gives
the key moments and milestones, setbacks and achievements with specific details, and is useful, insightful, captivating and
engaging while telling a powerful story.

**Spoken figures** means amounts, percentages, multiples, counts and distances. Years and dates do not count. A chapter has at
most three. "Screen" means the figure is shown with its source line while the voice says something else.
**OURS** means our own arithmetic (`kind: own`, worked out again by `research/own_sums.py`). It is said as "our arithmetic".

## The original angle in one line (what only we worked out, from the filings alone)
**Who pays for SpaceX has changed three times: NASA paid only when a step worked (c10). From 2020 Starlink's customers paid,
and by 2026 Starlink covered the running losses of the rockets and of AI together (c66). Since June 2026, shareholders and
lenders pay for the building, which runs about $10 billion a quarter ahead of what the business brings in (c77).**

How this differs from the two earlier videos (never reuse a storyline):
- The pilot is about Buffett's insurance float.
- NVIDIA is about a company paying first for its next buyer, "three bets".
- This video is about **who funds the company**, and how that funder changed. It does not tell a run of bets.

## Type and structure choices (codebook v1, `research/structure/codebook.yaml`; copied to `metadata.json` `structure`)
| Field | This video |
|---|---|
| type, blueprint, version | A (company story) · `channel/blueprints/1-company-stories.md`, **version 1** |
| hook_type | **big_number**: $19.6 billion spent on building in one quarter (c71), more than the $14.6 billion SpaceX took in (c51) |
| order | **now_then_back**: a 30-second open on the third quarter of 2026 and a 30-second money picture, then 2002 to December 2026 in time order |
| chapters, and where the main turn lands | **7** chapters plus the open and an ending. Main turn (the flip, chapter 3's last beat) at about 6:35 of 13:46 spoken = **48%** (revision 3: times now follow the word budget at 155 words a minute) |
| ending_type | **answer_callback**: the main question answered in one sentence, then the 2006 NASA line (planted in chapter 1) beside the 2026 IPO line |
| title_formula, minutes | not chosen yet (the three options are below; Albert picks) · **about 14 minutes**: 13:46 spoken (about 2,135 words at 155 a minute), about 14:05 with the end card |
| **The one planned change from the blueprint, and why** | **The "history parallel" beat (another company that did this before, blueprint 12:30) is replaced by a chapter on SpaceX's own expansion plans and growth, in the company's own words (chapter 6).** Why: Albert asked for the expansion plans and business growth. The ledger has no other company's figures, so a parallel would need new rows and would push the plans out. The blueprint's grade is D, so one reasoned change is welcome. |

**Not counted as a change:**
- The money-in / money-out picture stays where the blueprint puts it, before any history (0:30). Video 2 moved it later, so
  this video gives the other half of that comparison.
- The blueprint's "hidden risk" twist is chapter 5's gap between what the business brings in and what it spends on building.
- Its "other side" beat is chapter 7.
- The ending's dated "what to watch" lines sit inside the close, as the spine asks.

## Promise and questions
- **Package promise:** the whole story from the first failed rocket to December 2026, told only from SpaceX's filings and
  NASA and FAA records, ending with where the money goes now and what SpaceX says it is building next.
- **The main question, said by 0:30:** "So who has paid for SpaceX at each step, from that first failed rocket to today, and
  what is all this money now building?"
- **The wrong idea most viewers hold:** that SpaceX lives on its rockets. Chapter 3 corrects it. By 2025 the rocket business
  was losing money while it paid for Starship research, and Starlink earned the profit (c27, c34, c29).
- **A second question, opened in the money picture:** "Which of the three businesses pays for the others?" Chapter 3 answers it
  for 2025; chapter 5 shows the 2026 evidence and the ending says the answer (revision 3, F2).

## Opening (0:00-0:50, about 130 words)
| Time | Beat | Spoken figure | Screen only |
|---|---|---|---|
| 0-10 s | **Hook (big number).** In the three months to 30 September 2026, SpaceX spent **$19.6 billion** on building (capital spending), more than the **$14.6 billion** it took in from customers that quarter (c71, c51). | $19.6 billion (c71) · $14.6 billion (c51) | "Capital spending, by segment" (c70, c71). "Building" is our plain word for capital spending; the release gives it by business only, so do not list what was built. |
| 10-20 s | **The contrast.** In March 2006, on an atoll in the Pacific, its first rocket failed **about 30 seconds** after lift-off (c03). | about 30 seconds (c03; **the only time this figure is spoken**, revision 3, F3) | Kwajalein Atoll, March 2006 (month and year only) |
| 20-30 s | **The main question,** out loud (above). No roadmap is read out as a list. | none | "From SpaceX's own filings, NASA and the FAA" (the credibility line) |
| 30-50 s | **The money picture (blueprint 0:45, kept; about 20 seconds).** Three businesses: rockets, Starlink internet, and AI. In that quarter the rockets were about one dollar in eight of sales, Starlink about a third, and AI about half (c65, c64). Then the second question: "which one pays for the others?" | none (the shares are said in words, not as percentages) | 12% · 36% · 52% as three bars (c65, c64; OURS) |
The open holds back the rival's "rockets lost $7 million" beat (gate-1 report, rival 1): Q3's -$7 million (c55) is screen only, in chapter 5.

## Chapters
| # | Chapter (time) | Turn (from -> to) | Bridge line in (M19) | Last line + its new picture (P20) | Opens question (re-hook) | Spoken figures (ids) |
|---|---|---|---|---|---|---|
| 1 | **Paid only when it worked** (2002-Sep 2008) · 0:50-3:02 | A young company signs a NASA deal that pays only for success -> three attempts fail, then the fourth reaches orbit | (the rewind) "To see how that happened, go back to 14 March 2002, when Space Exploration Technologies was incorporated, with Elon Musk as its founder." (c01, c02) | "On 28 September 2008, on the fourth try, Falcon 1 reached orbit." Picture: a timeline with three red crosses and one green tick (c06) | Orbit is not a customer, so who will pay? | $278 million (c10) · about 300 km (c04) (revision 3, F3: the first flight is "the rocket we began with", no number) |
| 2 | **A customer, then a rocket that comes back** (Dec 2008-2020) · 3:02-4:31 | A rocket that worked once -> a NASA delivery service, then a rocket that lands and flies again | "But reaching orbit once pays no wages. A customer does, and a few months later NASA became one." (c12, its words "only a few months after") | "By 2026, one Falcon 9 first stage had flown 34 times." Picture: one booster with 34 flight marks (c16) | So what do you do with a rocket you can fly again and again? | $1.6 billion (c13) · 12 flights (c13) · 34 times (c16) |
| 3 | **The dish pays** (2019-2025) · 4:31-6:35 | A rocket company -> a satellite-internet business whose profit pays while its rockets lose money (**the flip, 48%**) | "Its answer started in 2019, when SpaceX launched its first Starlink satellites, internet from space, and in 2020 it switched the service on for customers." (c18) | "In 2025 Starlink made $4.4 billion from operations, while the rocket business, paying for Starship, lost money." Picture: two 2025 bars, Starlink +$4.4bn in green and rockets -$657m in red (c29, c27) | Then why did SpaceX still need outside money? | $3.9 billion -> $11.4 billion (c30, c29; one pair) · $4.4 billion (c29) · $3.0 billion (c34) |
| 4 | **A bigger bill, and the public pays** (2025-Jun 2026) · 6:35-8:37 | The dish can pay for the rocket -> a third business costs more than the dish earns, so SpaceX goes public | "But the prospectus SpaceX published in June 2026 held a third business, and it cost more than the dish earned." (c44, c35, c31; the 424B4 is dated 11-12 Jun, c36) | "On 15 June 2026 the deal closed, and about $85.7 billion of new cash arrived." Picture: our three-figure step, base deal $75.0bn -> $86.25bn with the extra shares -> $85.7bn received (c36, c62, c38) | What did it do with the money? | $6.4 billion (c31) · $12.7 billion (c32) · $85.7 billion (c38) |
| 5 | **The third quarter of 2026: where the money went** (Jul-Sep 2026) · 8:37-10:29 · **CLIMAX** | "The IPO money is a cushion" -> the business now covers its running losses from inside, but the building runs about $10 billion a quarter ahead of what the business brings in, and the cash pile falls by about as much (evidence only; who pays is said in the ending, revision 3, F2) | "So by the end of June SpaceX held about $100 billion in cash and marketable securities, and the next quarter shows what it did with it." (c78, c79; the CFO's words in c82 note) | "For every dollar the AI business brought in that quarter, SpaceX spent about $2.18 building it." Picture: three bars of building spend per dollar of sales: Starlink 0.29, rockets 0.91, AI 2.18 (c73) | What is all that building for? | $705 million (c66, OURS) · about $10 billion (c77, OURS) · $2.18 (c73, OURS) |
| 6 | **What SpaceX says it is building** (Aug 2026 onward; plans to 2029) · 10:29-12:06 · **the planned change** | Sales growing fast, but spending growing faster -> three things the filings say the spending buys: work already signed, a bigger rocket that flies Starlink, and computers in orbit (revision 3, F1: three items, the rest on screen) | "But SpaceX does not spend like this without a plan, and its filings say what the plan is, and how much work is already signed." (c39, c83) | The prospectus's own words: "We expect to begin deploying our orbital AI compute satellites as early as 2028." Picture: a satellite drawn in dashed lines, a plan and not a result (c90) | Is that a strength or a risk? | $13.7 billion -> $27.1 billion (c99, c98; one pair) · $28.4 billion -> $63.0 billion (c84, c83; one pair) |
| 7 | **What could go wrong, in the filings' own words** (Oct-Dec 2026) · 12:06-13:14 | A growth story told in SpaceX's own plans -> the same filings name what could go wrong, and a merger with Tesla is weighed and then dropped -> SpaceX goes on "stand-alone", with three questions its filings leave open (revision 3: a real turn) | "But the same filings also list what could go wrong." (c41) | "What the filings do not say: who that one customer is, how the IPO money is split, and why the Tesla talks ended." Picture: three open boxes on a filing page, each holding one question (c23, c39, c49) | So, who has paid for SpaceX? | 20.9% (c23) · 82.3% (c40) · 35 against 44 launches (c97; one pair) |
| - | **Ending** · 13:14-13:46, then the end card 15-20 s | the main question is answered | (from chapter 7) "So, who pays for SpaceX?" | NASA's 2006 line beside the IPO's 2026 line (c10, c39) | none | none new |

**The revenue-growth thread (revision 2; one chart that grows across four chapters).** A viewer should be able to say how
big SpaceX's sales are, how fast they grew, and which business grew. It is told in three places, plus the opening:
| Where | What the viewer gets | Spoken (counts in that chapter's three) | Screen only |
|---|---|---|---|
| Open (0-10 s) | the latest quarter's sales | $14.6 billion (c51) | - |
| Ch. 3, beat 3 (just before the flip) | **the business grows, 2023-2025, by segment** (SpaceX's own businesses, before xAI) | Starlink $3.9bn -> $11.4bn (c30, c29; one pair) | Chart by year: Starlink sales $3.9bn / $7.6bn / $11.4bn (c30, c29); Starlink operating income $0.47bn / $2.0bn / $4.4bn (c30, c29); rockets sales $3.6bn / $3.8bn / $4.1bn (c28, c27); "2.9 times" (c68, OURS) |
| Ch. 4, beat 1 (right after the recast line, said once) | **the group total**, now with xAI and X counted in | none new (the voice says "sales grew every year, but in 2025 the group lost money from operations", c26) | Group sales $10.4bn / $14.0bn / $18.7bn (c25, c24; labelled "recast to include xAI and X", c44); "1.8 times in two years" (c69, OURS); AI's 2025 sales $3.2bn (c31); about 34% a year (c112, OURS) |
| Ch. 5, beat 1 | **the present day**: the quarter and the nine months | none new (the chapter's three stay $705m, about $10bn, $2.18) | Q3 $14.6bn, up 161% from $5.6bn (c51); the mix as the opening's bars (c64, c65) |
| Ch. 6, beat 0 (opens the chapter) | **growth against spend**: sales almost doubled, building spend rose about three and a half times | $13.7bn -> $27.1bn, nine months 2025 -> 2026 (c99, c98; one pair) | Building spend, nine months: $13.8bn -> $48.1bn (c107, c106); "3.5 times" (c119, OURS); "sales +97%" (c115, OURS); by segment, nine months 2026 vs 2025: Starlink $12.8bn vs $8.2bn (c102, c103; +57%, c117), AI $10.9bn vs $2.3bn (c104, c105; 4.8 times, c118), rockets $3.3bn vs $3.3bn (c100, c101; +2%, c116). Revision 3: the nine-month segment view moves here from ch. 5 (said once, where the pair is spoken). |
Why the group total waits for chapter 4: the 2023-2025 group figures include xAI and X (c44), which the story meets only in
chapter 4. Chapter 3 therefore shows SpaceX's own segments; chapter 4 adds the group line straight after the recast sentence,
so the recast is still said once.

**Where the three "after watching" lines are delivered.** brief.md does not have them yet: these three are proposed, for the
showrunner or scout to put in brief.md.
1. How SpaceX makes its money today, how fast each business grew, and which business pays for which -> the money picture,
   chapter 3 (2023-2025 growth and 2025 profit), chapter 4 (the group total), chapter 5 (2026) and chapter 6 (growth against
   spend).
2. How it got here, each step dated: the failed launches, the NASA deals, reusable rockets, Starlink, xAI and the IPO ->
   chapters 1 to 4.
3. What it is spending on and planning next, what is signed and what is only planned, what could go wrong and what the filings
   do not say -> chapters 5, 6 and 7.

**Our own data (the exhibit):**
- **The segment chart, chapters 3 to 6 (the revenue-growth thread above).** It has 2023-2025 by segment (c27, c28, c29, c30,
  c31), the recast group total (c24, c25), Q3 2026 by segment (c52-c56), the nine months against a year earlier (pending R6),
  and capital spending by segment (c32, c70, c71); the nine months against a year earlier now have rows (c98-c107, c115-c119).
- **The dated timeline, chapters 1, 2 and 4.** It is built from FAA, NASA and SEC records (c01, c03-c07, c09, c12, c14-c18,
  c35, c37).
- Chapter 7 brings the timeline back.

**Our own sums (each shown step by step):**
- money picture: c64, c65;
- chapter 3: c68 on screen (Starlink 2.9 times);
- chapter 4: c69 on screen (group 1.8 times); **c62** (it settles "75 against
  86": $75.0bn base, c36; $86.25bn gross, c62; $85.675bn net, c38) and c63 on screen;
- chapter 5: **c66** (the climax sum, equal to the filing's own total), **c76 -> c77**, c82, c72, **c73**;
- chapter 4: c112 (34% a year) on screen;
- chapter 6: c115 (+97%), c119 (3.5 times), c116-c118 (by segment), and c85.

**Midpoint flip (48%):** the rocket company had become a satellite-internet business that builds its own rockets. Starlink made
$4.4bn in 2025 while the rocket business lost money paying for Starship (c29, c27, c34).
**Climax:** chapter 5 shows the evidence: $705m left over in nine months once Starlink's profit met the other losses (c66), and
building about $10bn a quarter beyond what the business brought in (c77), with the cash pile down by about as much (c82). The
words "who pays" (Starlink's customers; shareholders and lenders) are said only in the ending (revision 3, F2).
**Fair counterpoint (R5):** chapter 7 gives the good news in one sentence, then what could go wrong, from the filings alone. No
outside opinion is quoted, because none has a row.

## Chapter detail (**bold** = spoken figure; any other number is screen only)

### Chapter 1. Paid only when it worked (2002-Sep 2008) · about 2:12, 340 words
Setbacks are told as attempts, with the cost (M20).
1. **Start.** SpaceX was incorporated on 14 March 2002 in Delaware (c01). Musk is its founder, and is today its CEO, chief
   technical officer and chairman (c02; say "today", because the row dates from 2026).
2. **Attempt one, March 2006, Kwajalein Atoll.** This is the rocket we began with: the voice says so and gives no figure (the
   "about 30 seconds" of c03 is spoken once only, in the hook; revision 3, F3). The FAA put the failure down to a fuel leak (c03).
   Cost: no orbit, on the first try. Say the month and year only (c03 note).
3. **The deal, August 2006.** NASA signed its first funded commercial cargo agreement (COTS) with SpaceX on 18 August 2006 (c09).
   It was worth **$278 million**, "to be paid in increments upon successful milestone completion" (c10).
   **PLANT for the ending:** NASA paid only when each step worked. Put the quoted words on screen.
4. **Attempt two, March 2007.** It climbed to **about 300 km**, then a control fault on the second stage stopped it reaching orbit
   (c04). Cost: still no orbit, a year later.
5. **Attempt three, August 2008.** The spent first stage hit the second stage after separation (c05). Cost: a third failure in
   two and a half years.
6. **What it was like inside.** Gwynne Shotwell, now SpaceX's president, later told NASA: "I was focused on keeping the company
   alive, keeping people paid while we were struggling" (c08). The book gives no year, so do not date the quote. **Never say
   "nearly bankrupt" (c08 note).**
7. **The fourth try, 28 September 2008.** After three failed attempts, Falcon 1 reached orbit (c06). The FAA called it the first
   orbital flight of a privately developed liquid-fuelled rocket (c07). This is the last line and picture.

### Chapter 2. A customer, then a rocket that comes back (Dec 2008-2020) · about 1:30, 230 words
1. **The customer.** On 23 December 2008, "only a few months after" that flight, NASA gave SpaceX a cargo contract worth **$1.6
   billion** for **12 flights** to the space station with its Dragon capsule (c12, c13). One line keeps the "who pays" thread
   moving (cold read F8): NASA now paid for deliveries, not for milestones (c13 against c10).
2. **Screen:** in all, NASA paid SpaceX $396 million under the earlier milestone deal (c11).
3. **Milestones, one line each:**
   - Falcon 9 first flew on 4 June 2010 (c14).
   - On 25 May 2012 Dragon berthed at the station, the first commercial spacecraft to carry cargo there and back (c15).
   - From 2020 it flew people; screen: 78 crew members from 20 countries by March 2026 (c17).
4. **The landing.** In December 2015 SpaceX landed a rocket that had been launched to space back on Earth. Say "what many
   deemed impossible" as SpaceX's own words (c16 note).
5. **Flash-forward, marked as one ("by 2026"), for M14:**
   - one first stage has flown **34 times** (c16);
   - screen: over 540 of about 650 orbital launches were on reused rockets (c19).

### Chapter 3. The dish pays (2019-2025) · about 2:15, 320 words · THE FLIP
1. **Starlink.** First satellites launched in 2019, service switched on in 2020 (c18).
   Screen: about 9,600 satellites and 10.3 million subscribers in 164 markets by March 2026 (c21).
2. **Scale.** In 2025 SpaceX flew 170 missions and, by its own figures, launched over 80% of the world's mass to orbit (c20;
   screen, said as the company's claim).
3. **The business grows: the revenue chart beat (segment figures, 2023-2025).** A short chart that builds year by year.
   - Starlink's sales went from **$3.9 billion to $11.4 billion** in two years (c30, c29; one spoken pair). Screen: $7.6bn for
     2024 (c30) and "2.9 times" (c68, OURS).
   - Its profit grew faster than its sales. Screen: operating income $0.47bn, $2.0bn, $4.4bn (c30, c29). In 2025 it made
     **$4.4 billion** from operations (c29).
   - The rocket business barely grew. Screen: $3.6bn, $3.8bn, $4.1bn (c28, c27). In 2025 it lost $657m (c27 screen) while it
     paid **$3.0 billion** for Starship research (c34).
   - No group total here: it includes xAI and X (c44), which arrive in chapter 4.
4. **The flip (our framing, said as ours):** the rocket company had become a satellite-internet business that builds its own
   rockets. This is the last line and picture (the two bars). It corrects the misconception.
   Do not say Starlink's share of group revenue (61%, c67) here: that total includes xAI, which arrives only in chapter 4.

### Chapter 4. A bigger bill, and the public pays (2025-Jun 2026) · about 2:00, 315 words
1. **The third business.** On 2 February 2026 SpaceX bought xAI, which owned X, formerly Twitter (c35). Its filings then recast
   every past year to include xAI and X, because the companies were under common control (c44). **Say this once, in words and on
   screen:** from here on, "SpaceX's 2025 figures" mean the combined group.
   **The group line joins the chart (screen only):** group sales $10.4bn in 2023, $14.0bn in 2024, $18.7bn in 2025 (c25, c24),
   labelled "recast to include xAI and X"; "1.8 times in two years" (c69, OURS); "about 34% a year" only once row R6 exists.
   Voice, no figure: the group's sales grew every year, but in 2025 it lost money from operations (c26).
2. **The bill.** In 2025 the AI business had $3.2bn of sales (screen) and lost **$6.4 billion** from operations (c31). That is
   more than the $4.4bn Starlink made (c29, recalled on screen). The group lost $2.6bn from operations (c26 screen). Of the
   $20.7bn spent on building in 2025 (c33 screen), **$12.7 billion** was for AI (c32).
3. **Going public.** The shares were priced at $135 (c36). The IPO closed on 15 June 2026 with 638,888,888 shares, including
   every extra share the underwriters could buy (c37).
   **Our step on screen:**
   - $75.0bn was the base deal the press reported (c36);
   - $86.25bn is the total with the extra shares, before costs (c62, OURS);
   - **$85.7 billion** is what SpaceX actually received (c38).
   Never say "the largest IPO ever" (x01).
4. **What the money is for**, in the prospectus's words: AI computing first, then launch, satellites and general purposes, with
   no amounts given for each (c39).
5. **Screen:** $25bn of bonds sold on 26 June 2026, to repay a bridge loan (c45, c46, c63 OURS).

### Chapter 5. The third quarter of 2026: where the money went · about 1:52, 290 words · CLIMAX
**Revision 3 (F2):** this chapter shows the evidence and never says who pays. No sentence here has a payer as its subject with
"pays" or "paid for" ("Starlink pays...", "shareholders pay..."); the payers are named only in the ending.
1. **Sales.** $14.6bn in the quarter, up 161% from $5.6bn a year earlier (c51; recalled from the hook, so screen).
   The mix is the opening picture again (c64, c65). Voice, no figure: AI's sales grew fastest, Starlink's kept climbing and the
   rockets' stood still. (The nine-month comparison is chapter 6's, revision 3.)
   Screen: the rocket business lost $7m (c55). That figure was the rival's beat; we only show it.
2. **The running costs (our sum).** Over the nine months to September, Starlink made $5.2bn from operations; the rockets lost
   $1.2bn and AI lost $3.3bn (screen). Put together, **$705 million** was left, which matches the filing's own total (c59, c60,
   c61, c66 OURS, c58).
   Screen only (revision 3b, N1; spoken once, in ch. 7 beat 1): AI made an operating profit in the third quarter for the first
   time in the figures SpaceX has published, after $1.2bn of share-based pay for Cursor, an AI coding company SpaceX bought in
   August, in its costs (c57, c47). The voice says nothing about it here; the words it would have used go to walking through
   the $705m sum, so the chapter stays at 290 words and no time changes.
3. **The building (our sum).**
   - The quarter's building spend was $19.6bn, 84% of it on AI (c71, c72; recalled, so screen).
   - Cash from the business was $9.6bn (c76 OURS, screen).
   - The gap was **about $10 billion** (c77 OURS).
   - The check: cash plus marketable securities, the money raised in June among it, fell by $10.15bn in the quarter (c82 OURS,
     screen; c78, c79, c80, c81). The voice: "and the cash pile fell by about as much".
   **Never say "cash fell from $93.5bn to $51.3bn" (c80 note).**
4. **Per dollar.** For every dollar of AI sales, SpaceX spent **$2.18** building (c73 OURS). Screen: Starlink $0.29, rockets
   $0.91. This is the last line and picture; the re-hook is "What is all that building for?"

### Chapter 6. What SpaceX says it is building · about 1:37, 250 words · THE PLANNED CHANGE
Everything here is said as SpaceX's plan or expectation ("SpaceX says...", "aims"), never as our prediction.
**Revision 3 (F1):** the tension, then three plan items, one per picture. The voice tells them as one line of thought (signed work
pays for itself; the rocket carries the dish; the AI spend points to orbit), never as a list. Everything else is on the item's
screen panel, at most three lines a panel, not read out.
0. **Growth against spend (the tension; opens the chapter, after the bridge).** In the first nine months of 2026, sales almost
   doubled, from **$13.7 billion to $27.1 billion** against the same months of 2025 (c99, c98; one spoken pair). Spending on
   building grew faster. Screen: $13.8bn -> $48.1bn over the same months (c107, c106), "about 3.5 times" (c119, OURS) and
   "sales +97%" (c115, OURS); the segment bars from the growth-thread table. Then: what is that spending meant to buy?
1. **Work already signed.** The backlog, work contracted but not yet done, grew from **$28.4 billion** at the end of 2025 to
   **$63.0 billion** at the end of September 2026 (c84, c83).
   Panel: 2.2 times (c85, OURS); about 67% expected within a year (c83); $14.1bn of cloud contracts signed in Q2 (c96).
2. **A bigger rocket that flies the dish.** Starship Flight 14, in the third quarter, was its first orbital flight and its first
   paying mission, carrying the new, bigger Starlink satellites (c87; the release gives no date; say no count).
   Panel: 26 Starlink V3 satellites (c87); V3 designed for 100 tonnes, aiming to cut the cost to orbit by 99% or more (c88);
   Starbase, Louisiana, first launch aimed for 2029 (c91).
3. **Computers in orbit.** Most of the building money goes to AI (recalled from ch. 5, no figure), and the plan ends in orbit:
   orbital AI computing satellites "as early as 2028" (c90). This is the last line and picture.
   Panel (before the last line): a lease for AI chip equipment of up to $51.3bn at about 8.28% (c50); 1.7 GW of computing
   (c94); Terafab, a chip plant, "Texas announced" a first phase of more than $16.8bn (c92).
**Taken out of the voice in revision 3:** Cursor (now a screen note in ch. 5, c47; never "paid $60bn in cash"), subscribers and
revenue per user (c86: said in words in ch. 7), the spectrum deal (c95: the ending's "what to watch"), Terafab's terawatt quote
(c93), the Apollo lease's spoken $51.3bn (c50: panel only).

### Chapter 7. What could go wrong, in the filings' own words (Oct-Dec 2026) · about 1:08, 175 words
**Revision 3 (F1, and cold read F4):** a real turn, not a balance sheet. Setback: the filings' own warnings. Decision: a board
committee weighs a merger with Tesla. Result: no deal; SpaceX goes on "stand-alone", and three questions stay open. Keep the
filings' own words.
1. **The good news, one sentence, no spoken figure (R5).** Starlink's quarterly profit kept growing and AI turned its first
   profit in the published figures. Screen: Starlink Q3 operating profit $2.4bn against $1.2bn a year earlier (c56); AI's first
   profitable quarter (c57); backlog 2.2 times (c85).
2. **The setback: what the filings themselves warn of.**
   - One customer the filing does not name was **20.9%** of 2025 revenue (c23; never guess who).
   - Musk holds about **82.3%** of the votes, and the prospectus itself lists dependence on him as a risk (c40, c41).
   - SpaceX flew **35** launches in the quarter against **44** a year before (c97, note).
   - In words, no figure: Starlink's subscribers grew while what each one pays fell (c86).
3. **The decision and its result (dated, no more than the 8-K says).**
   - On 20 October a board committee was formed to weigh combining with Tesla (c48).
   - On 7 December the parties were "unable to reach agreement on price and other terms", the committee was dissolved, and SpaceX
     goes on stand-alone (c49, its note's words "stand-alone strategy and mission").
   - Screen: the 180-day lock-up's last release was 8 December; share counts "up to", no dollar figure (c42; never the press's
     $102bn, x02).
4. **The last line: what the filings do not say.** Who that one customer is (c23), how the IPO money is split between its uses
   (c39), and why the Tesla talks ended, beyond "price and other terms" (c49). Picture: three open boxes on a filing page.
   Screen footnote only: no SpaceX figure for Terafab (Texas gave it, c92); no date for Flight 14 (c87 note).
   Re-hook into the ending: "So, who has paid for SpaceX?"

### Ending · about 0:33, 85 words, then the end card
**Revision 3 (F2):** the only place the main question is answered out loud.
1. **The answer in one sentence (the scriptwriter words it):**
   - first NASA paid, and only when each step worked;
   - from 2020 Starlink's customers paid, and by 2026 Starlink covered the running losses of the rockets and AI;
   - since June 2026 shareholders and lenders have paid for the building, ahead of plans the filings call expectations (c10,
     c66, c77, c90).
2. **Dated "what to watch" (one breath):**
   - 12 June 2027, when all of Musk's shares leave lock-up (c43);
   - the first half of 2027, when a deal to buy airwaves for Starlink's phone service is due to close (c95; first mentioned here
     since revision 3);
   - the next quarterly results, whose date SpaceX has not yet announced (c51 note; check before upload).
3. **Last image (the callback to chapter 1's plant):** NASA's 2006 words, "to be paid in increments upon successful milestone
   completion" (c10), beside the prospectus's 2026 words, "to fund our growth strategy" (c39). Say them once, with no comment.
4. Then "Educational only. Not investment advice." and the end card. There is no recap, no moral and no forecast.

## SCENES (a place and a time from a row)
- **Kwajalein Atoll, March 2006 / March 2007 / August 2008 / 28 September 2008** (c03-c06). Give month and year only, apart from
  the fourth flight (NASA gives 28 September). Draw the atoll and the launch, with no photo likeness.
- **The space station, 25 May 2012:** Dragon berthing (c15).
- **Not scenes:** Shotwell's quote has no date or place (c08). The 2001 Moscow trip has no primary row (x03): it is never used.

## Different from the rivals (R4, R9; gate-1 report section 4)
- **The rival "How They Make Billions" (1.42M views) already uses "35 launches, rockets lost $7M, $14.5B".** We do not open on
  it. The -$7m is screen only in chapter 5.
- **We add what that rival does not have:**
  - the dated story with setbacks told as attempts (chapters 1-2);
  - who pays, worked out as our own sum (c66);
  - the cash and building view (c77, c82, c73);
  - the backlog and the plans (chapter 6);
  - the Tesla talks' end and the lock-up (chapter 7);
  - what the filings do not say.
- **Never reused:** "three machines", "It's Not Rockets", the Moscow trip. "Not rockets" never goes in a title.

## Title options (for Albert; not linted here: `title.py` could not be run in this session)
All three fit his scope: the story to the present day plus growth, not only the IPO. Each number has its row. None uses
"largest IPO ever" (x01), "nearly lost / nearly bankrupt" (c08 note) or the rival's "It's Not Rockets".
1. **"The ENTIRE History of SpaceX in 14 Minutes"**: a lead formula in CONTENT_GUIDE section 3, and it fits the documentary.
2. **"SpaceX: 3 Failed Launches to a $63 Billion Backlog"**: the story's two ends (c03-c05, c83); setback to growth.
3. **"Who Really Pays for SpaceX? The Story in Its Own Filings"**: the spine as a question (c66, c77).
**M21 warning:** the gate-1 report's titles put Musk as the actor ("How Elon Musk Built...", "How Elon Musk Nearly Lost SpaceX
in 2008"). The ledger has no row of Musk's dated words or actions at any turning point, only his titles (c02), his votes (c40),
the risk factor (c41) and the lock-up (c43). With his name in the title, M21 fails unless the source-researcher adds such rows.
The 2008 title also implies "nearly bankrupt", which c08's note forbids. The thumbnail rule (the person's name on both) is the
packaging stage's question. Our view: these three titles keep the company as the main character.

## Checks before writing (story-editor, manual: no shell in this session, see the handoff)
- [x] Every chapter turns (from -> to named) and has at most three spoken figures. Chapter 7's "35 against 44" counts as one pair;
      so do chapter 3's "$3.9bn to $11.4bn" and chapter 6's "$13.7bn to $27.1bn" (revision 2). Revision 3: ch. 1 has two
      ($278m, 300 km), ch. 6 two pairs (no spoken $51.3bn).
- [x] No figure is spoken twice and the main answer is spoken once (revision 3: "about 30 seconds" in the hook only; the payers
      named in the ending only).
- [x] Revenue and growth (revision 2): the opening's quarter, chapter 3's segment growth 2023-2025, chapter 4's group total
      (after the recast line), chapter 5's quarter and nine months, chapter 6's growth against spend. Pending rows: R6.
- [x] Every chapter has a bridge line in, and a last line that carries a new picture. The bridges are "but", "so" or
      "therefore", apart from chapter 1's rewind and chapter 3's.
- [x] Setbacks are told as attempts, with their cost (M20): the three Falcon 1 flights (time, no orbit) and Shotwell's words. No
      dollar cost of a failure exists in the ledger, so none is said.
- [x] Every number in this outline has a claim id beside it. No x-row is used for a figure. 2023-2025 group figures carry the
      recast line (c44), said once at the start of chapter 4.
- [x] The three "after watching" lines (proposed; brief.md is still the template), our data and our sums each have their place.
- [x] The structure choices are copied to `metadata.json` `structure`, with exactly one planned change.
- [x] Neutral on Musk; no predictions (plans said as SpaceX's); no advice.
- [x] Word budget (revision 3, F1): every time in the chapter table is the words at 155 a minute, so words and seconds agree.
      The script's final cut must land within about 5% of each chapter's words, or the flip moves.

  | Part | Words | Time | Runs |
  |---|---|---|---|
  | Open and money picture | 130 | 0:50 | 0:00-0:50 |
  | Ch. 1 | 340 (was 350; the repeated 30 seconds gone) | 2:12 | 0:50-3:02 |
  | Ch. 2 | 230 | 1:29 | 3:02-4:31 |
  | Ch. 3 | 320 | 2:04 | 4:31-6:35 (the flip at 6:35) |
  | Ch. 4 | 315 | 2:02 | 6:35-8:37 |
  | Ch. 5 | 290 (was 300; the answer line gone) | 1:52 | 8:37-10:29 |
  | Ch. 6 | 250 (was 320; three items) | 1:37 | 10:29-12:06 |
  | Ch. 7 | 175 (was 185; a turn) | 1:08 | 12:06-13:14 |
  | Ending | 85 (was 70; carries the answer alone) | 0:33 | 13:14-13:46 |
  | Total | 2,135 | 13:46 | then the end card, about 14:05 |
  The flip: 6:35 / 13:46 = 395 s / 826 s = 47.8%, about **48%** (pre-flip words 1,020 of 2,135). Draft at most about 2,500,
  then cut restatements first.
- [x] The chapter count is 7, as Albert approved ("7 chapters is fine too", 18 Dec 2026 00:57 ET). The cold read's merge
      suggestion (F4) is not taken; chapter 7 has its own turn instead (revision 3).
- [ ] A fresh agent reads this outline and names the main question, each chapter's turn and the ending (status.md section 2;
      the showrunner launches it).

## Rows to ask the source-researcher for (nothing above depends on them unless marked)
1. **Shotwell's current title** (chapter 1 says "now SpaceX's president"). c08 gives "President" in its fact only. Add a 424B4 row
   naming her title, or the script says "Gwynne Shotwell, SpaceX's long-time executive" with no title.
2. **Confirm that the 2023-2025 Space and Connectivity segment figures are SpaceX's own.** Chapter 3 tells them before the xAI
   recast is introduced. If the recast changes them too, chapter 3 adds the recast line itself.
3. **"About $100 billion" at 30 June** (chapter 5 bridge): make the CFO's words in c82's note a row of their own, or say the two
   filed figures (c78, c79).
4. Optional (only if Albert wants Musk in the title, M21): dated primary rows of Musk's own words or decisions at the turns (2006,
   2008, 2015, 2026).
5. Optional (M20): any primary dollar figure for the cost of the Falcon 1 failures. Without one, the cost is told as time and "no
   orbit".
6. **R6, the revenue-growth thread (revision 2; needed before the script states these numbers).** The figures are already
   inside the quotes of existing rows, but no row's `fact`/`value` carries them, and the sums are only "side" lines in
   `research/own_sums.csv`:
   - primary: nine-month revenue 2026 $27.083bn and 2025 $13.714bn (c51 quote, last two columns);
   - primary: nine-month revenue by segment, 2026 vs 2025: Space $3.348bn vs $3.277bn (c52 quote), Connectivity $12.796bn vs
     $8.159bn (c53 quote), SI $10.939bn vs $2.278bn (c54 quote);
   - primary: nine-month capital spending 2026 $48.069bn and 2025 $13.846bn (c71 quote);
   - OURS: group revenue growth a year, 2023-2025 = (c24 / c25)^0.5 - 1 = (18,674 / 10,387)^0.5 - 1 = about 34.1%;
   - OURS: nine-month revenue growth = 27,083 / 13,714 - 1 = about +97% ("almost doubled"; already a side line in
     own_sums.csv);
   - OURS: nine-month building-spend growth = 48,069 / 13,846 = about 3.5 times.
   Until R6 exists, chapter 6's spoken pair cites c51's quote and the other R6 values stay off screen.
7. Optional (for a full stacked chart in chapters 3-4): the AI segment's 2023 and 2024 revenue as filed in the 424B4. Without
   it, the chart shows Starlink and rockets by year plus the group total line, with no AI bars before 2025.

- (Dated note, 18 Dec 2026, showrunner) The growth rows asked for above now exist: c98-c107 (nine-month revenue by segment and capex), c108-c111 (AI and group revenue by year), OURS c112-c120 (34.1%/yr 2023-25, +97.5% nine months, capex 3.47x). Cite these in the script.

## Revision 3 (18 Dec 2026, story-editor): the outline cold read's findings
Source: `audits/2026-12-18_outline_cold_read.md`. Albert approved the outline and kept 7 chapters (18 Dec 2026 00:57 ET).
- (18 Dec 2026) **F1 REAL, fixed.** Ch. 6 cut from 320 to 250 words: the growth-against-spend tension, then three items (the
  backlog, Starship flying Starlink, orbital compute); everything else on three small screen panels, and Cursor, subscribers,
  spectrum and the terawatt quote moved or dropped (listed under ch. 6). Ch. 7 given a turn (warnings -> the Tesla committee ->
  no deal, stand-alone) ending on what the filings do not say, 175 words. Every time in the chapter table re-computed from the
  words at 155 a minute: 2,135 words, 13:46 spoken, the flip at 6:35 = 48%.
- (18 Dec 2026) **F2 REAL, fixed.** Ch. 5's answer line removed and its title and beat names changed; ch. 5 shows $705m, about
  $10bn and the cash fall as evidence, with no payer named. The ending alone says who paid.
- (18 Dec 2026) **F3 REAL, fixed.** "About 30 seconds" is spoken in the hook only; ch. 1 says "the rocket we began with".
- (18 Dec 2026) F4 cosmetic: not merged (Albert keeps 7); answered by ch. 7's turn. F8 safe-but-noted: one line added in ch. 2
  (NASA now paid for deliveries). F5, F6, F7: left to the scriptwriter (F5: "AI, a business it bought this year" is a clause
  worth adding; F7: the recast stays one sentence).
- (18 Dec 2026) The R6 placeholders are replaced by the new rows (c98-c107, c112, c115-c119).
- (18 Dec 2026, revision 3b) **N1 REAL, fixed** (`audits/2026-12-18_outline_cold_read_r2.md`): AI's first operating profit
  (c57) is now screen only in ch. 5 and spoken once, in ch. 7 beat 1, where it serves the good-news side. Ch. 5 stays at 290
  words (the freed words go to the $705m sum), so no time and no flip percentage changes.

## R14 items left out of the voice, with the reason (added 19 Dec 2026 by the scriptwriter, script draft 3x; reason lines only, the story-editor owns the rest of this file)
- **Starshield** (c145): told in ch. 3 since draft 3x ("It also runs a secure version, Starshield, for US national security"). Its **over $6bn of Q2 2026 contracts** (c149) are not spoken: a second-quarter award outside the third-quarter story of ch. 5-6, and it would add one more figure with nothing to compare it to (R15, R16). It may be shown on a card.
- **The Q2 2026 cloud contracts, $14.1bn** (c96): not spoken. Ch. 5 tells cloud renting through one example with its scale (Anthropic, $1.25bn a month, about half of AI's Q3 sales; c141, c168). The $14.1bn total is a Q2 figure, is not split by customer, and no source says how much of it is in the backlog, so speaking it beside the backlog would invite a wrong sum. The ch. 6 panel line for it (above, "Panel: ... $14.1bn of cloud contracts signed in Q2 (c96)") is dropped from the voice since draft 3v.
- **Starlink dish kits** (c137, $771m in Q3 2026): not a separate revenue line. The 10-Q counts them inside Starlink's two lines (consumer, business and government), which are told in ch. 3. Spoken separately, they would count the same sales twice.
- **Starfall** (c150, three commercial missions signed in Q3 2026): not spoken or shown. No saved filing says what Starfall is (it appears only in the Q3 release's list), and c150's note says to leave it out until another filing explains it. The other Q3 orders in the same list are kept: the Moon contract (spoken) and the NASA crew and national security launches (screen).
