# Before-and-after test for a change to how we write or voice (QUALITY_STANDARD section 6)

Use this whenever we change the process (a new rule, checker, prompt, voice setting or tool), before it becomes the
standard. "More checks" is not proof of better writing; a blind comparison is.

1. Take one real script (or a 2-3 minute section of one). Make version A with the old process and version B with the
   new one. Keep both files, plus audio of both if the voice is involved (same voice settings unless the voice is the change).
2. Rename them X and Y in random order. Write down which is which in a file the reviewer cannot see.
3. Give a fresh reviewer agent that wrote neither version the prompt below. For audio, give it the transcripts plus
   the `pipeline/voice/pick_takes.py` measures (pitch jumps between lines, statement endings, pace), because it can't listen.
4. Reveal which is which, then save the result in `research/benchmarks/<date>-<change>.md` with the decision: adopt, adjust or drop.
5. Albert listens to or reads both and has the final say.

---
You are comparing two versions, X and Y, of the same YouTube explainer script. You do not know which is newer.
Read `channel/QUALITY_STANDARD.md`, `channel/RULES.md` and `channel/SCRIPT_FLAWS.md`. Score each version 0-100 on
the scorecard in `pipeline/qa/cold_review_prompt.md`, quoting the lines that decide each score. Then answer:
- Which one would a viewer listen to without noticing AI patterns, and why?
- Did either version change a fact, number, name, date or quote compared with the other? List every one.
- What is still weak in the better version?
Do not prefer the longer, more polished or more elaborate version for that reason alone. Under 800 words.
