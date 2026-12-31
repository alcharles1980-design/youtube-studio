# Handoff: source-researcher to story-editor (30 Dec 2026; updated 31 Dec 2026: lead title B, rows c253 to c257)
1. **Done:** `claims.yaml` (257 rows: 179 primary, 49 secondary, 29 our own sums; 179 of the 228 sourced rows, 79 percent, are primary), 45 saved source files in `research/sources/`, a ten-year SEC data pull in `research/data/`. Ledger boxes of status section 1 (claims, R14, R27) can be ticked on these. 0 money.
2. **Checks run:** `quote_ground.py` 0 FAIL, 1 WARN (c116: "half a million" is written in words); `evidence_check.py` 0 FAIL; `xbrl_match.py` 0 FAIL; `facts.py check` PASS; `contract_check.py --stage script`: no CLAIMS, QUOTE, XBRL or EVIDENCE failure and all 29 sums agree; its 2 FAIL are the next stage's (STORY: `metadata.json` type; R14: the outline table). `safety_check.py`: 1 FAIL, the empty script template.
3. **Open doubts:** the lists "What the title must prove", "Quotes" and "Not verified" below.
4. **For the next stage:** everything below. Set `metadata.json` "lead" to "Larry Ellison" (the ledger's spelling).
5. **Definition of done met:** yes for the ledger, except the 1995 Smithsonian oral history, asked for first and not read: the museum's site was down all evening. No outline exists yet, so rows cover what the story could need. The Sources section of `script.md` waits for a script.
6. **Suggestion:** NEW: when a rival's or a press account of an old case exists, search the company's own next 10-Q first. Here the press says Oracle was charged with "double-billing"; Oracle's 10-Q of January 1994 says the SEC's complaint "did not allege any fraud". One wrong word about a living man's company would have gone into the 1990 chapter.

## What the title must prove: "Larry Ellison: From Near Bankruptcy to a $300 Billion Bet"
Albert chose it as the lead on 30 Dec 2026, 23:22 ET (relayed by the main chat). `metadata.json` still carries the other title: not mine to change.
**"Near bankruptcy": carried, with care.**
- c254: Ellison told Oracle's own conference on 11 November 2007 that his finance chief had said the company "teetered on bankruptcy" (the reporter's words). c253, his own words there: "I drove the company into a brick wall at 150 miles per hour" (two reporters, small words differ).
- c60, c61: a "near death experience" and money "to meet payroll" (employee 18, Computer History Museum). c58: "appeared to be on the verge of bankruptcy" (the Academy's biography).
- The numbers beside it: first losing year (c54), short-term debt from 42.5 to 180.1 million dollars in a year (c62, c63), the banks' credit line cut (c59), Nippon Steel's money (c66, c67).
- Limit: **no filing from 1990 or 1991 is online, so no filing uses the word.** Oracle never filed for bankruptcy. Say "close to", and who said it.
**"$300 billion": carried by one primary row, c121**, OpenAI's own statement of 23 September 2025: "exceeds $300 billion ... over the next five years".
- Oracle's 10-Q, 10-K, proxy and results release never contain the word OpenAI (c122). Never "the filing shows it".
- Two primary bridges to the name: Oracle's release of 1 February 2026 lists OpenAI among its largest cloud customers (c123); its finance chief said on 14 December 2026 that OpenAI's part is in "our audited RPO" (c124). She gives no figure. Nor do we.
**"Bet" is our word, not a source's.** The 300 billion flows from OpenAI to Oracle: Ellison is not giving Altman the money, he is building ahead on a promise to be paid. What he has at stake: c133, c156, c164, c183. Say which way the money goes in the first minute.

## The three strongest facts
1. **1991 beside 2026 (our sum):** in the crisis year Oracle owed 19 cents for every dollar of yearly sales; today 1.73 dollars (c65, c163). Always with the other side: then it was losing money, now it earned 9.7 billion in six months (c180).
2. **"I had no choice" (c72 to c75):** Ellison on 1990 in his own words, published by the Academy and heard on a copy of the recording. The scout had found none. Then "You pay a price for growing too rapidly" (c76, press) and the brick wall (c253).
3. **What happens if they cannot pay, from Oracle's own risk list (c183), and rent that outlasts the customer's contract (c184):** leases of 15 to 19 years against a five-year promise.

## The spine, by scenes
1. South Side, twelve years old: he learns he is adopted (c04). 2. Leaves college at 21, guitar in the car; "So I decided to stop trying" (c14, c15); "she told me I lacked ambition" (c16). 3. Four men and IBM's own published paper (c28 to c34); the name from a CIA project (c20, c22); a balance sheet with made-up numbers (c40). 4. "Like sailing in a hurricane" (c45), then 1990 to 1991 (c47 to c78). 5. One rival a year (c80, c81). 6. "Complete gibberish", 2008 (c85); flat sales for four years while 92.6 billion went on its own shares (c244, c250). 7. White House, January 2025 (c114 to c119). 8. Orders jump to 455 billion (c235); OpenAI names its price (c121). 9. The bill (section 10 of the ledger). 10. "I have no idea how it ends" (c240): the last line, said in 2016.
His own test of the boom (c238): the money "is going to have to be translated into products that are sold". Press report, unheard: best turn in the ledger if it can be heard.

## Three spoken figures that are easy to get wrong
- **263 billion** (c133): leases not yet started. Disclosed, so never "hidden"; no customer named, so never "for OpenAI". Down from 288 three months before: the filing gives no reason, and leases also leave this line when they start (c139).
- **638 billion** (c142): signed orders, about 15 percent due in 12 months (c143). Down from 664; part of the fall is a US export rule, not OpenAI (c150).
- **No customer is a tenth of sales** (c181), true to May 2026. It must be in the film.

## Quotes: how far each is confirmed
78 rows hold the words of a named person; 51 of them are Ellison's (3 written statements among them).
- **22 confirmed against a recording** by speech recognition, not by a human ear (all Ellison): 1997 c03, c04, c09, c10, c18, c73, c75, c82, c83; 2016 c13 to c17, c35 to c37, c42, c45, c84, c239, c240. What was heard: `research/sources/recordings-heard-2026-12-30-academy-1997-and-usc-2016.txt`.
- **6 tidied by the Academy** (1997: c05, c06, c08, c34, c72, c74): the recording says the same in other words. **"I had no choice" is heard; the rest of c74 is the published wording.** Each `recording_check` names the words that are the same in both: voice those.
- **28 official transcripts read, not heard**: Oracle's call of 14 December 2026, the US government's record of the White House event (c116 to c119), the Computer History Museum. 5 written statements: never say he was "heard" saying them.
- **17 not heard**, all press, all Ellison: listed below. Two of them (c39, c253) are carried by two reporters who were in the room.
YouTube asked for a sign-in and the Internet Archive is closed to this workspace; neither was worked around.
**Quotes read only in the press, not confirmed:** c24, c39, c40, c41, c253, c255, c256, c257 (keynote of 11 November 2007), c76, c77 (1991), c85, c86 (2008), c87, c88 (2012), c113 (2024 dinner), c237, c238 (call of 9 September 2025). To hear first: c253, c238, c85, c86, c113.

## Sources that disagree (use the row's note)
- Leaving college: the biography has two exits, the first when his adoptive mother died (c11, c12); in 2016 he told one exit and another reason (c14, c15). "Twice" rests on the biography only.
- He later called 1990 Oracle's "only loss quarter"; the record has two and a losing year (c54, c56). Do not voice "only".
- First product: June 1979 in Oracle's filing (c31), 1977 on IBM's page (c33). Use the filing.
- Founding month: May 1977 (1994 filing), June 1977 (2026 proxy). Say 1977.

## Not verified
- **Smithsonian oral history, 1995:** page `https://americanhistory.si.edu/comphist/le1.html`, "temporarily unavailable" on every try, 30 and 31 Dec 2026. Read it before the script is locked: his account of Ampex, the CIA and 1977 should be there.
- The New York bondholder ruling (2026 NY Slip Op 52072(U)): caption read, text not. c203 and c204 are press. A person must read it before any of it is spoken.
- The SEC's 1993 complaint itself, and the 1990 and 1991 annual reports: not online. We have Oracle's later filings.
- Who the 15.7 billion dollar lender is: Oracle's 10-Q and Broadcom's 10-K describe the same loan without naming each other (c223, c224). Our reading, say so. That the chips are OpenAI's is a press headline: no row.
- A filed figure for any Oracle stake in Stargate; any newer revenue figure from OpenAI itself than end 2025 (c127).
- His sworn testimony of 10 December 2026: press only, not about AI (c108). One line at most.

## What expires when
| Day | What | Rows |
|---|---|---|
| 15 Jan 2027 | our guard: both lawsuits | c199 to c204 |
| 30 Jan 2027 | our guard: OpenAI (a public S-1 would print the Oracle terms), New Mexico, the hearing | c121, c127, c128, c132, c197, c234, c108 |
| 1 Feb 2027 | our guard: the US rule's 90-day grace period | c150 |
| **11 March 2027** | **Oracle's next results (its own expected date)**: every latest figure | see `stale_after` |
| June 2027 | next annual report: the risk wording and "no customer is a tenth" | c181 to c187 |
| Aug to Sep 2027 | his age, shares and pledge (next proxy) | c96, c99 to c104 |
