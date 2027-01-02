Script sha: 78562c87e958
Claims sha: f92225b48d96
Revision: 28577cd3
Claims blob: 5e10b3c0ad0c62c667ba91d18faf06d2be34ac7a
Spoken sha: 46395da02bfb
Screen sha: 232e283ca3ce
Scope: full

Times are video time (body clock + 58.8 s). Looked at: every attached sheet (which hold the pack's stills), one frame of each shot of the body from probe_5fps.mp4 beside the words spoken, and the source picture files. Not repeated here: the opening's push-in size and 2.0-2.5 s holds (accepted by the owner).

## Findings

1. **REAL. 16:03-16:07, P41, c7hb.1 (mv_p41_08). P10.** The card reads "AMAZON right to buy Marvell" and "GOOGLE right to buy Marvell". That says they may buy the company. The voice says "rights to buy in", and the earlier card had it right ("a right to buy Marvell shares"). The third row, "EARNED", is also set like a third company. Fix: "right to buy shares" on both rows; move "mostly earned by ordering chips" to a small line below.
2. **REAL. 7:08-7:17, P23, c4d (mv_p23_05, mv_p23_06). P10.** The three texts are hard to decode and blur who helps whom: headline "So Nvidia helps its buyers?", then "On that reading: $2bn to its buyers' helper", then "On that view, it helps buyers buy less" ("it" reads as Nvidia). The voice says Marvell helps Nvidia's customers buy less from Nvidia. Fix: headline "Helping its customers buy less?"; labels "$2bn into Marvell" and "Marvell helps them buy less Nvidia, on that reading".
3. **REAL. 12:33-12:38, P33, c6g.0 (mv_p33_03). P6.** The headline "What Lumentum's money was for" stands for about 5 s over Nvidia's list of competitors, while the voice is still on "that same list of networking competitors". The purpose of the money is first spoken at about 12:38. Headline and card contradict each other. Fix: headline "Both on Nvidia's rival list" for this picture; start the present headline with c6g.1.
4. **REAL. 14:39-14:44, P38, c7d.0 (mv_p38_01). P10.** Document card "THE EARNINGS CALL" with "Murphy took the worry head on" and "Will AI spending last?" in yellow highlight. On the other document cards (annual report, proxy, 10-Q, warrant filing) the highlighted words are the source's own. These are ours, so a viewer takes them for a quotation; "head on" is also praise the voice does not give ("spoke to"). Fix: use the ledger's real words (c238), "We understand investor concerns", or drop the document style.
5. **REAL. 7:10-7:15, P23, c4d.0 (mv_p23_05). P1, P31.** The banknote fills the frame: it reads "10J" and "100" on the same note, with gibberish words and an invented portrait. It is plainly not a dollar while the voice says "2 billion dollars". Fix: remake with the bundles edge on, as in the opening.
6. **REAL. 10:37-10:40, P30, c5h.2 (mv_p30_06). P1.** The clipboard has a large misspelt title, roughly "DISCOUNTO RAGGISTRLO", in the centre of the frame. The lettering check missed it. Fix: remake with a blank sheet, or blur the title out.
7. **REAL. Same picture twice, both times sharp, only mirrored. P28, R18a.** (a) Two microphones on a round table: 8:41 (mv_p26_09, CNBC) and 12:00 (mv_p32_06, the UBS stage), so two different events get one picture. (b) Rows of green boards with fans: 1:05 (mv_p01_31) and 15:31 (mv_p40_05). Fix: one new picture for mv_p32_06 and one for mv_p01_31.
8. **REAL. 16:22-16:25, P42, cz "Next results" card (mv_p42_31). P10, P29.** A numbered list splits one fact in two: "1 No date yet / 2 As of 30 December 2026". Read quickly, the second row is a results date. It is also a plain word card repeating the label shown just before it ("Next results: no date yet"). Fix: drop the card; keep the lectern picture and add "as of 30 December 2026" to its label.
9. **cosmetic. 3:10, 6:17, 8:55 (mv_p11_04, mv_p21_06, mv_p27_04).** Numbered word cards that only repeat the sentence over a blurred photo; "No cause given" above "The filing gave no cause" says it twice. Fix when convenient: a picture with one label. The cards that list separate things (7:47, 16:40) work.
10. **cosmetic. 6:01-6:03, P21 (mv_p21_02).** A third gloved hand, blurred, comes in at the bottom of the frame. It can pass as a colleague's. Fix: crop or remake.
11. **cosmetic. 2:05, P8 (mv_p08_04).** The hard drive is not a real object: a square plate sits on the disk and a green board shows through it. It still reads as a disk drive.
12. **cosmetic. 9:50, P29 (mv_p29_04).** The loyalty card has unevenly sized stamps, four small ones crowded at the right.
13. **cosmetic. 12:08, P32 (mv_p32_08).** A faint line rises on the paper while the voice says the valuation came down. Small, and the next picture falls steeply.
14. **safe-but-noted. 14:59, 15:02 (mv_p39_03, mv_p39_04).** Orange pipes for "he wanted a stake" and two people with books for "our reading": loose links to the words, carried by the labels.
15. **safe-but-noted.** About 50 number cards use a mirrored, blurred copy of another picture in the film as backdrop. The blur hides it, but the near-copy check reports 0 because near_copy.py never compares a mirrored version.

Checked and sound: bars and rings fit their numbers by eye (2.4%, 6.3%, 22%, 33%, 68%, 84%, 85%); losses and write-downs hang below the line; the share price fall is drawn as a fall. No invented person is presented as Murphy, Huang or Hurlston. Chapter breaks are clean. No text is cut off or under 32 px except the closing AI line, which holds for about 8 s.

Findings: 15
REAL: 8

## Improvement ideas

1. Two-name cards (who paid, who owns) should always carry the object in the small text: "shares", "a stake", "$2bn".
2. Keep the yellow highlight for the source's own words only, so a viewer can trust it.
3. The data-centre aerials and server aisles are many; a close object tied to the sentence would freshen chapters 4 and 7.

## Verdict

The film is clear, its charts are honest, and most pictures show what the voice names. Eight small things would mislead or put off a viewer: four wordings, two pictures with false lettering, two repeated pictures and one confusing card; each has a short fix.

Pictures review: FIX FIRST

Suggestion: make near_copy.py compare each picture with the mirrored version of every other one, and fail when both are shown sharp; run the lettering check on a crop of every paper and banknote.
