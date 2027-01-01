Script sha: bd53116035d5
Claims sha: 2cc8de10591b
Revision: 3485e157 (film made from 88adadf9; no change under visuals/ since)
Screen sha: 7e1b21e094d8
Film: WORK/anthropic-hook/opening-test.mp4, sha256 d6b19adbe4cd, 70.3 s
Scope: on-screen words of the opening only (not the spoken words, not chapters 1 on)

# Fact check of the opening's screens, film v11, draft 15 (1 Jan 2027)

**Verdict: Fix first. REAL: 2, both in small source notes.** Every figure, name, date, bar and quotation is right.

## What changed since the last fact review
`visuals/parts/00_hook.yaml` was rebuilt after revision b2937443, so every headline, card, label and source note in the opening is new since that review. All of them are in the table. I read the film in stills, one a second, and the plan file beside them.

## REAL

1. **0:10.8 to 0:13.3, scene h00b, "Booked costs. $17.5bn: our sum".** The figure is not our sum. The prospectus prints it: "Total operating expenses ... 17,523", page 165, row c351. The screen names no document either, so a viewer is told a published company figure is our own working. The draft 15 fact review called the same slip cosmetic while it was only a plan note; it is now on the film.
   **Fix:** `dr_p00_quarter`, `small:` becomes `Costs as booked. Facts: 424B4` (about the same length, so it fits).

2. **0:28.9 to 0:31.5, scene h03, "About 1.1 billion shares x $83" over "Facts: Anthropic final prospectus (424B4), 18 Nov 2026."** The prospectus gives a different number: the company sells 956,351,354 shares, in an offering of 980,000,000. The 1,103,351,354 is in the 8-K of 25 November, after the banks took up their option on 147,000,000 more (row c110). A viewer who opens the named document finds under 1 billion.
   **Fix:** scene h03, `src:` becomes `Facts: 424B4 and 8-K, Nov 2026.` (the wording scene h03b already uses).

## Every screen

| Film | Screen words | Row and source | My sum or reading | Verdict |
|---|---|---|---|---|
| 0:00 | What it sells; CLAUDE, made by Anthropic | c48, c219 | Our own lettering | Right |
| 0:02 | $17 billion of Claude sales, July to September 2026 | c48, 424B4 p.165 | 16,956 million, last column | Right; no source line on this picture (note 4) |
| 0:06 | How Claude customers paid: Subscriptions; Usage fees | c50, c49, F-27 | 6,936 + 26,306 = 33,242, all nine-month sales | Right |
| 0:09 | Sales, not profit; Running the business, day to day | c351, c66 | Operating costs, all four lines | Right |
| 0:11 | Bars $17bn, about $17.5bn; Cost of running the business; Costs a bit above sales | c48, c351 | 9,863 + 1,711 + 2,361 + 3,588 = 17,523; bars about 0.97 to 1, should be 0.968 | Right |
| 0:11 | Booked costs. $17.5bn: our sum | c351 | The filing prints it | **REAL 1** |
| 0:13 | Loss on running the business: $567 million, July to September 2026 | c66 | 16,956 - 17,523 = -567; printed as the operating loss | Right (note 5) |
| 0:16 | Who ends up with the money?; Money goes into Anthropic; CLAUDE, SUBSCRIPTION | c50 | No figure | Right |
| 0:18 | By the end, you'll know: A customer's dollar; An investor's dollar; Who could be left with the bill | none needed | A promise of what follows | Right |
| 0:25 | Anthropic's listing; Investors put in even more | c109, c48 | 119.5 against 17.0 | Right |
| 0:29 | About 1.1 billion shares x $83; November 2026, listing price $83 | c110, c107 | 1,103,351,354 x 83 = 91.58bn; $83.00 is the offering price | Right |
| 0:29 | Facts: Anthropic final prospectus (424B4) | c110 is the 8-K | Prospectus: 956,351,354 | **REAL 2** |
| 0:32 | Private sale $26bn; founders' shares about $2bn | c115, c182 | 313,253,007 x 83 = 26.00bn; 23,648,646 x 83 = 1.963bn | Right |
| 0:34 | What the sale raised; about $119.5bn; Founders' shares included | c109, 8-K | 1,127,000,000 x 83 + 26.00 = 119.54bn; of it 117.58bn was sold by the company | Right; see notes 1 and 2 |
| 0:34 | Bars Raised, Sales, one quarter $17bn | c109, c48 | About 0.14 to 1, should be 0.142 | Right |
| 0:38 | Its chief sold shares; Dario Amodei, chief executive | c219, p.257 | Chief executive since January 2021 | Right |
| 0:40 | Sold 3,378,378 of his own shares | c112, p.299 | His own row; 7 x 3,378,378 = 23,648,646, the number the 8-K says holders sold | Right |
| 0:42 | About $280m, before fee and tax; $280m: our sum | c184 | 3,378,378 x 83 = 280.4 million | Right; "our sum" is true here |
| 0:45 | Promised, years ahead; Anthropic's promise to spend far more | c81, p.178 | 900.9 against 119.5 | Right |
| 0:47 | Bars $17bn, $119.5bn, about $900bn; Committed spend, over many years | c48, c109, c81, c85, c209 | 451.6bn before the end of 2030, nearly all the rest 2031 to 2045; bars about 0.02, 0.13 and 1, should be 0.019, 0.133 and 1 | Right (note 2) |
| 0:51 | Nearly all for computers | c81 | "substantially all ... compute and infrastructure" | Right |
| 0:53 | Why he wouldn't buy that much; Dwarkesh Podcast, February 2026 | c335 | "I can't buy $1 trillion a year of compute in 2027" | Right |
| 0:55 | Compute: the computers that run AI | our gloss | Plain words, not shown as his | Right |
| 0:58 | Supposed: a trillion dollars of computers a year | c28 | "$1 trillion a year for five years" | Right |
| 1:01 | Supposed case, a year: Computers bought, a trillion; Sales, $800bn | c28 | "if it's even $800 billion"; bars about 0.8 to 1 | Right; the case is his |
| 1:04 | The quotation; SUPPOSED CASE; Dario Amodei, 13 February 2026, Dwarkesh Podcast | c28 | Word for word with the saved transcript, from "there's no force" to "that much compute" | Right (note 3) |
| 1:04 | Hedge: protection. Compute: the computers for AI | c350 | Our gloss, shown apart from his words | Right |

## Safe-but-noted (no fix needed to pass)

1. **Does it all belong under "the sale"?** Yes, acceptably. The 8-K gives the public sale, the founders' shares in it and the private sale as one total of about $119.5bn. There were strictly two sales. The card just before, under the same headline, names both parts, and the voice says so too. "Private sale and founders' shares included" would be exact if the scene is being re-made.
2. **The founders' $2bn did not go to Anthropic.** The three-bar chart at 0:47 says only "Raised $119.5bn", without that note and without "about". The gap is 1.6%, and the note stood on the screen 10 seconds earlier.
3. **13 February 2026 is the day the interview came out,** which the card does not say. It is the date of the source, not proof of the day he spoke.
4. **The $17 billion card has no source line of its own;** the next picture in the scene has it.
5. **The $567 million is the loss on running the business only.** The net loss that quarter was $23.291bn, mostly the re-valuing of notes (row c66). The card's own words limit it correctly.
6. **"About $2bn" for the founders' shares is our sum and is not marked as ours.** Shares and price are both in the filings.

## Checks run
- `contract_check.py --stage script`: 0 FAIL, 41 WARN. One WARN is that the screens changed after the last fact review; this report covers that for the opening only.
- `facts.py check`: no saved pulls, so nothing to compare.
- Sources opened: the saved 424B4, the saved 8-K and the saved transcript excerpt. No web page was opened.
- Bar heights were read off stills, to about one part in fifty.

## Handoff note
1. Done: fact check of the opening's screens, film v11. Only this file was written.
2. Result: 2 REAL, two small text changes in `visuals/parts/00_hook.yaml` (then join the scenes and re-make the film).
3. Open doubts: none on the figures.
4. Next: after the re-make, look at 0:11 and 0:29 only; nothing else here needs reading again if nothing else changes.
5. Done as asked: yes, for the opening. Not a check of the chapters' screens.
6. Suggestion: NEW: have contract_check fail when a screen says "our sum" on a figure whose row is not `kind: own`, and when a scene's source line leaves out the document of a row the scene shows.

Facts: Fix first
