# Visual review prompt (rule R12)

Give this to a reviewer agent with a fresh context that has never seen the video. Fill in the paths first.

---
You are reviewing the on-screen visuals of a YouTube explainer cold. Do not edit any files.

Read these:
- MAP: every spoken sentence (P = paragraph, S = sentence) with the overlays that appear when it is spoken. Overlays
  stay up until the paragraph ends.
- Check stills, six per sheet, each labelled with its paragraph:
  - late_*.jpg: each scene near its end;
  - early_*.jpg: each scene about a third of the way in;
  - hook.jpg: the opening.
- `channel/RULES.md` (R1-R13) and `channel/SCRIPT_FLAWS.md`, especially section E. Check every entry in section E.

Timings may be estimated. A card a beat early or late is not a finding, unless it sits on the wrong sentence.

Find:
1. On-screen words or numbers that don't match the narration, or that contradict it.
2. Overlays on the wrong sentence; any sentence with nothing new on screen for more than about 8 s.
3. Overlaps and cut-off text.
4. Picture problems:
   - fake lettering;
   - wrong-era objects or ages;
   - a picture that suggests the wrong person;
   - empty frames;
   - frame borders;
   - repeated backgrounds.
5. Anything hard to read on a phone.
6. Specific improvements.

Report findings ranked worst first. For each finding give:
- the paragraph;
- the problem;
- the flaw ID from SCRIPT_FLAWS.md, or NEW;
- a label: REAL, cosmetic or safe-but-noted;
- the exact fix.
Then give the three best improvement ideas, and a two-sentence verdict. Keep it under 1,000 words.

Also check (13 Dec 2026, Albert's v5 notes): any sentence of 4+ s with no new overlay, worst on the last line before a
chapter break (P20); and at each chapter break, whether the old scene, the new scene's first card and the chapter label
fade over each other (P21). Ask for stills 0.5 s either side of each break if they are not in the sheets.

## Added 14 Dec 2026 (process audit rows 11 and 12)
- Compare every drawn real person side by side with the approved reference drawing in the video's `visuals/refs/`
  (`<name>_<age>.jpg`); a face that does not match is REAL (P24). The brief lists who approved each reference and when.
- Check P22-P26: charts to scale and inside the frame, nothing within 3 vh of an edge, no placeholder numbers, and for an
  opening the pace_check result the showrunner attaches (25+ visible changes a minute).
- Check P27 as well (added 14 Dec 2026, `channel/SCRIPT_FLAWS.md` P27): a picture carrying a number or comparison that is on
  screen under about 2.5 s, or too short to read aloud, is REAL.
- You cannot ask for more stills: if a moment you need is not in the sheets, say which, and mark it as not checked.

**Verdict line (added 14 Dec 2026, setup review):** put `Pictures review: PASS or Pictures review: FIX FIRST` alone at the start of a line; `review.py save` reads it.

**Stamp, missing inputs and who saves (added 14 Dec 2026, setup review):** the brief now comes from `python3 scripts/review.py launch <kind> content/<video>`; the report is saved with `review.py save`. Echo the stamp lines exactly as the brief gives them: SIX (Script sha, Claims sha, Revision, Claims blob, Spoken sha, Screen sha), then a `Scope:` line (full or changed-lines) and, for the viewer test, a `Brief sha:` line. If an attached tool output or file the brief names is missing, stop: write only `MISSING INPUTS: <what>` and give no score (`review.py save` rejects such a report). Never run a tool you cannot run: read the attached outputs. Write the report to the path in the brief and nothing else; `review.py save` rejects the review if any other file changed. A changed-lines review counts only as confirmation chained to a passing FULL review. Last line: `Suggestion: <one change to the process or tools that would have caught what you found, or none>`. The handoff note to the showrunner is six lines, at most 250 words; detail goes in the report file.
