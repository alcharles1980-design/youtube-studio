Script sha: 5bb7cc6befa1
Claims sha: 6b34cdae5de5
Revision: 4f1b3783
Claims blob: c3a278e7c5db8395e83750e4c746c104131f3e68
Spoken sha: f993eba79e01
Screen sha: 72ef47dce0ee
Scope: full

How it was read: every half-second still at 960 px wide, 7 key stills at 1920 px, the whole film at 6 frames a second, and every frame of 18.6-19.4 s. Word times: voice/hook_words.json, checked against a speech-recognition pass on the film's own sound. I cannot hear the sound: tone, breaths and how "ChatGPT's" is said are not judged.

Cold answer: yes, by 32 s a newcomer knows what it is about (OpenAI, Oracle, more than $300bn), why it matters (Ellison nearly lost Oracle once) and what the film will answer (the same wall?).

## Findings
1. **REAL** (P27, P30; paragraph 1, 18.8-19.1 s). A picture flashes by mistake. The dissolve from the stage to the old office starts, the office is clear for about 0.2 s (from 18.87 s) with no tag on it, then the man on the stage comes back, closer. It looks like a glitch, and "how he'd nearly lost Oracle" (19.4-21.1 s) then plays over a man facing a full hall, not the deserted office made for it. Cause: in `visuals/v5/graphics.yaml`, the `h02.0` reframe waits for "conference" (18.835 s), but the office beat `h02.1` begins at 18.701 s, so the stage close-up is laid over the office. Half-second stills miss it. Fix: delete the `h02.0` reframe line (or put it on "told", 17.4 s), rebuild, and confirm the office stays up with its tag from about 18.7 to 20.7 s.
2. **REAL** (P10, PILOT_LESSONS 235; paragraph 0, 11.0-16.7 s). Two facts side by side that can mislead. The $60bn bar is labelled "Average year: $300bn ÷ 5"; beside it stands "$67.4bn, Oracle sales, year to May 2026". Nothing on that screen says the average is of the OpenAI partnership (the "OpenAI and Oracle" headline has gone), so it can be read as Oracle's average year of sales against its latest one. The voice says only "an average year of it". Fix: label the first bar "OpenAI deal, average year" or, closer to the ledger, "Partnership, average year"; change the tag to "$300bn ÷ 5: an average, not a schedule".
3. **REAL** (ahead of its words; paragraph 0, 10.3-15.3 s). The opening's main number leaves early and the chart runs ahead. "More than $300bn / Over five years" fades from 10.35 s while the voice is still on "five years" (ends about 10.9 s). "By our sum" and an empty chart line stand from about 10.6 s; the words start at about 11.3 s. The $60bn bar is up before "By our sum" is spoken, and the $67.4bn bar starts at 13.65 s, a second before "Oracle's last full year" (14.7 s). Fix: start scene h01 at about 11.2 s, bring in the $60bn bar on "average year" (12.5 s) and the $67.4bn bar on "Oracle's" (14.7 s). It then still holds about 2 s to 16.7 s; let it run to "Ellison" (17.2 s) to keep the 2.5 s.
4. **safe-but-noted** (R18i, STYLE_V7 v7.40; 16.9-18.7 s and 29.9-33.5 s). A realistic made-up man, seen from behind, carries the name "Larry Ellison" at a real 2007 event. The script note says a real person is shown only as an oil painting, and R18i asks for the altered-content flag on such a scene. Albert's "the AI disclosure keep no" (31 Dec 2026) came before this picture existed. Fix: tag the stage "Oracle's conference, 2007"; put the disclosure question to Albert again with this still.
5. **cosmetic** (19.0-25.7 s). The only year on screen is 2007; the near-loss was in 1991 (c254's report). "Looking back" mostly covers it. Fix while finding 1 is open: tag "How he nearly lost Oracle in 1991".
6. **cosmetic** (P29; 25.9-27.7 s). "OpenAI: the customer" stands over rows of people at line charts, which look like share traders; the small screen lettering is nonsense at full size. Better: people using a chat assistant, or the rented computers.
7. **cosmetic** (P31; 27.9-29.7 s). Concrete falls in dry clumps from a bucket on a pump arm, right beside a worker's head. Better: a hose pouring into the foundation, nobody under it.
8. **cosmetic** (4.75-6.55 s). "Partner: Larry Ellison's Oracle" comes about 0.9 s before his name and is gone as "Oracle" is said (6.5-6.8 s). Shift it about 0.4 s later.
9. **cosmetic** (0-4.5 s). Two chat screens in a row, the first under only a date, make a mild first picture for a $300bn story. The steel frame would be the stronger first frame.
10. **cosmetic** (8.0-10.3 s). "Not a filing" means little to a newcomer. Plainer: "OpenAI's own figure, not in Oracle's reports" (c122: the Oracle filings searched never name OpenAI).
11. **cosmetic** (29.9-31.2 s). The source note covers the man's feet before the closer framing. Move the note to the right.
12. **safe-but-noted** ($60bn). "More than $300bn" makes $60bn a floor (c129), and the bar drops "more than". With "By our sum" and "nearly matches" it is fair.

Findings: 12
REAL: 3

### Screen facts against claims.yaml
| On screen | Row | Result |
|---|---|---|
| September 2025; Facts: OpenAI, 23 September 2025 | c121 | right |
| ChatGPT's maker: OpenAI | c265 | right; its source (NCSC) is not in the note, harmless |
| Partner: Larry Ellison's Oracle | c121, c292 | right |
| More than $300bn, over five years | c121 "exceeds $300 billion ... over the next five years" | right |
| OpenAI's figure, not a filing | c121, c122 | right |
| $60bn = $300bn ÷ 5 | c129 | sum right; label, see finding 2 |
| $67.4bn, year to May 2026; Oracle 10-K, 22 June 2026 | c130 ($67,357m) | right; bar heights 317 and 356 px = 0.89, to scale from zero |
| An average, not a schedule of payments | c129 note | right |
| "drove the company into a brick wall at 150 miles per hour" | c253, saved Network World page | exact words (the "I" is left out); speaker, November 2007, Oracle's conference, San Francisco and "As reported by Network World" all right. Recording not heard; the New Zealand Herald's wording differs slightly |
| How he nearly lost Oracle | c254 ("near-demise in 1991") | supported |
| OpenAI: the customer; Oracle release, 1 February 2026 | c123 | right: the release names OpenAI among its largest customers |
| Oracle builds first; same note | c123, c292 | supported: Oracle raises money "to build additional capacity" for contracted demand, and develops the sites. Oracle does not build alone (c292 note); never say it owns them all |
| The same wall? with its note | c253, c123 | a question; sources right |

Checked against the ledger and the saved source pages in the repo; the live web pages were not opened.

## Improvement ideas
1. Build check: fail when a picture's second framing starts after the next picture has begun (finding 1).
2. Check each scene's first frame against the spoken time of its first word; flag anything over 0.5 s early (finding 3).
3. Read each chart screen alone, without sound: every bar must name whose number it is (finding 2).

## Verdict
The story, the facts and the closing question work, and every source note is right. One flashed picture, one bar label that can be misread and the main number's timing need a rebuild first; no new pictures or voice are needed for these.

Opening review: FIX FIRST

Suggestion: give reviewers a strip of every frame around each picture change, because half-second stills missed a picture that shows for about 0.2 s.
