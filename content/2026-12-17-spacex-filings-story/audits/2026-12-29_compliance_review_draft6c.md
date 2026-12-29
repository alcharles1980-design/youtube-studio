Script sha: 903679a63023
Claims sha: ad69574d66e2
Revision: 9fae8af6
Claims blob: a7dbab45f85a1beb5406563ccb0e0a7102263432
Spoken sha: 59e1f6b2a239
Screen sha: 8234e78d683b
Scope: full

Verdict: FIX FIRST

**Fix first.** One description fix, no new render. I would publish this cut once it is made. I judged stills, not motion or sound.

## Answers
1. **Advice: PASS.** Nothing says buy, sell or hold, and no return is promised. The lock-up passage says only what Musk may do. The education-only line is spoken and shown (17:02).
2. **No AI expert: PASS.** The channel speaks ("our arithmetic", "on our reading").
3. **Original value: PASS.** It dates who paid at each step and sets building against cash and sales, by business, with our own sums. Not a template or a copy.
4. **People: PASS, see 2, 3 and 4.** No accusing word is used. The 2015 "not public" passage says "the plan had changed", with no judgement. Musk's quotes match rows c207 to c237, with speaker and date. All nine portraits are visibly painted and labelled, and none humiliates.
5. **Title, thumbnails, tags, comment: PASS.** Pair 1: Starlink is the profit engine, and the film shows it. Pair 2 no longer carries a dollar figure, so the old misreading is gone. Tags are on topic; the comment gives no advice; nothing is aimed at children.
6. **Advertisers: PASS.** "None" on every line. Rocket losses are uncrewed, distant and non-graphic, including the one from 0:16.
7. **Copyright: PASS.** Quotes are short and attributed. No music. NASA photos are credited, with a no-endorsement line. SpaceX and NASA marks appear only inside NASA photos. Generated cars carry no badge.
8. **Disclosure: finding 1.** The rest is right: altered content Yes, synthetic voice and AI pictures named, not made for kids, no "copies no real person" claim. The end line, "Most pictures in this video are illustrations made with AI", is true (202 of 271 by the packager's count). Dropping the per-picture label meets YouTube's rule, which rests on the upload answer.
9. **Contested claims: PASS.** Good news and risks both come from the filings. No political side is taken.

**Tool lines.** Safety check: 0 FAIL, 1 WARN (8 s ending). That is inside YouTube's 5-20 s; our 15-20 s aim is only proposed. Not a policy problem.

## Findings
1. **REAL. Realistic AI pictures of real, dated events carry a source line that reads as a photo credit.**
   - 12:48, "22 DECEMBER: THE SHIP", an invented tower catch, marked "SpacePolicyOnline, 22 Dec 2026."
   - 4:42, "JUNE 2015: A NASA CARGO FLIGHT LOST", an invented break-up, marked "NASA OIG IG-16-025."
   - 15:22, "SPECIAL COMMITTEE", five invented men standing for a real board committee, marked "SpaceX 10-Q".

   Real NASA photos nearby are credited, so an unlabelled picture beside an outlet's name can pass as that outlet's photo. The end line comes 12 minutes after the 2015 picture. The description says "The real photographs are NASA's, credited above", which does not clear up the NASA OIG line.
   **Fix, no render:** in `metadata.json` and `UPLOAD.md`, after "They are not real footage, and the film says so at the end.", add: "Only pictures marked 'Photo: NASA' on screen, and some blurred chart backgrounds, are photographs. The other small lines name the source of the facts, not of the picture. The rocket failures of 2006 and 2015, the December 2026 tower catches and the committee meeting are shown with AI illustrations, not photographs."
   **Needs a new version, at the next render:** begin those lines "Facts:". This keeps Albert's no-label rule. I would publish without it.

2. **Safe-but-noted. Two younger Musk paintings (1:17 and 3:18) have no recorded sight by Albert.** His 27 December yes covered the style. RIGHTS row 17 already keeps another unseen Musk painting out until he has seen it.
   **Fix:** show him both in the approval 4 packet. If he refuses either, that picture needs a new version.

3. **Safe-but-noted. Likeness and model rights.** RIGHTS rows 17 and 18 await him, and POLICY D and R6 still say ink style. The thumbnails sell the video with a living person's face.
   **Fix:** put both rows in the same packet, then date the exception in POLICY D.

4. **Safe-but-noted. "Absolutely game over" (3:24).** It is his 2014 telling, and film and voice date it. But his staff note of 2 August 2008, which the film quotes at 3:09, also said there was "more than sufficient funding on hand". A critic could call the pairing selective. The description gives the "game over" words undated.
   **Fix, no render:** write 'a fourth launch whose failure, he said in 2014, "would have been absolutely game over"'. At a next version, say the note's funding line. I would publish without that.

5. **Safe-but-noted; needs a new version. 13:54, a realistic steel frame going up while the voice says Terafab might not succeed.** It can read as the plant under construction. The map before it says "A PLANNED CHIP PLANT", and the heading says "TWO LESS CERTAIN PLANS". I would publish.
   **Fix:** use an empty site at the next render.

6. **Cosmetic. Portrait counts.** The film has eight different Musk paintings, counting the small "Founder" tile (1:30), plus one of Shotwell. `UPLOAD.md` says 8 portraits in all; RIGHTS row 17 says seven of Musk.
   **Fix:** correct both to nine and eight.

Findings: 6
REAL: 1

## Handoff
1. **Done:** compliance review of draft 6c, film v6; this file only.
2. **Checks run:** read the launcher's safety_check output; opened both thumbnails, all five sheets in `/home/claude/v6_build/fl/`, and my own stills from the phone copy (every 3.4 s from 1:00, plus about 60 close-ups). I opened none of the 0.5 s sheets.
3. **Open doubts:** likeness law (3). Dated facts need re-reading on upload day, the Starship catches first.
4. **For the next stage (packager):** fix 1, 4 and 6 in the package files. The showrunner puts 2 and 3 in the approval 4 packet. Item 5 goes on the next-render list.
5. **Definition of done met:** yes; all nine questions answered.
6. **One idea for the checks:** on the last line.

Suggestion: have scene_check.py list every AI picture whose text is a date and whose source line names an outlet or agency, and require that line to begin "Facts:".
