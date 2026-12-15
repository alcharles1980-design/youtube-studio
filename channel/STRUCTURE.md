# Content structure: what every video must have (12 Dec 2026)

Built from the faceless finance study (research/2026-12-11_faceless-finance-study.md): the hooks, structure and
comments of the leading videos. "Seen in winners" = found in the top videos; "our standard" = our own rule.

## Content mix (Albert, 13 Dec 2026; replaces the 12 Dec ~40/40/20)
- Three pillars first: company stories, founders and investors, money disasters.
- Markets and investing explained, and economy news: small extras. The exact split is logged monthly.
- Details and evidence: `channel/CONTENT_GUIDE.md` (it wins where this file differs, e.g. length 11-17 min).

## The spine of every long video (12-16 min, about 150 spoken words a minute)

| Time | Beat | Must contain |
|---|---|---|
| 0:00-0:30 | Hook | A big number made concrete by 0:10 (or a surprise or two-person story); a twist and the question the video answers by 0:30; why it matters to the viewer's money (seen in winners; RULES R2) |
| 0:30-0:45 | Promise and credibility | "Three things / three reasons"; one line on where the numbers come from (seen in winners) |
| 0:45-2:00 | The simple picture | What it is in plain words, one everyday analogy, key terms on screen |
| 2:00-11:00 | Three chapters, about 3 min each | Each opens with its own small question, has one worked number or chart and one story moment, and ends by pulling into the next (our standard) |
| about 6:30 | The twist | "But here's what most people miss": a surprise that resets attention (our standard) |
| 11:00-12:30 | The other side | The strongest objection a sharp viewer would raise, answered fairly (comments punish what is left out) |
| 12:30-13:30 | The payoff | Answer the opening question out loud; what it means for ordinary savers; no advice (seen in winners) |
| 13:30-14:00 | Close | Two things to watch next with dates; one comment question; "Educational only. Not investment advice."; end screen to the next video |

Hard rules on pace, hook timing, numbers, mechanism, fairness, people and visuals: **channel/RULES.md**
(from the top videos, 12 Dec 2026; it wins where it is stricter than this file).

Through the whole video: something new on screen every 2-4 seconds (RULES R1); a re-hook ("and that's where it went wrong")
about every 60-90 seconds; one or two light jokes; no "wait for the end" teasing (our standard).

## By content type

Full blueprints per category (titles, thumbnail, hooks, timed beats, sources, pitfalls, checklist): `channel/blueprints/`.

**Company or famous investor story**
1. Open on where it stands today: the big number or the shock (Nvidia lost 35% in six weeks).
2. Rewind to the start: who, when, the first bet.
3. The turning points: two or three decisions, each with a date and a number.
4. The dark side or the risk: what nearly broke it, or still could.
5. History parallel: who did this before and how it ended (Cisco 2000 next to Nvidia now).
6. What to watch next: the numbers and dates that settle it.

**Founders and investors (pillar B)** use the six beats above with the person in place of the company: `channel/blueprints/2-famous-investors.md`.

**Money disasters (pillar C; added here 14 Dec 2026, the blueprint is `channel/blueprints/6-money-disasters.md`)**
1. Open on the wreck or the contradiction: what was lost, or what could not have been true.
2. The world before: who they were and why people trusted them.
3. How the trick or the mistake worked, step by step.
4. The warning signs, and who saw them.
5. The fall: dates, sums, who lost what (the court or regulator record).
6. Why nobody stopped it, said fairly; what changed afterwards; what to watch next.

**Markets and investing explained**
1. The question everyone half-knows ("What actually is a bond?").
2. An everyday analogy, then the three or four terms on screen.
3. A worked example with two made-up people making different choices (the real math).
4. When it goes wrong: a moment from history.
5. Myth vs fact: the most common misunderstanding.
6. The one rule of thumb to remember (a principle, never a product to buy).

**Economy news**
1. What happened: the number and the date.
2. Why it matters to the viewer's money.
3. Three causes, in order.
4. The past-vs-now chart (2008 or 2000 next to today).
5. What's different this time.
6. Two numbers to watch, with dates. Publish within 48 hours of the news (our standard).

## Shorts (30-60 s)
1. First line lands the surprise in under 2 seconds.
2. One fact, one picture, one number.
3. The payoff before 45 seconds.
4. Last line loops back to the first, or points to the long video.

## Structure checklist (add to channel/CHECKLIST.md reviews)
- [ ] Hook: big number made concrete by 0:10; twist + the question by 0:30 (RULES R2)
- [ ] Promise of three things, delivered in that order
- [ ] One line of credibility (source of the numbers)
- [ ] The simple picture with one analogy before any detail
- [ ] Each chapter: its own question, one number or chart, one story moment, a pull into the next
- [ ] A twist near the middle
- [ ] Re-hook about every 60-90 seconds; something new on screen every 2-4 seconds (RULES R1)
- [ ] The strongest objection answered
- [ ] The opening question answered out loud
- [ ] Ends with what to watch next, one comment question, the disclaimer and an end screen
- [ ] Follows the beat list for its type (company story, explainer, or news; since 14 Dec 2026 also founder or investor, and money disaster), and records its structure choices (`outline.md`, `metadata.json`)
- [ ] Every number dated and sourced; every chart checked against its label
- [ ] No advice: explain what happened and why, never what to buy or sell

## How the skeleton is found, recorded and tested (14 Dec 2026)
The beats above are where we start, not proven formulas. `channel/EVIDENCE.md` grades each one (most are D: a few hit
videos, no comparison). Three things now run alongside them, every time:
1. **Found:** a structure study per type compares breakout videos with ordinary ones from the same channels, coded
   twice with one codebook (`research/structure/README.md`; tool `pipeline/research/structure_study.py`).
2. **Recorded:** every video writes its type, blueprint version, hook type, order, ending, title formula and its
   one planned change into `outline.md` and `metadata.json`.
3. **Tested:** after publishing, our own results are read against those choices (`structure_study.py ours`,
   `scripts/scoreboard.py report`), about five videos of a type before a beat's grade moves.
The other half of every video, what we add that is ours, is `channel/VALUE.md`.
First coding (ten hits, 14 Dec): a number is spoken within seconds in most, but only half open on a big number; 8 of
10 do not read out a roadmap; where the turn lands, how many parts there are and how the video ends could not be coded reliably. Details: `research/structure/agreement.md`.
Length: 11-17 minutes is the channel's range (Albert, 13 Dec 2026, `channel/CONTENT_GUIDE.md` section 1); the "12-16"
in this page's headings is the earlier wording. A blueprint may give its own range.

(Added 14 Dec 2026, setup review: no saved word of Albert's gives "11-17" (status pages, `memory/DECISIONS.md`, retros). His saved decision of 12 Dec 2026 is "12-16 min". Read "(Albert, 13 Dec 2026)" next to 11-17 as our reading. Albert decides: one range for the channel, and whether a blueprint's range may go outside it.)
