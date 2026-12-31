Script sha: 544645ae1875
Claims sha: 6ac139fb99b2
Revision: f86bccf4
Claims blob: ec45ae5eecad0c5b903fd2a4e43a7cd72d591fd1
Spoken sha: e220eef4f669
Screen sha: 97e8c0cc9346
Scope: full

Fact integrity: FAIL
Verdict: FAIL (Facts: Fix first)
REAL findings: 1

The spoken script and the ledger are the same, line for line, as in round 12, and I found nothing wrong in them. The one REAL finding is a new document crop.

## Findings

1. finding-1, REAL (OVERCLAIM; flaws N17, N2). Chapter 4, scene c4b, first picture, `visuals/archive/doc_p25_centre.jpg`, shown over "But the computers typically have to be bought a year or more ahead."
   - On screen, highlighted: "that existing data center capacities cannot meet the AI demand", credited to the Congressional Research Service, IF12899.
   - The document's sentence begins one line higher: "Leading AI developers and some industry analysts have argued that existing data center capacities cannot meet the AI demand". The crop cuts that line off; only the tails of its letters show.
   - So an argument made by AI developers and some analysts reads as a finding of a neutral government body. Anthropic is itself an AI developer, so the cut also favours the film's subject.
   - No claims.yaml row or Sources line holds these words. The scene's row, c298, is the prospectus on buying 12 to 18 months ahead, a different point.
   - Fix, either: (a) start the crop one line higher so the "have argued" line shows and is highlighted too (in `docs.py`, crop top about 463 instead of 475 points; check by eye), and give the words a ledger row; or (b) drop the page and use a made picture with the prospectus text card, which is right as it stands.
2. finding-2, safe-but-noted (THIN). Chapter 3, scene c3c, `doc_p20_cloud.jpg`: the cloud computing sentence is whole, is the Congressional Research Service's own statement, and fits the line. It has no ledger row; c57 does not cover it. Add one with finding-1. A stray "compute." from the sentence before stands unmarked at the start.
3. finding-3, safe-but-noted. Hook, scene h03, `doc_p03_ceo.jpg`: a true crop of the 25 July 2023 Senate record, whose heading runs on to "OFFICER, ANTHROPIC". The credit names the Senate. The page is undated on screen and sits in a sentence about later share sales. The title is still right. Adding "25 July 2023" to the credit would settle it.
4. finding-4, safe-but-noted, carried from round 12. Scene h03's source line names only the prospectus. The 8-K of 25 Nov 2026 is what shows the third share sale closed. Add it.
5. finding-5, cosmetic. Hook, first bankruptcy quote card: "Supposed: $1 trillion of computers, $800bn of sales" drops "a year", which the voice and the earlier card both say. Better: "$1 trillion a year of computers".
6. finding-6, safe-but-noted (package, not the film). `UPLOAD.md` line 67 still credits report R48646, which no screen uses now; handoff 43 says `metadata.json` does too. Also, `packaging.md` calls `thumbnail.png` "WHO KEEPS IT?", while handoff 43 says it is now "CAN CLAUDE PAY?". The packager should correct both before upload.

Findings: 6
REAL: 1

## Items

Every on-screen text was compared by script with round 12's screens. Only six scenes differ: h01, h02, h03, h04, h05 and c4b.

| Changed item | Where | Mark |
|---|---|---|
| "Follow the money" (headline) | h02 | No claim; matches the next spoken line |
| "Two awkward facts" (headline) | h03 | The script's own words |
| "The computer bill and the share sales" | h03 | SOURCED c256; c227, c265, c112 |
| "Dwarkesh Podcast, February 2026" | h04 | SOURCED c28 (13 Feb 2026) |
| First bankruptcy source line: podcast, supposed case, meaning of hedge | h04 | SOURCED c28; finding-5 |
| Second bankruptcy source line, "on that supposed case" | h04 | SOURCED c28 |
| Bankruptcy quote, split over two cards | h04 | Word for word in the saved transcript |
| "But still buying" (headline) | h05 | SOURCED c30 |
| "About $900bn", "Committed spend, the prospectus calls it" | h01 | SOURCED c81; "committed spend" is in the prospectus |
| "Nearly all for computers", now over a server picture, old report page gone | h01 | SOURCED c81 |
| Sales bars, all three years now in together | h00 | Figures unchanged, SOURCED c43 to c45, c48 |
| "Sold shares of his own three times", now on the portrait | h03 | SOURCED c227, c265, c112; finding-4 |
| Crop: Amodei's title | h03 | True to the document; finding-3 |
| Crop: what cloud computing is | c3c | THIN; finding-2 |
| Crop: capacity and AI demand | c4b | OVERCLAIM; finding-1 |
| Six portraits | h03, c2c, c3a, c4a, p1, z2 | Each credited PAINTED PORTRAIT; none is passed off as a photo |
| Remade server, studio and data centre pictures | h01, h04, h05, c1c, c1f, p2 | Credited ILLUSTRATION; no false figure or name seen |

- The four other document crops (Senate cover, board seats, $300 million, contents page) have the same crop settings as in round 12 and match their credit.
- The spoken text in the scenes matches the script in all 52 paragraphs.
- Script and ledger are identical to round 12, so I did not redo its item table. Its marks stand.

## Tool runs

Attached outputs, read and not run again:
- ai_tells: KNOWN-WRONG hits none seen; SAME FACT TWICE list empty.
- fact_diff: 0 fact mentions gone, 0 new. The re-cut Sources lines were already answered in round 12.
- contract_check: 0 FAIL, 41 WARN. The SCREEN-CHANGED warning is the reason for this round. No check caught finding-1.
- facts_check: no saved data pulls in this video.

My own checks: a text comparison of the scene file with round 12's commit; the changed pictures looked at; and the two public PDFs named in `sources.yaml` opened to read the crops in context (both match the sha256 prefixes in `docs.py`). The prompt says not to check facts on the web; I opened these only because they are the documents shown on screen.
Not checked: the filmed hook or any rendered frame, and the timing of cards against the voice.

## Handoff note

1. Done: fact review round 13 of draft 11, centred on the screens changed since round 12; this file only.
2. Checks run: the four attached outputs read; screen texts compared by script; crops read against their documents.
3. Open doubts: none on the spoken text; card timing needs a look in the film.
4. For the next stage: art-director fixes finding-1; source-researcher adds the rows; then a short fact round on scene c4b.
5. Definition of done met: the review is complete; the gate is not passed.
6. Suggestion: the last line below.

Suggestion: NEW: have docpage_quotes print, for every document crop, the full sentence its highlighted words come from, and fail when the crop starts or ends mid-sentence without a ledger row that holds the whole sentence.
