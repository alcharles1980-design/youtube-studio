# Handoff: story-editor to scriptwriter (18 Dec 2026)

1. **Done:**
   - Wrote `outline.md` (revision 1, replacing the template text). It has:
     - the original angle in one line ("who pays for SpaceX" changed three times: NASA by milestone, Starlink's customers, and shareholders and lenders from June 2026);
     - the main question by 0:30;
     - a big-number hook and the money picture at 0:30;
     - 7 chapters plus the ending, each with its turn, its bridge line, its last line and picture, and at most three spoken figures;
     - the midpoint flip at 48% (chapter 3, "the dish pays") and the climax in chapter 5 (c66, c77);
     - the other side and what the filings do not say (chapter 7);
     - a planted ending (NASA's 2006 milestone words beside the 2026 use-of-proceeds words);
     - three title options and the M21 warning;
     - rows to ask for.
   - Filled `metadata.json` `structure` (type A, blueprint 1 v1, big_number, now_then_back, 7 chapters, twist 48, answer_callback, 14 min). It has one planned change: the history parallel is replaced by an expansion-plans chapter.

2. **Checks run:**
   - No commands. This sub-agent had file tools only and no shell, so these were NOT run: `python3 scripts/engine.py brief story-editor ...`, `python3 scripts/rules.py stage outline`, `contract_check.py` and `title.py`. The stage rules were read from `channel/CURRENT_RULES.md` section 2 instead.
   - Manual checks, recorded in outline.md under "Checks before writing":
     - every number has a claim id, and no x-row is used for a figure;
     - at most 3 spoken figures a chapter;
     - each chapter has a turn, a bridge and a last-line picture;
     - M20 (setbacks as attempts) applied in chapter 1;
     - the recast line (c44) is said once;
     - neutral, with no prediction and no advice.
   - No check report to save in `audits/`.

3. **Open doubts:**
   - `brief.md` is still the template: there are no "After watching" lines, no type and no angle. Three lines are proposed in outline.md for the showrunner or scout to copy in.
   - There are 7 chapters, and the template says 3-6. A merge path is written in the outline's checks.
   - Albert has not picked title A (status.md section 1). The titles were not linted.
   - The rows asked for in outline.md (bottom):
     - Shotwell's current title;
     - whether the 2023-25 segment figures are unaffected by the recast;
     - a row for "about $100 billion" at 30 June.
   - `metadata.json` and `packaging.md` still carry the old title "The SpaceX IPO Explained Like You're 5", which is not the story-editor's to change.

4. **For the next stage:**
   - Write from the outline's chapter detail only.
   - Say plans as SpaceX's ("SpaceX says", "aims"), never as ours.
   - The "rockets lost $7 million" beat is the rival's: show it on screen only (chapter 5), never as the hook.
   - Never say "cash fell from $93.5bn to $51.3bn" (use c82), "nearly bankrupt" (c08), "largest IPO ever" (x01) or "$102bn unlocked" (x02).
   - Q3 2026 rows go stale on 15 Jan 2027.
   - The script waits for the fresh outline read (status.md section 2, box 3; the showrunner launches it).

5. **Definition of done met:** partly.
   - Done: the outline has every chapter's turn, bridge and last-line picture; the angle is in one line; every number has its id.
   - Not done: the card's "a fresh agent can name the question and each chapter's turn" has not been run yet. That is the showrunner's step, and the card's commands could not be run without a shell.

6. **Suggestion:** NEW. Make `scripts/engine.py brief` print a warning when `brief.md` is still the template at the outline stage. The story-editor's card requires placing the brief's three "After watching" lines, but here none existed, and nothing flagged it before this stage. Evidence: `brief.md` and `status.md` section 1, box "brief.md (channel/VALUE.md): three After watching lines" still open on 18 Dec 2026.
