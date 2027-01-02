Script sha: 78562c87e958
Claims sha: f92225b48d96
Revision: 6bc76e2c
Claims blob: 5e10b3c0ad0c62c667ba91d18faf06d2be34ac7a
Spoken sha: 46395da02bfb
Screen sha: 5e661b6f7343
Scope: full

What I looked at: every hook, early, late and chapter-break sheet and every still of pack d8dc2e2a; one frame near the end of each of the 243 body pictures, from `WORK/mv/phone-720p.mp4`; and the changed screens, the join and 16 pictures with hands or people from `WORK/mv/master-1080p.mp4`. Times are film time (opening included). Not checked: motion between sampled frames, and sound.

The changed screens, as filmed:
- c3h, 5:44-5:50 (film time; 5:59 is the plan's time): title "CHARGE AGAINST NET LOSS" and four two-line year labels. Whole, large, no overlap, bars to scale, each charge deeper than its loss as the voice says. Right.
- c6gb, 12:41: "That time the announcement gave a purpose", over "what the money was for". Right.
- c6j, 13:20: source line now dates the 10-Q. It fits on one line. Right.
- c6kb, 13:39: "...if both happen (our sum)". Three lines, clear of the ring, whole for 4.0 s. Right.
- c4g (7:43) and c4kb (8:53): see finding 3.
- Join at 58.8 s: a clean cut. The opening's last card is gone in the first body frame, the new headline and label then fade in alone. No black frame, no double text.

## Findings

1. P37, 14:25.6 (c7bb.1), and P10, 2:49.4 (c1g.0). P27. cosmetic. Two labels with a figure are up for only 1.6 s: "46% of sales, Aug to Oct 2026" and "2019: $5.5m settlement with the SEC". Each picture itself stays 2.5 s or more, the 46 is spoken as it shows under "A distributor is nearly half", and the $5.5m is extra to the spoken line, so nobody loses the story. Fix when next filmed: start both labels with the picture.
2. P20, 5:44-5:50 (c3h.0). P23. cosmetic. The new second label line ends 29 px above the bottom edge at 1080p, just under the 3 vh (32 px) margin. Nothing is cut. A player's progress bar could cover it while the controls show. Fix: lift the chart box about 20 px. The losses chart at 5:32 has the same low second line under its first bar.
3. P25, 7:43 (c4g.1) and P27, 8:53 (c4kb.1). P6. safe-but-noted. The new words "Nvidia: other parts" and "He was not explaining the investment" are in SCENES.yaml and map.md but are never drawn: a list replaces the label on both pictures. What the viewer sees ("Nvidia: processors, network cards, switches"; "Not about the investment") agrees with the voice. Fix: none on the film; the map should list only what is drawn.
4. P35, 13:34 (c6k.1). NEW. cosmetic. "About 34.7M shares" sits over "Marvell shares, at most": the word comes twice. Fix: "About 34.7M" over "Marvell shares, at most (our sum)".
5. P29, 9:50 (c5e.0). P31. cosmetic. The loyalty card's beans are uneven: nine large and four small in the last corner. It still reads at once as a stamp card, for 2.5 s. Fix: an even two-by-five card if it is ever remade.
6. Whole film. R18a. safe-but-noted. Number screens use blurred copies of photographs seen elsewhere in the film (for example the chip designer at 1:00 and behind 12.9M at 13:20). They are too soft to read as a repeated picture. Fix: none.

Findings: 6
REAL: 0

Checked and clean: no wrong or contradicting number against the voice; rings and bars to scale; no unmarked real face; hands, pens, folders and handshakes whole at full size; no readable false lettering; chapter breaks dip cleanly with no stacked text; the AI-pictures line is up at the end. The contract check's SCENE-PAGE failures say the built page lacks the opening's source lines; they are on screen in the film itself. Its PICTURES-REVIEW failure is this review being due.

## Improvement ideas

1. Hold every label that carries a figure for at least 2.5 s, or start it with its picture.
2. Keep chart labels inside the 3 vh margin when they wrap to two lines.
3. On the two list screens, drop the unused label text from the scene file, so a reviewer is not sent to look for words that are not there.

## Verdict

The changed labels are correct, readable on a phone and beside the right words, and the approved opening joins the body cleanly. I found nothing in the film that would mislead, confuse or put off a viewer; what is left is cosmetic.

Pictures review: PASS

Suggestion: make map.md from the built page's drawn elements rather than the scene file's text, and have it list every label with a figure that is up for less than 2.5 s.
