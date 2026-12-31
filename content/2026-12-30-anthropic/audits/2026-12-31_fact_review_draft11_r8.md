Script sha: 544645ae1875
Claims sha: 1df9d2976f18
Revision: 27ebfff1
Claims blob: 87283c30a7656bfba2c5457ba0283457786932be
Spoken sha: e220eef4f669
Screen sha: 1e7ca070682c
Scope: full

Fact integrity: PASS

Facts: PASS. No on-screen word in the opening says more than its source.

What was opened and what was not: every opening scene (h00 to h05b) word by word, in the plan (`visuals/SCENES.yaml`), in the built page and on 18 stills of the local film `WORK/art56/opening-test.mp4` (h02, h03 and h05 read in the built page only). The rest of the script was read in full. For the body, all 301 ledger quotes were matched by a throwaway script to their saved files (0 not found), and the body's screen words are identical to those before commit befa863d; its rows were not each re-read by hand in this round.

## Findings

None is REAL.

1. **Cosmetic. h04b, third picture (bars).** The left bar reads "A TRILLION" over "Computers bought a year", with no dollar sign, beside "$800BN" over "Sales". Read alone it can mean a trillion computers. c28: "$1 trillion a year". The headline and first card of the scene both say dollars, so nobody is told a false figure. Better: "$1 trillion".
2. **Safe but noted (THIN). h04c, "Hedge: protection if a bet goes wrong" (c350).** The row's quote is word for word in the filing (the "Hedging, Pledging, and Insider Trading" paragraph, page 279): investment strategies "that hedge the economic risk of owning our equity securities". That shows the word used for guarding against a loss; it is not a definition, and the row says so. The gloss is right and is ours. It has no line in the script's Sources section.
3. **Safe but noted. h04c, place of the gloss.** It stands between the quotation and the name "DARIO AMODEI". c350 says never to show it as his. It is outside the quotation marks and in another colour, so it is not presented as his words. Starting it "Our note:" would remove the doubt.
4. **Safe but noted. h05 lists c28 only.** "Why he wouldn't buy that much" and "The risk of going bankrupt" rest more closely on c335 ("I can't buy $1 trillion a year of compute in 2027 ... then you go bankrupt"). Add c335.
5. **Safe but noted. `visuals/media_manifest.json`** gives the two drawn backdrops (dr_p03_months, dr_p03_till) the source "GPU job: Z-Image-Turbo". `visuals/drawn_hook.py` draws them. Not on screen.

Findings: 5
REAL: 0

## Items

| Scene | On screen | Row and source | Mark |
|---|---|---|---|
| h00 | "Anthropic: $17bn in one quarter"; "$17bn of sales in three months"; "Sales, not profit" | c48, 424B4: revenue $16,956 million, third quarter of 2026 | SOURCED |
| h00 | "Three months of 2026: July, August, September" | c48, same quarter, ended 30 Sep 2026 | SOURCED |
| h00b | "One quarter beat three years"; "Against 2023 to 2025" | c43, c44, c45, c48: 41 + 386 + 4,585 = $5,012 million, against $16,956 million | SOURCED |
| h00b | Bars "$41m + $386m + $4.6bn" and "$17bn", drawn from 5.012 and 16.956 | same rows; rounding right | SOURCED |
| h01 | "A $900bn promise"; "About $900bn"; "committed spend, the prospectus calls it"; "Nearly all for computers" | c81: "approximately $900.9 billion, substantially all of which is related to compute and infrastructure" | SOURCED |
| h02, h03 | "Who ends up with the money?"; "Money goes in"; "Follow the money"; "Two awkward facts"; "The computer bill and the share sales" | no figure; names what follows | no claim |
| h03b | "Nine months of 2026: January, September" | c71, nine months ended 30 Sep 2026 | SOURCED |
| h03b | "26% at most, on serving paying customers", "Jan to Sep 2026 (our sum)"; plan line "Most did not serve paying customers" | c255, c256: 4,812 / 18,808 = 25.6%; the rest 74.4%. Both inputs opened in the filing | SOURCED (our sum, said on screen) |
| h03c | "Dario Amodei, chief executive"; "Its chief sold shares"; "His own share sales" | c112, c227, c265 | SOURCED |
| h03c | "June 2025: Sold to the company" | c227: "we commenced a tender offer"; he "sold shares" in it | SOURCED |
| h03c | "April 2026: Sold to shareholders" | c265: "a syndicate of stockholders commenced a tender offer"; he sold in it | SOURCED |
| h03c | "November 2026: Sold when shares went public" | c112: his own line in the selling-holder table, 3,378,378 shares | SOURCED |
| h04 | "The computers could sink him"; "The danger: buying too many"; "Dwarkesh Podcast, February 2026" | c28, c335 | SOURCED |
| h04b | "A supposed trillion-dollar order"; "Supposed case: a trillion dollars a year of computers"; "$800bn" sales | c28: "$1 trillion a year"; "if it's even $800 billion". Shown as supposed on every card but the gloss of "compute" | SOURCED (finding 1) |
| h04b | "Compute: the computers that run AI" | plain-word gloss, spoken in the script; matches how c28 uses the word | SOURCED |
| h04c | "There's no force on earth, there's no hedge on earth that could stop me from going bankrupt if I buy that much compute" | c28: one unbroken passage, word for word, in the order spoken. Name, 13 February 2026 and podcast on the card; "Supposed case" stays with it | SOURCED |
| h04c | "Hedge: protection if a bet goes wrong" | c350 | THIN (finding 2) |
| h05 | "Why he wouldn't buy that much"; "The risk of going bankrupt" | c335, c28 | SOURCED (finding 4) |
| h05b | "But still buying"; "We're buying a lot. We're buying a hell of a lot." | c30: word for word, both sentences together, same interview; name and date shown | SOURCED |

No "?" placeholder is drawn: `page2.html` no longer draws one, and none is on the 18 stills looked at.

Claims made in words: "most" (h03b) holds at 74.4%; "nearly all" (h01) is the filing's "substantially all"; "three times" (h03c) matches the three sales above. No "first", "record" or "never" claim is on screen in the opening.

Deals (rule 7): none added.

## Tool runs

- fact_diff: 0 gone, 0 new. Two body Sources lines changed (c155, c157), both following a reworded sentence. c155 was opened and supports its line; the c157 line was not re-read in the filing this round.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE are both empty.
- contract_check (script stage): 0 FAIL, 42 WARN. LEDGER-CHANGED names c350 only: opened, finding 2. The two CLAIM-WORDS lines are about chapter 4 (c4e), not the opening.
- facts_check: no saved data pulls in this video, so nothing to compare.

Handoff
1. Done: opening screens checked; Facts: PASS.
2. Checks: as listed above.
3. Open doubts: none on the facts.
4. Next stage: re-film, then the fresh opening review. Finding 1 is a one-word screen change; it would make this stamp stale.
5. Definition of done met: yes.
6. Suggestion: see the last line.

Suggestion: have card_sources.py warn when a chart mixes a value with a currency sign and one without ("A trillion" beside "$800bn").
