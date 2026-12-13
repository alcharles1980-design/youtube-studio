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
- `channel/RULES.md` (R1-R12) and `channel/SCRIPT_FLAWS.md`, especially section E. Check every entry in section E.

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
