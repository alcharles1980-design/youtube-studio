# Blueprint 6: Money disasters (pillar C, Albert 13 Dec 2026)

**Goal:** how a famous fortune, company or market blew up: the trick or mistake, who got hurt, why nobody stopped it,
and the lesson in plain words. Scams, collapses, crises and billion-dollar losses.
**Length:** 12-16 min. **Proven by** (views at 13 Dec 2026, research/2026-12-13_format-and-demand.md):
Crayon Capital "The Wolf of Wall Street Scam Explained Like You're 5" (4.3M, 7x its channel), "The Great Depression
Explained Like You're 5" (3.0M, 14x), "The 2008 Financial Crisis Explained Like You're 5" (2.4M);
Backstory Scribbles "How Floyd Mayweather Lost $1 Billion, Explained Like You're 5" (615K in 6 days, 246x a 4K-sub
channel), "The Uncle Nearest Scandal Explained Like You're 5" (568K in 4 days); ColdFusion "Enron - The Biggest Fraud
in History" (8.8M).

R27 -> told through the lead person or the people it happened to: `channel/STORY_STANDARD.md` (contract_check, test_story_standard) (type C is not judged by the check)

**Version:** 1 (14 Dec 2026: the first numbered version; the beats below are as written on 12-13 Dec).

## Evidence (14 Dec 2026; the grade and how it moves: `channel/EVIDENCE.md`)
- **Rests on 2 hit video(s)** watched on 12 Dec: WTF Did Lehman Brothers Actually Do? (How Business Worked); Enron - The Biggest Fraud in History (ColdFusion). No ordinary videos were compared. **Grade D:** examples, not a comparison.
- Coded twice on 14 Dec (`research/structure/videos.csv`; only fields both coders agreed on): opening contradiction 2; order now_then_back 2; mechanism step_by_step 2; a fair other side no 2; figures sourced some 2. How these videos end could not be coded reliably.
- **Open questions to test on our own videos:** both hits open on a contradiction, not a big number: test a contradiction hook on our first disaster video. Does naming who lost what, early, hold viewers?
- **What is ours for this type** (our own data, our own sum): `channel/VALUE.md` section 2. Where each fact comes from and what may be shown: `data/SOURCES.md`.
- **Next:** a structure study before the first video of this type (Madoff is 4th in the launch order).

## Picking the topic
- A famous name or event people already half-know (Madoff, Enron, Lehman, WeWork, GameStop, FTX, a celebrity who
  lost a fortune). Obscure collapses flop, even in the winning format.
- One big dollar figure that can be sourced and dated (losses, money raised, value at peak).
- A clear mechanism that can be drawn simply (a Ponzi loop, leverage, hidden debt, a short squeeze).
- Demand without one video owning it: several videos over 500K but fewer than about 8 (`pipeline/research/comp.py`).
- Caution: the formula alone is not enough (Eraser Economics' Enron ELI5 got 594 views). Find an angle the big
  videos missed: the victims' numbers, the one warning that was ignored, what it means for investors today.

## Title formulas
- How [Person] Lost / Stole $[X] Billion, Explained Like You're 5
- How [Company] Fooled Wall Street, Explained Like You're 5
- [Event] Explained Like You're 5 (e.g. a crash or a squeeze)
- [Company]: From $[peak] to $[low] (the fall in two numbers)
Lint every title with `.claude/skills/yt-package/title.py`; never copy a competitor's exact title (RULES.md).

## Thumbnail (A/B test, channel/CONTENT_GUIDE.md section 4)
(Since 30 Dec 2026: both take the film's own look, `channel/PACKAGING.md` section 2; how a person is shown: same section; both recipes below are history.)
- B (drawn scene): the person drawn (R6 ink style) with one big emotion (tears, panic, a smug grin before the fall),
  a red crashing line or arrow, money symbols (a money bag, "$0", a burning stack), 2-4 Anton words
  ("50-0 -> $0", "IT WAS FAKE", "WHO KNEW?"), dark background, the Analyst small in a corner looking shocked.
- A (layout 6): lead-in line plus key word on the yellow bar, the Analyst with face 13 shocked or 14 terrified.

## Hook options (first 20 s; example wording, every fact checked before use)
- The impossible number: "He promised steady returns every single month for decades. The money never existed."
- The before and after: "At its peak it was worth $[X]. Eleven months later: zero."
- The ignored warning: "One analyst told regulators exactly what was happening, years before the collapse."

## Beat sheet (14 min)
| Time | Beat | What's on screen |
|---|---|---|
| 0:00 | Hook: the shock number or the before-and-after | Peak value bar dropping to zero, red line |
| 0:20 | Promise: "how the trick worked, why nobody stopped it, and the one sign you can spot today"; sources named | Three-item roadmap |
| 0:45 | The world before: who they were, why people trusted them | Drawn person, logo (the company's name in our lettering, not its logo, until Albert decides: POLICY third read, E), a dated timeline |
| 2:30 | Chapter 1, the rise: the money pouring in, with dates and numbers | Chart going up, money arrows |
| 5:00 | Chapter 2, the trick or the mistake, drawn simply (the mechanism) | Loop or flow diagram acted out by the Analyst |
| 7:30 | Twist: the warning that was ignored, or who knew | Document card with the key line highlighted |
| 9:00 | Chapter 3, the collapse: the day it broke, hour by hour if possible | Red crash line, dated headlines (drawn, not copied) |
| 11:00 | Who got hurt and who walked away: the real numbers, fairly | Split screen, sourced figures |
| 12:30 | The other side: what defenders said, what courts or regulators found | Two-column card |
| 13:15 | The lesson: the one warning sign for investors today; comment question; disclaimer | Checklist card, end screen |

## Data and sources
Court records and judgments, SEC and DOJ releases, bankruptcy filings, official reports (e.g. the SEC staff report
on GameStop, Oct 2021; the Enron bankruptcy examiner's reports), company filings, named news reports.
Every figure dated, with the source named on screen.

## Pitfalls
- Legal care: "convicted", "charged", "alleged" and "settled" mean different things. Use the word the record supports,
  name the court or regulator, and never call anyone a criminal who was not convicted.
- Separate paper losses from cash actually lost (Madoff's "$65 billion" included fictitious gains).
- No mocking victims; explain, don't sneer.
- No real photos or footage we don't own: people drawn (R6).
- Don't tell viewers to buy, sell or short anything; explain, don't advise (POLICY.md).

## Checklist
- [ ] Famous name, one sourced and dated dollar figure in the title
- [ ] Angle the big videos missed, written in one line before scripting
- [ ] Mechanism drawn simply before the collapse chapter
- [ ] The ignored warning or who-knew moment as the twist
- [ ] Legal words match the record (convicted / charged / alleged / settled)
- [ ] Losses split into paper vs cash where they differ
- [ ] Both sides stated fairly; lesson for investors today, no advice
- [ ] Two thumbnails (A and B) made; title linted
