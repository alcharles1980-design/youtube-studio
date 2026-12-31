Reviewed: aff9262a9e357bc308d77ffc771967864b5f8f29
Verdict: PASS
REAL findings: 0
Area: review-gates

HEAD contains the local origin/main, which is cb8cafaa1a118abaf886f39dacb2201250bd7c89. Read only; the copy is unchanged and clean.

| Name | Label | Where | What is wrong | Exact fix |
|---|---|---|---|---|
| finding-1 | cosmetic | .claude/skills/capital-unwrapped-brand/SKILL.md:69 | After the two lines now marked "Old look", the next line still says "Every video gets both for YouTube's A/B test". The bold line above them (66) already sends videos to PACKAGING.md, so nobody is ordered to use the old look, but "both" points at it. | "Every video gets two thumbnails, A and B, for YouTube's A/B test; ..." |
| finding-2 | safe-but-noted | projects/youtube-studio/ROADMAP.md:106; learning/PROBLEMS.md:129 | The old-look code is recorded where the next person looks: an open problem row (31 Dec 03:40 ET) and a roadmap job. But the roadmap says "retire the two old ones", and the problem row names three. Five files draw it; the full list is only in the session file (sessions/active/ops-style-v7.md:33). | On the roadmap line, replace "the two old ones" with "the old ones (`make_thumbnail.py`, `make_thumbnail_b.py`, `pipeline/thumbnail/thumb_b.py`, `channel/brand/brand.py thumb` and the brand skill's `scripts/brand.py`)". Can go with the later code change. |

## The five questions
1. **The three faults are closed.** I recounted from the film's plan (SCENES.yaml on video/spacex-v7-prep) and its final built pages (v7_build/final, 30 Dec 01:24, 267 pictures, every picture matched to the plan).
   - Photographs: 67, of which 55 credited and 12 not; all 12 are behind a full-screen graphic. Matches STYLE_V7.md:65.
   - Neighbouring counts, all matching: 207 cards, 17 quotes and 43 graphics without a card; 71, 64, 38 and 18 card places with 16 elsewhere; 28 pointers; 21 small panels (13 made, 7 NASA, 1 painting); 23 orange dates and 2 yellow; 8 "PAINTED PORTRAIT" labels and no "ILLUSTRATION" label on screen.
   - All five blueprints that have a thumbnail section carry the note, and the company one keeps the logo sentence in force.
2. **Thumbnail look on the edited pages: within his words.** They are at memory/DECISIONS.md:226 (match the film's images and style; more real and modern; concept 3) and :227 (Anthropic). Each edited page only points to PACKAGING.md section 2 or marks the old look as history. None says painted portraits are the way for everyone; PACKAGING.md:42 leaves other people to the written rules. The checklist keeps main's own face line and changes only the drawing style. No new rule of ours.
   - "who is shown (if anyone)" is new wording. Main has "who is drawn, the scene, 2-4 Anton words". It is a neutral version of that same field with the drawing style taken out, and "if anyone" makes no demand. Not an instruction he did not give; nothing to restore.
3. **No rule value or judgement word came back.** In the new files the only hits are measured facts ("never more than 4 in one", "never more than three alike in a row"), a film quote, and the tool's own fault message. In this round's diff the hits are the old "never a photo" and "must not repeat the title", both main's text.
4. **Checks pass.** Quotes test: 98 quotations found in the record. Style test: 0 failures. `state.py check`: current. Also `rules.py check` and the rules look-up test.
5. **Old-look code is recorded** in the problem list and the roadmap; see finding-2.

## The merge
It brought in only main's 19 files. One conflict, in ops/kept_branches.txt: both rows kept. In memory/DECISIONS.md main's upgrade line stands at main's place, with this branch's section after it, text unchanged. The two source line numbers in memory/CORRECTIONS.md moved from 223 to 224, and line 224 holds the quote. Generated pages equal a rebuild. No meaning of this branch changed.
