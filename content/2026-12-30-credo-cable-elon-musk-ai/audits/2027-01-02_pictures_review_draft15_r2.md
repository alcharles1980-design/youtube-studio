Script sha: c8aafff98fad
Claims sha: 309f5b7415ab
Revision: 2ea5ad31
Claims blob: 599e7a990106d516a7a57bf7d45362139c2b53d5
Spoken sha: ba3d22e42b68
Screen sha: 399be3c0e482
Scope: full

# Pictures review, draft 15, round 2

Looked at: every attached sheet, all 92 check stills, one frame from every screen of the body (282, cut from probe_5fps.mp4) beside the words heard at that moment (`voice/narration_words.json`), 36 pictures with hands, people or odd objects from their source files, and all 295 picture files compared for repeats, mirrored included. Times are video time (body time + 37.8 s).

## Findings

1. **REAL. P17, 5:40 to 5:46, cr_p17_04 and cr_p17_03: the screen gives a wrong name to a share price.** "OPENING PRICE: $10 A SHARE", and just before it "$10, a share at the start" under "first day of trading". The row behind both (c97, the prospectus) says "The initial public offering price per share is $10.00". That is the price the shares were sold at before trading. An opening price is the first trade on the market, a different number, and no row holds it. Flaw P10. Fix: cr_p17_04 "Sold at listing for $10 a share", small line "the offer price, 27 January 2022"; cr_p17_03 "$10: offer price per share".

2. **REAL. P40, 13:17.7 to 13:20.2, the NASA rocket (nasa_ksc_20200306_ph_awg07_0001): right picture, wrong sentence, and the date on screen fights the date in the voice.** The voice finishes "SpaceX already owned xAI" at 13:17.7, just as the picture starts. While "SpaceX has owned xAI since February 2026" is up, the voice says "On 6 July 2026, it took over". A viewer reads one takeover date and hears another. The card also has 21 words for 2.5 s. Flaw P6. Fix: drop the filler before it (cr_p40_02, "The other side of this story", 13:15.1) and start the rocket there. It then sits on its own sentence and is up for about 5 s.

3. **REAL. P24 into P25, 7:51.2 to 7:54.4, cr_p24_02: a giant "-$28.4M net loss" under "A FLAT, LOSING YEAR" while the voice says "When the growth did come, it came fast".** "Credo lost money" ends at about 7:51.4, so the number is up for almost the whole of the opposite statement, and "Then growth came fast" arrives after that sentence is over. Flaw P6. Fix: put "Net loss: $28.4M" as the tag on the bar page before it (cr_p24_01, in place of "Hardly higher"), remove cr_p24_02, and start cr_p25_01 at "When the growth". The loss figure comes back at 8:18 anyway.

4. **REAL. P19, 6:49.2 to 6:51.8, cr_p19_07: three hands on one coil of cable.** Two arms come from the top corners and a third from the bottom right, all alike, in the sharp centre of the frame, with nobody visible. Flaw P31. Fix: repaint with two hands, or with hands taking a coil out of a nearly empty box.

5. cosmetic. P25, 7:59.6, cr_p25_03: a large factory worker in profile sits right beside "BILL BRENNAN". The dozen colleagues in the same uniform make a mix-up unlikely, so I do not call it REAL. Fix if touched: crop or darken the front man. cr_p09_03 (2:21) also has an invented technician beside Brennan's name, but the head is out of frame.

6. cosmetic. P15, 4:45, cr_p15_04: "They leave Marvell" shows two men in hard hats and overalls. The two founders were chip design engineers. Fix: office clothes, or boxes on an empty desk.

7. cosmetic. P15, 4:47.7 to 4:57.5, cr_p15_05, 06, 07: three blurred-background cards in a row, about 10 s, and the first highlights "Founded in 2008" under the headline "FOUNDED 2008". Fix: a picture in place of cr_p15_05.

8. cosmetic. Other late beats: cr_p17_07 "AI came later" (5:54) sits on "Yet when Credo listed its shares"; cr_p22_05 "31 May 2023" (7:33) sits on "And after a year in which one buyer". Neither misleads.

9. cosmetic. The tag touches the label under the bars: "Hardly higher" on "Year to April 2023" (7:46, cr_p24_01), and the same crowding on cr_p25_06 (8:10) and cr_p39_02 (13:01). Fix: move the tag down about 20 px.

10. cosmetic. Two- and three-line source boxes start about 15 px from the left edge, half the 3 vh margin (P23): 3:48, 7:18, 9:37, 10:07, 11:05, 14:34, 14:59. Nothing is cut off.

11. cosmetic. The NASA credit is 19 px at 720p, too small for a phone. Fix: the size of the source lines.

12. cosmetic. P30, 10:02, cr_p30_03: "2 dollars from one buyer / IN 3 year to May 2025" reads oddly in two rows. Fix: one line, "2 of every 3 dollars".

13. cosmetic. P41, 13:46, cr_p41_04: "FY2025" is never explained. Fix: "the year to May 2025".

14. safe-but-noted. Many plugs look like office network, USB or mains plugs (cr_p33_02, cr_p11_09, cr_p43_04, cr_p16_01). The opening the owner accepted does the same, and the closing line says most pictures are AI illustrations.

Checked and clean: the rings (30, 51, 52, 63, 85, 90, 99.9%) and bars fit their numbers, and every fall is drawn as a fall. The highlighted words on the document cards I compared with their rows are the source's own. Customer A, D and E, who bought whom, and the deal dates match claims.yaml. No picture appears sharp twice, mirrored or not. No gibberish lettering stands out. The NASA photo is a real Falcon 9 of 6 March 2020, credited and labelled as 2020. Nothing new in the opening.

Findings: 14
REAL: 4

## Improvement ideas

1. Where a beat has run late, drop the filler picture instead of letting the next fact slide onto the following sentence.
2. Give "Credo lowered its own forecast" a picture of less: a nearly empty box or a shorter order sheet.
3. Break up the founders' passage with one real object, such as a chip drawing.

## Verdict

The film is varied, readable and mostly exact, and its charts are honest. Four short spots would mislead or put off a viewer, and each has a small fix that needs no new voice.

Pictures review: FIX FIRST

Suggestion: make the SCENE-VOICE check FAIL, not WARN, when a picture's own words have ended before it appears (under 0.3 s of overlap); it would have caught findings 2 and 3.
