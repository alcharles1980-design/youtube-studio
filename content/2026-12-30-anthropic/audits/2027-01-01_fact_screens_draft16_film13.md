Script sha: dd254c06aaff
Claims sha: d003fbfe6b8b
Revision: 00631d69
Screen sha: 69785707bcd5
Film: WORK/anthropic-hook/opening-test.mp4, sha256 8c74f6a593d4, 79.5 s
Scope: on-screen words of the opening only, 0:00-0:24 in full, the rest compared with film v12. Not the spoken words, not chapters 1 on. No score.

# Fact check of the opening's screens, film v13, draft 16 (1 Jan 2027)

**Verdict: Facts PASS. REAL: 0.** Every new word, figure, bar and source note in the first 24 seconds is supported. Both earlier findings are fixed on the film.

## Every screen, 0:00 to 0:24
Read from stills every half second. "424B4" is the saved prospectus, `research/sources/anthropic-2026-11-19-424b4.txt`.

| Film | Screen words | Row and source | My sum or reading | Verdict |
|---|---|---|---|---|
| 0:00-0:17 | Claude: Anthropic's AI software | c352 | Plain words for the filing's "intelligence service" and "Claude model family" | Right |
| 0:00 | CLAUDE, on a laptop | c352 | Our lettering, no logo | Right |
| 0:02.4 | $17 billion of Claude sales; July to September 2026 | c48, 424B4 p.165 | 16,956 million, last column, under "Three Months Ended ... September 30, 2026". The filing's two revenue lines add up to all its sales (26,306 + 6,936 = 33,242, nine months), and both are for Claude | Right |
| 0:05 | CLAUDE, AI SOFTWARE, on a phone | c352 | The prospectus lists Claude.ai on "desktop, web, and mobile" | Right |
| 0:07-0:14 | EXAMPLE, OUR OWN DRAWING | none needed | On screen for the whole chat, from the first typed letter to the cut | Right, honest label (note 1) |
| 0:07 | How do I thank my neighbour for her help? | c352 | A question in plain language | Right, as an example |
| 0:10.5 | Try a short note: "Thank you for your help this week. It meant a lot." | c352 | The prospectus: "Claude returns answers, drafts" | Right, as an example |
| 0:11.5 | Street lunch. Dear neighbours, come to lunch on Saturday. All welcome. | c352 | The prospectus: "returns finished documents" | Right, as an example (note 2) |
| 0:12.5 | names = ["Ana", "Ben"] / for name in names: / print("Thank you,", name) | c352 | The prospectus: "write, run, and iterate on code". I ran it: valid Python, prints "Thank you, Ana" and "Thank you, Ben", touches nothing else | Right, harmless |
| 0:14.5 | Facts: Anthropic final prospectus (424B4), 18 Nov 2026. | c49, c50, c352 | Right document and date | Right |
| 0:15.5 | Subscriptions | c50, F-27 | "Subscription-based", 6,936 million in nine months | Right |
| 0:16 | Usage fees | c49, F-27 | "Consumption-based", 26,306 million in nine months | Right |
| 0:17.5 | Sales, not profit; July to September 2026 | c48, c66 | Sales 16,956; operating result -567 | Right |
| 0:18 | Bar: $17bn, Sales | c48 | 16,956 | Right |
| 0:19 | Bar: About $17.5bn, Cost of running the business | c351; c58 to c61 | 9,863 + 1,711 + 2,361 + 3,588 = 17,523, and the filing prints the same total | Right |
| 0:19.5 | The two bars together | c48, c351 | Heights about 0.97 to 1; should be 0.968. Both start at zero | To scale |
| 0:19.5 | Costs a bit above sales | c48, c351 | 3.3% above | Right |
| 0:18-0:21 | Costs as booked. Facts: 424B4 | c351, p.165 | The total is printed, so no "our sum" is needed; "as booked" is right because part is not cash | Right; **fixed** |
| 0:21.5 | Loss on running the business: $567 million; July to September 2026 | c66 | 16,956 - 17,523 = -567, printed as the operating loss | Right (note 3) |
| 0:21.5 | ANTHROPIC, on a monitor; Facts: Anthropic final prospectus (424B4), 18 Nov 2026. | c66 | Right document and date | Right |

## The two fixed notes
1. **"Costs as booked. Facts: 424B4"**: on the film at 0:18 to 0:21. Right.
2. **"Facts: 424B4 and 8-K, Nov 2026."**: on the film with "About 1.1 billion shares x $83" (0:38 to 0:40.6). Right: the $83.00 price is in the prospectus, and the 1,103,351,354 shares sold by the company are in the 8-K of 25 November. The same note stands under the $119.5bn bar, whose total is in the 8-K.

## After 0:24
**No wording changed from v12.** Scenes h01 to h06c are identical in the plan file at d0c98c81 (v12) and now. The other drawing settings that changed belong only to the first two scenes. I also set stills of both films side by side, one a second (v12's sha256 matches media.json): same words, figures and source notes, only later in time. The last screen read's verdicts on them stand, with its two findings now cleared.

## Could it mislead someone who has never used AI?
No. The example is small, everyday and labelled as ours. It makes no claim that the answers are always right, quotes nobody, and is not passed off as a recording of the real product.

## Safe-but-noted (no fix needed to pass)
1. **The example label is small** beside the chat (about 34 pixels high type on a 1080 picture). It stays up about 7 seconds, so it is fair; larger would be safer on a phone.
2. **The lunch page and the code sit under one question about thanking a neighbour.** A beginner could think one question brought all three. The voice lists them as separate things Claude can write ("the answer, the document or even the computer code"), so it is not wrong. If the scene is ever re-made, a small label on each would settle it.
3. **The $567 million is the loss on running the business only.** The card says so. The net loss that quarter was $23.291bn (row c66).
4. **The $17 billion card has no source line of its own;** the same scene shows one at 0:14.5.

## Checks run
- `contract_check.py --stage script`: 0 FAIL, 41 WARN. One is SCREEN-CHANGED, which this report answers for the opening only.
- `facts.py check`: no saved pulls, nothing to compare.
- Sources opened: the saved 424B4 and the saved 8-K. No web page was opened.
- Bar heights were read off stills. The film was not listened to.

## Handoff note
1. Done: fact check of the opening's screens, film v13. Only this file was written.
2. Result: 0 REAL, 4 safe-but-noted.
3. Open doubts: none on the figures.
4. Next: the opening review on v13.
5. Done as asked: yes, for the opening. Not a check of the chapters' screens.
6. Suggestion: NEW: have note_screen list any "example" label set smaller than the words it labels by more than half, so a reader on a phone sees it.

Facts: PASS
