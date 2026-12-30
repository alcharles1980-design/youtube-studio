Script sha: 6d941b7b97e0
Claims sha: 97b94cdfd457
Revision: ed669774
Claims blob: b871d32ffb5ce29ec8308428b5c5ccc16fe75a00
Spoken sha: b267df0a61ba
Screen sha: 61ee4842893e
Scope: changed-lines of 2026-12-29_fact_review_draft6d.md

Fact integrity: PASS

Facts: PASS, with one step NOT done: Anthropic's final prospectus was not opened at the SEC (finding 1). Script and ledger are the same files the first draft 6d review read. Only the screens changed: two text cues, one headline and the times.

**Conflict:** I am Claude, made by Anthropic, the other party in p39 and p51. A person or a non-Anthropic model should re-read those lines.

## Limits
- I did not try the SEC page: the last reviewer was refused there and stopped. The $3.1bn and the exit terms were compared with the repo's saved excerpt only.
- The brief's scope meant reading the earlier draft 6d review, so I am not blind to its findings.
- The prompt says no web checks, my card says open the sources: I used the web only for p39, p51 and p56, and no mark rests on it alone.
- Pictures and the render were not opened, only their words and planned times.

## Findings

1. **Safe-but-noted (process, p39; c238, c240).** Still open: nobody but the source-researcher has read the Anthropic 424B4 (0001628280-26-074944, page 180). Before upload, a person opens it and checks $3.1bn, "once all capacity has been delivered", January and March 2027, 90 days, and the page number shown on screen.
2. **Safe-but-noted, THIN (p51; c245).** The Sources line still quotes only the "Customer B" words, not the "one anonymous source" the voice speaks of. A better source opens without a login: Bloomberg News's own story on Bloomberg Law, 29 Oct 2026 (news.bloomberglaw.com/ip-law/spacexs-largest-3-billion-a-month-customer-b-is-anthropic). Its open part cites "a person familiar with the matter" who "declined to be identified as the details are private". Save it, quote it in c245, and drop "as reported by Investing.com" from the screen line.
3. **Safe-but-noted (p56; c152).** One site, Crypto Briefing, has the headline "SpaceX names Anthropic as its largest single customer". If true, "Will SpaceX itself name that one customer?" would be out of date. The site blocks automated reading, so I could not open it. Every other headline I found credits Bloomberg, and the ledger's SEC list to 29 Dec (c244) shows no such filing. Probably a loose retelling; a person should open it before upload.
4. **Safe-but-noted (package, not script).** The description's "Sources" list (`metadata.json`, `UPLOAD.md`) names neither Anthropic's prospectus nor the Bloomberg report, though p39 and p51 rest on them and the screen shows both. Add: "Anthropic prospectus (Form 424B4), November 2026" and "Bloomberg News, 29 October 2026 (SpaceX's unnamed customer)".
5. **Cosmetic (scene p51.2).** The new headline "If that customer left" is better than "And if it left?". It still stands over the card "it was Anthropic" for about five seconds, so the two can be read together. "One customer, not named" over the first two pictures would end that.
6. **Cosmetic (planned times in `SCENES.yaml`).** Three labels have a time outside their own picture. In p50.1 "AI: operating profit in Q3" is timed to Starlink's "operating profit" (852.5 s; its picture starts at 855.8). In p47.1 "26 new-generation Starlink satellites" is timed to the "26" in "2026" (756.4 s; picture at 757.5). In p37.3 "Most cash, the rest lent to governments" is timed at 576.6 s, after its picture's planned end at 575.6. If the first label showed early, it would put AI's name beside Starlink's profit. Look at these three on the render.
7. **Safe-but-noted (deals; c47, c48, c50, c95, c142 and others).** The contract check lists 29 deal rows with no `counterparty_checked`, and says this FAILS at upload for videos from 29 Dec 2026. The first review's open items also stand: Anthropic's 8-K of 25 Nov, EchoStar's 10-Q and 8-K/A, Tesla's 8-K of 7 Dec. I found no later terms that contradict a spoken line, but I did not open those filings.

Findings: 7
REAL: 0

## Items

**What changed since the first draft 6d review**

| Item | Checked against | Mark |
|---|---|---|
| p51.2 headline "If that customer left" | c165, our reading of c152 | SOURCED; finding 5 |
| p51.2 ring "About a third" now arrives on "But if" | c165, 34.5% | SOURCED; it comes after the Bloomberg card and carries no company name |
| p39.3 figure now arrives on "about 3.1" | c238 | SOURCED; says "once all is delivered" |
| Times of all 123 scenes | scene words and planned times | no gaps or overlaps found; three label times off (finding 6) |
| `captions.srt` | script, word by word | 2,837 of 2,837 words match; the old $1.25bn and "walk away" words are gone |

**Lines new in draft 6d**

| Line | Source words | Mark |
|---|---|---|
| p39 "about 3.1 billion dollars a month once all the computing power was delivered" | c238 "approximately $3.1 billion in the aggregate per month once all capacity has been delivered" | SOURCED (excerpt) |
| p39 "From early 2027, either side may cancel on 90 days' notice" | c240 "January 2027 and March 2027 ... either party upon 90 days' advance written notice" | SOURCED (excerpt) |
| p51 "The filing doesn't name it" | c152; "Anthropic" appears nowhere in the saved 10-Q | SOURCED |
| p51 Bloomberg sentence and card | c245; Bloomberg's own text | SOURCED as a report; ledger line THIN (finding 2) |
| p51 "about a third of the company's sales would go with it" | c165 | SOURCED, our reading |
| p56 "Will SpaceX itself name that one customer?" | c152 | SOURCED; finding 3 |

**Bias test:** nothing favours or harms Anthropic. The price is conditional, the exit right belongs to both sides, and the report is given with its thin basis.

**Unchanged lines**
- Every spoken paragraph and every screen's words were read; chapters 4 to 7 and the Payoff beside their ledger rows, the earlier ones for wording only. No mismatch found.
- Quotes: the 116 spoken rows with a saved source and a quote were matched by script to the saved file. All match (rows with an ellipsis in parts).
- The scenes' spoken words equal the script's.
- "First" and "largest" claims (N20) keep their level and their speaker: "by SpaceX's count", "according to the FAA", "in the figures SpaceX has published".
- No UNSOURCED item and no OVERCLAIM found.

## Tool runs
- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are empty.
- **fact_diff:** 3 gone, 14 new, against draft 6c. All are the intended changes in p39, p51 and p56, or words repeated from elsewhere.
- **contract_script:** 0 FAIL, 19 WARN. 105 of 105 spoken numbers are in the ledger and every own sum was worked out again. Its SCREEN-CHANGED warning is what this review answers.
- **facts_check:** no saved data pulls.

Handoff
1. Done: second fact review of draft 6d; this file only.
2. Checks run: attached outputs read; quotes, captions, scene words and times compared by script.
3. Open doubts: the SEC page (1), the Crypto Briefing headline (3), the unopened filings (7).
4. For the next stage: fix the description's source list (4); look at the three labels on the render (6); a person opens page 180.
5. Definition of done met: no: the Anthropic prospectus was not opened at the SEC, and earlier chapters' rows were not all re-read.
6. Suggestion below.

Suggestion: have the scene check fail when a label's time falls outside its own picture, and match cue words as whole words after the picture's first words, so "26" cannot match "2026".
