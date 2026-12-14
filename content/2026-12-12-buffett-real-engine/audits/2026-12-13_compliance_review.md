# Safety and policy review (gate 11b), fresh agent, 13 Dec 2026: pilot v6

First use of `pipeline/qa/compliance_review_prompt.md` on a real video (the gate was added in the 13 Dec 2026 system
review). Verdict: **Fix first**: four REAL findings, all in the package or the documents; nothing in the narration would
stop the reviewer publishing. No web checks were made by the reviewer.

## Findings and what was done the same day
| # | Label | Where | Problem | Outcome |
|---|---|---|---|---|
| 1 | REAL | thumbnail A "BUFFETT'S SECRET / $176 BILLION", shown with title B "The Real Engine Behind Warren Buffett's Fortune" (A/B pair 2) | "Buffett's" + "$176 billion" + "Fortune" reads as his own wealth; the $176B is Berkshire's float (other people's money). "Secret" is a stretch for something he wrote about in public letters | **OPEN: Albert's decision** (his wording, 13 Dec). Suggested: "BUFFETT'S BORROWED / $176 BILLION", or pair thumbnail A only with title A |
| 2 | REAL | tag `warren buffett death` | the video gives his death one line; the tag reads as riding a recent death for search | **Fixed**: tag removed (11 tags; PACKAGING.md section 4 already bans trending tags) |
| 3 | REAL | description's last line named the synthetic voice but not the AI-made pictures; UPLOAD.md claimed more than the description said | YouTube puts labels for non-realistic AI content in the description | **Fixed**: "Narrated with a synthetic voice and illustrated with AI tools. ..." in metadata.json, UPLOAD.md, the template and PACKAGING.md section 3 |
| 4 | REAL (documents) | Sources held only "Float is wonderful..." for the quote card | the quote could not be matched word for word | **Fixed**: the full sentence is in Sources (2004 letter: "Float is wonderful - if it doesn't come at a high price."; the letter has a dash where the narration has a comma) |
| 5 | safe-but-noted (needs a new version) | script line 92: "Know what your money costs you, and never put yourself where you can be forced to sell at the worst moment." | an instruction to "any saver": a principle, not a pick, but close to guidance | Accepted for the pilot (no v7). New videos say the lesson as what the story shows; the safety check now flags instructions to the viewer |
| 6 | safe-but-noted | thumbnail B: the mascot's dollar-sign eyes beside "OTHER PEOPLE'S MONEY", days after his death | can read as greed or accusation | Albert's choice with finding 1 (a neutral face is one command) |
| 7 | safe-but-noted (accepted) | the three word claims the fact review failed (lines 33/64, 67, 96) | overclaims | Accepted 13 Dec (no v7); they are not repeated in the description or the pinned comment (checked) |
| 8 | safe-but-noted | end card on screen 8.8 s | inside YouTube's 5-20 s, short of our new 15-20 s aim | Accepted for the pilot; start the end screen at 16:35 |
| 9 | safe-but-noted | the death (line 11) was sourced only "as reported" | the highest-stakes line in the video | **Fixed**: Sources now name the Berkshire Hathaway press release of 1 Dec 2026 (Business Wire) and ABC News |

## The nine answers
1 Advice: PASS (finding 5 noted). 2 No AI expert: PASS (the narrator says "we" and "our arithmetic"; the mascot is silent
and unnamed on screen). 3 Original value: PASS (tests the float story against the "Buffett's Alpha" paper, with its
counterpoint, the authors' interest disclosed, and our own 17%-a-year arithmetic). 4 People: PASS. 5 Title and
thumbnails: finding 1. 6 Advertisers: "none" on every line; the death is a factual, non-graphic mention. 7 Copyright:
PASS (effects made in code; no music). 8 Disclosure: "No" to realistic content is right; `made_for_kids` false; the
description wording is fixed (finding 3). 9 Politics and contested claims: PASS.

## What the first run changed in the tools
- `pipeline/qa/safety_check.py` now also flags: sensitive words in tags; a description that does not say the pictures are
  AI-made; instructions to the viewer about their money; a name beside a dollar figure on a thumbnail; a wealth word with
  a dollar figure in an A/B pair. Quotes are compared with Sources ignoring punctuation.
- `pipeline/qa/compliance_review_prompt.md`: tags, A/B pairs and the pinned comment added to question 5; licences and cut-short
  quotes to question 7; the exact description wording to question 8; a "needs a new version" label; 900 words.

After the fixes `safety_check.py` shows 0 FAIL and 5 WARN (findings 1, 5 and 8, plus the factual mention of the death).
Gate 11b for the pilot stays open on finding 1 only.
