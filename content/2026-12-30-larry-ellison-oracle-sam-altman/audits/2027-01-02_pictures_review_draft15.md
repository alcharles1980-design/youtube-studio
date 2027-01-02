Script sha: 2f73a22d3af7
Claims sha: a9c5cd8e9cd6
Revision: 02a3ea21
Claims blob: 8141c51c59fcd5d3a8e2ac817f4f324d99fdcdad
Spoken sha: a030b872033a
Screen sha: c2ce4d59ad16
Scope: full

# Pictures review, draft 15, round 5

Looked at: all 43 picture sheets (258 pictures), all hook, early, late and chapter-break sheets, and 19 source pictures at full size. Tool outputs were read, not run.

Score: 82 of 100 (my own judgement; the prompt sets no scale).

## Findings

1. **P39, or_p39_01, "In 1991, Ellison had said".** REAL. P31.
   - Seen: two tower cranes share one single arm. The arm runs unbroken from the left mast to the right mast, high against a plain pink sky. No such crane exists.
   - Why it matters: it is the main object in the frame, it stands alone against the sky, and it opens the scene.
   - Fix: make it again with one crane, its arm ending in open sky, or with two cranes well apart.

2. **P44, or_p44_09, "its leases and customers' contracts typically don't line up".** REAL. P14, P29.
   - Seen: a blue book and an orange book of the same size and thickness, side by side and level top and bottom. They line up exactly.
   - Why it matters: the picture says the opposite of its words, for about 4 s, on the main point of the lease passage. Its own note asked for one very thick and one very thin document.
   - Fix: one very thick document beside one very thin one, or a long strip beside a short one, with ends that plainly do not meet.

3. **P34, or_p34_02, "That's the size of a partnership ... and not the money Stargate intends to invest".** REAL. P14, P29.
   - Seen: a wall of identical cartons in stacks of equal height. The label reads "A partnership, not Stargate's $500bn".
   - Why it matters: the line separates two different amounts, more than $300bn and $500bn. The picture shows equal piles, or simply a warehouse. Its note asked for two stacks of clearly different height.
   - Fix: two separate stacks, one clearly taller, near 3 to 5, with both tops in the frame.

4. **P32, or_p32_06, "more than four times what they were a year before".** REAL. P14, P22.
   - Seen: 14 identical blue books in a pile beside one identical blue book. The label reads "Signed orders: over four times a year before".
   - Why it matters: the books are easy to count and the picture works as a chart. It shows 14 to 1 for a figure of a little over 4 to 1, which overstates Oracle's growth in a video about its numbers.
   - Fix: a pile of four or five books beside one.

5. **P15, or_p15_01, "Then the company grew".** REAL. P3.
   - Seen: a 1980s office of beige box computers with a modern black flat screen on a stand behind the front right computer, and another at the right edge.
   - Why it matters: the scene is about Oracle in the 1980s; flat desktop screens came much later. The screen is in the sharp front part of the picture.
   - Fix: remove the flat screens, or crop or make the picture again with box screens only.

6. **P13, or_p13_03 and or_p13_01.** Cosmetic. P3. Each has a small dark flat screen at its edge in a 1970s room. The finished P13 still crops it out of or_p13_03, and it is tiny in or_p13_01. Fix: keep the crop, or paint them out.

7. **P31, or_p31_01, "Oracle came in by the front door".** Cosmetic. P29. The door is shut, straight after a side door that stands open. It does show a front door. Fix: an open door would finish the idea.

8. **P30, or_p30_05, "fueling unlimited demand".** Cosmetic. P31. Server cabinets stick out of the backs of the lorries. At film speed it reads as lorries loaded with servers. Fix: closed lorries, or servers inside an open back.

9. **P48, or_p48_03, "all the money being spent on training artificial intelligence".** Cosmetic. P1. The chips carry letter-like marks that are not letters, and a stray chrome gadget sits among the pipes. No word can be read. Fix: plain chip tops.

10. **P47, or_p47_05, and P22, or_p22_03.** Cosmetic. P1. There are a few false marks on the blue book's spine, and blurred false print on the magazine sheet. Fix: wipe the spine; leave the blurred press.

11. **P28, or_p28_01, "gave up the chief executive's job".** Cosmetic. P31. The unscrewed name plate still has a stud in each corner, with six loose screws around it. Fix: empty holes and four screws.

12. **P42 and P50, the 1991 / Now table.** Safe-but-noted. P27. The legibility tool counts 47 words in 4.6 s and 45 words in 4.0 s. The table builds up over the film, so much of it is already known. Fix if easy: dim the old cells and light only the new ones.

13. **Opening, h00 and h02 source lines.** Safe-but-noted. P16. The contract check fails both. The $300bn is OpenAI's own figure and the wall quote is Network World's, so the lines shown name the right sources. No change asked.

14. **Whole film, AI disclosure.** Safe-but-noted. R18i. The contract tool says disclosure is needed for 258 realistic made pictures, including a White House. The same file quotes Albert: "the AI disclosure keep no". The end line on screen is present. Fix: the showrunner settles the two before upload.

Findings: 14
REAL: 5

**Checked and clean:**
- No made person stands in for Ellison, Altman or another named person.
- The counts of four (chairs, mugs, keys), ten buildings, five blocks and three folders are right.
- I saw no overlapping or cut-off text, and the chapter breaks are clean.
- Charts on the stills match the voice.

**Not checked:** the stills do not show the finished screens of findings 1 to 5. I judged those from the source picture and from the scene file, which lists each as a full picture with one label. The P44 late still is caught mid-fade.

## Improvement ideas

1. For every picture that stands for a comparison (times, more than, don't line up), write the wanted ratio in its note and count the objects before accepting it.
2. Look again at every picture set before 2000 for flat screens, edges included.
3. Add one still per picture at its midpoint to the pack, so each label is seen over its own picture.

## Verdict

The film is varied, easy to read and mostly well matched to its words, and the opening has no factual or safety fault. Five pictures need replacing first: one impossible crane, one wrong-decade office, and three that contradict or overstate the line they illustrate.

Pictures review: FIX FIRST

Suggestion: have note_match.py test comparison notes (different height, thick and thin, N times) by counting or measuring the objects, because it passed or_p34_02, or_p44_09 and or_p32_06 as "ok".
