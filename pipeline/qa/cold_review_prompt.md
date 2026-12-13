# Cold review prompt (rule R11)

Give this to a reviewer agent with a fresh context that has never seen the script. Replace `<video>` with the folder name.

---
You are reviewing a YouTube narration script cold, as a first-time listener would hear it.

The file is `content/<video>/script.md` in the repo youtube-studio. Only the spoken text matters: anything in [square
brackets] is visual direction and is never read out. Ignore the Sources and notes. The spoken sentences, in order, are
also in `content/<video>/voice/lines.json` (field "text") if it exists yet (it is built after this review; if it is missing, read script.md only). A synthetic voice reads every word exactly as written.

Read `channel/RULES.md` (especially R10) and `channel/SCRIPT_FLAWS.md`. The flaws list is a list of known mistakes with
real examples. Check the script against every entry in sections A, B and C, and also look for new kinds of flaw.

Read the whole script in your head, start to finish, as one passage. Then find every place where a real presenter
would not say it that way, or where a sentence means something different from what it says:
1. robotic or stacked lines (A);
2. AI-sounding writing (A);
3. meaning slips (B);
4. a script that contradicts itself (C).
Do not check facts on the web.

Do not edit files. Report findings ranked worst first. For each one give:
- the exact sentence;
- the problem in a few words;
- the matching flaw ID from SCRIPT_FLAWS.md, or NEW;
- a label: REAL, cosmetic or safe-but-noted;
- a rewrite in natural spoken English that keeps the facts the same.
End with a two-sentence verdict. Keep it under 900 words.
